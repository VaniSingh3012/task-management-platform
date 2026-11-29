import datetime
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import init_db, get_db
from models import Task, User, Project, Activity
import schemas

app = FastAPI(title="Task Management & Collaboration Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATUSES = ["Todo", "In_Progress", "Review", "Blocked", "Done"]


@app.on_event("startup")
def startup():
    init_db()


def task_to_out(t: Task) -> schemas.TaskOut:
    overdue = (
        t.status != "Done"
        and t.due_date is not None
        and t.due_date < datetime.datetime.utcnow()
    )
    out = schemas.TaskOut.model_validate(t)
    out.is_overdue = overdue
    return out


def log_activity(db: Session, task_id: str, action: str, detail: str = None):
    db.add(Activity(task_id=task_id, action=action, detail=detail))


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/statuses")
def statuses():
    return STATUSES


@app.get("/api/users", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@app.get("/api/projects", response_model=List[schemas.ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    return db.query(Project).all()


@app.get("/api/tasks", response_model=List[schemas.TaskOut])
def list_tasks(
    project_id: Optional[str] = None,
    assignee_id: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Task)
    if project_id:
        q = q.filter(Task.project_id == project_id)
    if assignee_id:
        q = q.filter(Task.assignee_id == assignee_id)
    tasks = q.order_by(Task.status, Task.position).all()
    return [task_to_out(t) for t in tasks]


@app.get("/api/tasks/overdue", response_model=List[schemas.TaskOut])
def overdue_tasks(db: Session = Depends(get_db)):
    now = datetime.datetime.utcnow()
    tasks = (
        db.query(Task)
        .filter(Task.status != "Done", Task.due_date != None, Task.due_date < now)
        .all()
    )
    return [task_to_out(t) for t in tasks]


@app.post("/api/tasks", response_model=schemas.TaskOut)
def create_task(payload: schemas.TaskCreate, db: Session = Depends(get_db)):
    if not db.query(Project).filter(Project.id == payload.project_id).first():
        raise HTTPException(404, "Project not found")
    count = db.query(func.count(Task.id)).scalar() or 0
    new_id = f"T{count + 1:05d}"
    max_pos = (
        db.query(func.max(Task.position)).filter(Task.status == payload.status).scalar() or 0
    )
    task = Task(
        id=new_id,
        title=payload.title,
        project_id=payload.project_id,
        assignee_id=payload.assignee_id,
        status=payload.status,
        priority=payload.priority,
        due_date=payload.due_date,
        position=max_pos + 1,
    )
    db.add(task)
    log_activity(db, new_id, "created", f"Task '{payload.title}' created")
    db.commit()
    db.refresh(task)
    return task_to_out(task)


@app.patch("/api/tasks/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: str, payload: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "Task not found")

    if payload.status and payload.status != task.status:
        if payload.status not in STATUSES:
            raise HTTPException(400, f"Invalid status. Must be one of {STATUSES}")
        log_activity(db, task_id, "status_changed", f"{task.status} -> {payload.status}")
        if payload.status == "Done":
            task.completed_date = datetime.datetime.utcnow()
        else:
            task.completed_date = None
        task.status = payload.status

    if payload.assignee_id is not None and payload.assignee_id != task.assignee_id:
        log_activity(db, task_id, "assigned", f"Reassigned to {payload.assignee_id}")
        task.assignee_id = payload.assignee_id

    if payload.priority and payload.priority != task.priority:
        log_activity(db, task_id, "priority_changed", f"{task.priority} -> {payload.priority}")
        task.priority = payload.priority

    if payload.title:
        task.title = payload.title
    if payload.due_date is not None:
        task.due_date = payload.due_date
    if payload.position is not None:
        task.position = payload.position

    db.commit()
    db.refresh(task)
    return task_to_out(task)


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "Task not found")
    db.delete(task)
    db.commit()
    return {"ok": True}


@app.get("/api/tasks/{task_id}/activity", response_model=List[schemas.ActivityOut])
def task_activity(task_id: str, db: Session = Depends(get_db)):
    return (
        db.query(Activity)
        .filter(Activity.task_id == task_id)
        .order_by(Activity.timestamp.desc())
        .all()
    )


@app.get("/api/activity", response_model=List[schemas.ActivityOut])
def recent_activity(limit: int = 30, db: Session = Depends(get_db)):
    return db.query(Activity).order_by(Activity.timestamp.desc()).limit(limit).all()


@app.get("/api/stats")
def stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Task.id)).scalar() or 0
    by_status = dict(
        db.query(Task.status, func.count(Task.id)).group_by(Task.status).all()
    )
    now = datetime.datetime.utcnow()
    overdue = (
        db.query(func.count(Task.id))
        .filter(Task.status != "Done", Task.due_date != None, Task.due_date < now)
        .scalar()
        or 0
    )
    return {"total_tasks": total, "by_status": by_status, "overdue": overdue}

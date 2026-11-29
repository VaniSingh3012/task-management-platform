"""
Seeds the database from the project's own dataset_cleaned.csv so the board
demo is populated with real(ish) project data instead of placeholders.
Rows with known-bad dates (flag_due_before_created) get their due_date
pushed 7 days after created_date so the board's overdue logic is meaningful.
"""
import csv
import datetime
import os
from database import init_db, SessionLocal
from models import User, Project, Task, Activity

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "dataset_cleaned.csv")


def parse_dt(s):
    if not s:
        return None
    try:
        return datetime.datetime.fromisoformat(s)
    except ValueError:
        return None


def seed(limit=120):
    init_db()
    db = SessionLocal()

    if db.query(Task).count() > 0:
        print("DB already seeded, skipping.")
        db.close()
        return

    users_seen = {}
    projects_seen = {}

    with open(DATA_PATH, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)[:limit]

    # Shift all dates forward so the demo board has a realistic mix of
    # overdue / due-soon / future tasks relative to *today*, instead of
    # everything reading as overdue because the source dataset is from 2024.
    created_dates = [parse_dt(r["created_date"]) for r in rows if parse_dt(r["created_date"])]
    if created_dates:
        latest_created = max(created_dates)
        shift = (datetime.datetime.utcnow() - datetime.timedelta(days=20)) - latest_created
    else:
        shift = datetime.timedelta(0)

    for row in rows:
        pid, uid = row["project_id"], row["assignee_id"]
        if pid not in projects_seen:
            p = Project(id=pid, name=f"Project {pid}")
            db.add(p)
            projects_seen[pid] = p
        if uid not in users_seen:
            u = User(id=uid, name=f"User {uid}")
            db.add(u)
            users_seen[uid] = u

    db.flush()

    for i, row in enumerate(rows):
        created = (parse_dt(row["created_date"]) or datetime.datetime.utcnow()) + shift
        due = parse_dt(row["due_date"])
        if due is not None:
            due = due + shift
        if row.get("flag_due_before_created") == "True" and due is not None:
            due = created + datetime.timedelta(days=7)
        completed = parse_dt(row["completed_date"]) if row["is_completed"] == "True" else None
        if completed is not None:
            completed = completed + shift

        task = Task(
            id=row["task_id"],
            title=f"{row['status'].replace('_',' ')} task for {row['project_id']}",
            project_id=row["project_id"],
            assignee_id=row["assignee_id"],
            status=row["status"],
            priority=row["priority"],
            created_date=created,
            due_date=due,
            completed_date=completed,
            comments_count=int(row["comments_count"]),
            position=i,
        )
        db.add(task)
        db.add(Activity(task_id=task.id, action="created", detail="Task imported from dataset", timestamp=created))

    db.commit()
    db.close()
    print(f"Seeded {len(rows)} tasks, {len(projects_seen)} projects, {len(users_seen)} users.")


if __name__ == "__main__":
    seed()

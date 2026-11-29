from pydantic import BaseModel
from typing import Optional
import datetime


class UserOut(BaseModel):
    id: str
    name: str
    class Config:
        from_attributes = True


class ProjectOut(BaseModel):
    id: str
    name: str
    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str
    project_id: str
    assignee_id: Optional[str] = None
    status: str = "Todo"
    priority: str = "Medium"
    due_date: Optional[datetime.datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    assignee_id: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime.datetime] = None
    position: Optional[int] = None


class TaskOut(BaseModel):
    id: str
    title: str
    project_id: str
    assignee_id: Optional[str]
    status: str
    priority: str
    created_date: datetime.datetime
    due_date: Optional[datetime.datetime]
    completed_date: Optional[datetime.datetime]
    comments_count: int
    position: int
    is_overdue: bool = False

    class Config:
        from_attributes = True


class ActivityOut(BaseModel):
    id: int
    task_id: str
    action: str
    detail: Optional[str]
    timestamp: datetime.datetime

    class Config:
        from_attributes = True

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, relationship
import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)  # e.g. U024
    name = Column(String, nullable=False)

    tasks = relationship("Task", back_populates="assignee")


class Project(Base):
    __tablename__ = "projects"
    id = Column(String, primary_key=True)  # e.g. PRJ019
    name = Column(String, nullable=False)

    tasks = relationship("Task", back_populates="project")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(String, primary_key=True)  # e.g. T00001
    title = Column(String, nullable=False)
    project_id = Column(String, ForeignKey("projects.id"))
    assignee_id = Column(String, ForeignKey("users.id"), nullable=True)
    status = Column(String, default="Todo")  # Todo, In_Progress, Review, Blocked, Done
    priority = Column(String, default="Medium")  # Low, Medium, High, Critical
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    due_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    comments_count = Column(Integer, default=0)
    position = Column(Integer, default=0)  # order within a status column

    project = relationship("Project", back_populates="tasks")
    assignee = relationship("User", back_populates="tasks")
    activities = relationship("Activity", back_populates="task", cascade="all, delete-orphan")


class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String, ForeignKey("tasks.id"))
    action = Column(String, nullable=False)  # e.g. "status_changed", "assigned", "created"
    detail = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    task = relationship("Task", back_populates="activities")

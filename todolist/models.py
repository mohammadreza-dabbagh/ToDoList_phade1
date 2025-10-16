import uuid
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional


@dataclass
class Task:

    id: int = field(init=False)

    current_id = 1

    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    is_completed: bool = False

    created_at: datetime = field(default_factory=datetime.now, init=False)

    def __post_init__(self):

        self.id = Task.current_id
        Task.current_id += 1

    def to_dict(self):

        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date.strftime("%Y-%m-%d") if self.due_date else None,
            "is_completed": self.is_completed,
            "created_at": self.created_at.isoformat()
        }


@dataclass
class Project:

    id: int = field(init=False)

    current_id = 1

    name: str
    description: Optional[str] = None

    tasks: List['Task'] = field(default_factory=list)

    created_at: datetime = field(default_factory=datetime.now, init=False)

    def __post_init__(self):

        self.id = Project.current_id
        Project.current_id += 1

    def to_dict(self):

        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "tasks": [task.to_dict() for task in self.tasks],
            "created_at": self.created_at.isoformat()
        }


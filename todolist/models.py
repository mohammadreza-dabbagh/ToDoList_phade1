# todolist/models.py
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import date, datetime
import itertools

# Utility for generating unique IDs
TASK_ID_COUNTER = itertools.count(1)


@dataclass
class Task:
    """
    Data model for a single ToDo task.
    """
    # ------------------
    # 1. Required Fields (No Default)
    # ------------------
    title: str

    # ------------------
    # 2. Optional Fields (With Default)
    # ------------------
    # Auto-generated unique ID (Read-only, MUST COME AFTER non-default fields)
    id: int = field(default_factory=lambda: next(TASK_ID_COUNTER), init=False)  # NOTE: Added init=False

    description: Optional[str] = None
    due_date: Optional[date] = None

    # Status
    is_completed: bool = False

    # Metadata (Read-only)
    created_at: datetime = field(default_factory=datetime.now, init=False)  # NOTE: Added init=False


    # Utility for generating unique IDs
    PROJECT_ID_COUNTER = itertools.count(1)

    @dataclass
    class Project:
        """
        Data model for a Project, which is a collection of Tasks.
        """
        # ------------------
        # 1. Required Fields (No Default)
        # ------------------
        name: str

        # ------------------
        # 2. Optional Fields (With Default)
        # ------------------
        # Auto-generated unique ID (Read-only, MUST COME AFTER non-default fields)
        id: int = field(default_factory=lambda: next(PROJECT_ID_COUNTER), init=False)  # NOTE: Added init=False

        # Optional attributes
        description: Optional[str] = None

        # Composition
        tasks: List[Task] = field(default_factory=list)

        # Metadata (Read-only)
        created_at: datetime = field(default_factory=datetime.now, init=False)
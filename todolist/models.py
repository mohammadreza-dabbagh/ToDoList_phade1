from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Optional

class IDCounter:
    """کلاس کمکی برای مدیریت IDها با قابلیت ریست (Reset) در محیط تست."""
    def __init__(self, start_id=0):
        self.current_id = start_id

    def next_id(self):
        """بازگرداندن ID بعدی."""
        self.current_id += 1
        return self.current_id

# ایجاد شمارنده‌های عمومی
task_id_generator = IDCounter()
project_id_generator = IDCounter()

@dataclass
class Task:
    # تخصیص ID توسط متد next_id از generator
    id: int = field(default_factory=task_id_generator.next_id, init=False)
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    is_completed: bool = False
    created_at: datetime = field(default_factory=datetime.now, init=False)

@dataclass
class Project:
    # تخصیص ID توسط متد next_id از generator
    id: int = field(default_factory=project_id_generator.next_id, init=False)
    name: str
    description: Optional[str] = None
    # استفاده از 'Task' در رشته برای حل مشکل ارجاع به کلاس تعریف نشده
    tasks: List['Task'] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now, init=False)

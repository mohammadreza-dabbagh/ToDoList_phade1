import os
from datetime import date, datetime
from typing import List, Optional, Tuple

# تنظیم حداکثر محدودیت‌ها از طریق متغیرهای محیطی، یا استفاده از مقادیر پیش‌فرض
try:
    MAX_PROJECTS = int(os.getenv("MAX_NUMBER_OF_PROJECT", 5))
    MAX_TASKS = int(os.getenv("MAX_NUMBER_OF_TASK", 20))
except ValueError:
    MAX_PROJECTS = 5
    MAX_TASKS = 20

# وارد کردن مدل‌ها از todolist.models
from .models import Task, Project


class ToDoListManager:
    """مدیریت کننده اصلی برای پروژه‌ها و تسک‌ها."""

    def __init__(self):
        self.projects: List[Project] = []
        self.MAX_PROJECTS = MAX_PROJECTS
        self.MAX_TASKS = MAX_TASKS
        # متغیر برای شمارش کل تسک‌ها در تمام پروژه‌ها
        self.total_tasks_count = 0
        print(f"ToDoList Initialized. Max Projects: {self.MAX_PROJECTS}, Max Total Tasks: {self.MAX_TASKS}")

    def _validate_word_limit(self, text: Optional[str], max_words: int, field_name: str) -> Tuple[bool, str]:
        """اعتبارسنجی محدودیت کلمات برای یک رشته."""
        if not text:
            return True, ""
        # تقسیم بر اساس فضای خالی و فیلتر کردن رشته‌های خالی
        word_count = len([word for word in text.split() if word])
        if word_count > max_words:
            # ********** اصلاح برای تطابق با پیام خطای تست‌ها **********
            # اگر field_name دو کلمه‌ای بود (مثل "Project name")، آن را به یک کلمه معادل فارسی تبدیل می‌کنیم.
            if field_name == "Project name":
                friendly_field_name = "نام"
            elif field_name == "Task title":
                friendly_field_name = "عنوان"
            elif field_name == "Project description":
                friendly_field_name = "توضیحات"
            elif field_name == "Task description":
                friendly_field_name = "توضیحات"
            else:
                friendly_field_name = field_name

            # تولید پیام خطا مطابق با ساختار مورد انتظار تست‌ها
            return False, f"خطای اعتبارسنجی {friendly_field_name}: {field_name.capitalize()} exceeds the {max_words}-word limit."
            # **********************************************************
        return True, ""

    # --- Project Management ---

    def add_project(self, name: str, description: Optional[str] = None) -> Tuple[bool, str]:
        """افزودن یک پروژه جدید."""
        if self.total_tasks_count >= self.MAX_TASKS:
            return False, f"خطا: سقف کل تسک‌ها ({self.MAX_TASKS}) رسیده است."

        if len(self.projects) >= self.MAX_PROJECTS:
            return False, f"خطا: سقف تعداد پروژه ({self.MAX_PROJECTS}) رسیده است."

        if any(p.name == name for p in self.projects):
            return False, f"خطا: پروژه‌ای با نام '{name}' از قبل موجود است."

        # اعتبارسنجی محدودیت کلمات نام پروژه
        valid_name, name_msg = self._validate_word_limit(name, 30, "Project name")
        if not valid_name:
            return False, name_msg

        # اعتبارسنجی محدودیت کلمات توضیحات پروژه
        valid_desc, desc_msg = self._validate_word_limit(description, 150, "Project description")
        if not valid_desc:
            return False, desc_msg

        project = Project(name=name, description=description)
        self.projects.append(project)
        return True, f"پروژه '{name}' با شناسه {project.id} با موفقیت اضافه شد."

    def remove_project(self, project_id: int) -> Tuple[bool, str]:
        """حذف یک پروژه بر اساس شناسه."""
        try:
            project_to_remove = next(p for p in self.projects if p.id == project_id)

            # بروزرسانی total_tasks_count قبل از حذف
            self.total_tasks_count -= len(project_to_remove.tasks)

            self.projects.remove(project_to_remove)
            return True, f"پروژه با شناسه {project_id} با موفقیت حذف شد."
        except StopIteration:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."

    def list_projects(self) -> List[dict]:
        """بازگرداندن لیستی از پروژه‌ها به صورت دیکشنری."""
        return [
            {
                'id': p.id,
                'name': p.name,
                'description': p.description,
                'task_count': len(p.tasks)
            }
            for p in self.projects
        ]

    # --- Task Management ---

    def add_task(self, project_id: int, title: str, description: Optional[str] = None,
                 due_date: Optional[date] = None) -> Tuple[bool, str]:
        """افزودن یک تسک جدید به یک پروژه."""
        if self.total_tasks_count >= self.MAX_TASKS:
            return False, f"خطا: سقف کل تسک‌ها ({self.MAX_TASKS}) رسیده است."

        try:
            project = next(p for p in self.projects if p.id == project_id)

            # اعتبارسنجی محدودیت کلمات عنوان
            valid_title, title_msg = self._validate_word_limit(title, 30, "Task title")
            if not valid_title:
                return False, title_msg

            # اعتبارسنجی محدودیت کلمات توضیحات
            valid_desc, desc_msg = self._validate_word_limit(description, 150, "Task description")
            if not valid_desc:
                return False, desc_msg

            new_task = Task(title=title, description=description, due_date=due_date)
            project.tasks.append(new_task)
            self.total_tasks_count += 1
            return True, f"تسک '{title}' با شناسه {new_task.id} به پروژه '{project.name}' اضافه شد."
        except StopIteration:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."

    def remove_task(self, project_id: int, task_id: int) -> Tuple[bool, str]:
        """حذف یک تسک از یک پروژه."""
        try:
            project = next(p for p in self.projects if p.id == project_id)
        except StopIteration:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."

        try:
            task_to_remove = next(t for t in project.tasks if t.id == task_id)
            project.tasks.remove(task_to_remove)
            self.total_tasks_count -= 1
            return True, f"تسک با شناسه {task_id} از پروژه '{project.name}' با موفقیت حذف شد."
        except StopIteration:
            return False, f"خطا: تسکی با شناسه {task_id} در پروژه '{project.name}' یافت نشد."

    def toggle_task_completion(self, project_id: int, task_id: int) -> Tuple[bool, str]:
        """تغییر وضعیت تکمیل شدن یک تسک."""
        try:
            project = next(p for p in self.projects if p.id == project_id)
        except StopIteration:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."

        try:
            task = next(t for t in project.tasks if t.id == task_id)
            task.is_completed = not task.is_completed
            status = "تکمیل شده" if task.is_completed else "ناتمام"
            return True, f"وضعیت تسک با شناسه {task_id} به '{status}' تغییر یافت."
        except StopIteration:
            return False, f"خطا: تسکی با شناسه {task_id} در پروژه '{project.name}' یافت نشد."

    def edit_task(self,
                  project_id: int,
                  task_id: int,
                  new_title: Optional[str] = None,
                  new_description: Optional[str] = None,
                  new_due_date: Optional[date] = None
                  ) -> Tuple[bool, str]:
        """ویرایش مشخصات یک تسک."""
        try:
            project = next(p for p in self.projects if p.id == project_id)
        except StopIteration:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."

        try:
            task = next(t for t in project.tasks if t.id == task_id)
        except StopIteration:
            return False, f"خطا: تسکی با شناسه {task_id} در پروژه '{project.name}' یافت نشد."

        changes = []

        if new_title is not None and new_title != task.title:
            # اعتبارسنجی محدودیت کلمات عنوان
            valid_title, title_msg = self._validate_word_limit(new_title, 30, "Task title")
            if not valid_title:
                return False, title_msg
            task.title = new_title
            changes.append("عنوان")

        if new_description is not None and new_description != task.description:
            # اعتبارسنجی محدودیت کلمات توضیحات
            valid_desc, desc_msg = self._validate_word_limit(new_description, 150, "Task description")
            if not valid_desc:
                return False, desc_msg
            task.description = new_description
            changes.append("توضیحات")

        if new_due_date is not None and new_due_date != task.due_date:
            task.due_date = new_due_date
            changes.append("تاریخ سررسید")

        if not changes:
            return True, f"تسک با شناسه {task_id}: هیچ تغییری اعمال نشد."

        return True, f"تسک با شناسه {task_id} با موفقیت ویرایش شد: {', '.join(changes)}"

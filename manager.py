import os
from datetime import date
# تغییر در این خط: اضافه شدن Optional
from typing import List, Tuple, Optional

# استفاده از .models برای تعریف Project و Task
from .models import Project, Task


class ToDoListManager:
    def __init__(self):
        # 1. بارگذاری تنظیمات از محیط (Environment Variables)
        # MAX_NUMBER_OF_PROJECT=3 و MAX_NUMBER_OF_TASK=10
        try:
            self.MAX_PROJECTS = int(os.environ.get("MAX_NUMBER_OF_PROJECT", 3))
            self.MAX_TASKS = int(os.environ.get("MAX_NUMBER_OF_TASK", 10))
        except ValueError:
            # در صورت مشکل در تبدیل، از مقادیر پیش‌فرض استفاده شود
            self.MAX_PROJECTS = 3
            self.MAX_TASKS = 10

        # 2. لیست اصلی پروژه‌ها که داده‌ها را در حافظه نگهداری می‌کند
        self.projects: List[Project] = []

        # 3. تعداد کل تسک‌ها (برای کنترل سقف MAX_TASKS)
        self.total_tasks_count = 0

        print(f"ToDoList Initialized. Max Projects: {self.MAX_PROJECTS}, Max Total Tasks: {self.MAX_TASKS}")

    # --- متدهای کمکی (Helper Methods) ---

    def _get_project_by_id(self, project_id: int) -> Tuple[Optional[Project], str]:
        """پروژه را بر اساس شناسه پیدا می‌کند."""
        project = next((p for p in self.projects if p.id == project_id), None)
        if not project:
            return None, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."
        return project, ""

    def _get_task_by_id(self, project: Project, task_id: int) -> Tuple[Optional[Task], str]:
        """تسک را بر اساس شناسه در یک پروژه خاص پیدا می‌کند."""
        task = next((t for t in project.tasks if t.id == task_id), None)
        if not task:
            return None, f"خطا: تسکی با شناسه {task_id} در پروژه '{project.name}' یافت نشد."
        return task, ""

    def _count_words(self, text: str) -> int:
        """تعداد کلمات در یک رشته را محاسبه می‌کند."""
        return len(text.split()) if text else 0

    def _validate_input(self, text: str, max_words: int, field_name: str) -> Tuple[bool, str]:
        """اعتبارسنجی محدودیت کلمات."""
        if self._count_words(text) > max_words:
            return False, f"{field_name} exceeds the {max_words}-word limit."
        return True, ""

    # --- عملیات Project CRUD ---

    def add_project(self, name: str, description: Optional[str] = None) -> Tuple[bool, str]:
        """افزودن یک پروژه جدید."""

        # 1. کنترل سقف تعداد پروژه‌ها (NFR)
        if len(self.projects) >= self.MAX_PROJECTS:
            return False, f"خطا: سقف تعداد پروژه ({self.MAX_PROJECTS}) رسیده است."

        # 2. اعتبارسنجی نام یکتا
        if any(p.name == name for p in self.projects):
            return False, f"خطا: پروژه‌ای با نام '{name}' از قبل موجود است."

        # 3. اعتبارسنجی محدودیت کلمات برای نام و توضیحات
        valid_name, name_msg = self._validate_input(name, 30, "Project name")
        if not valid_name: return False, f"خطای اعتبارسنجی نام: {name_msg}"

        if description:
            valid_desc, desc_msg = self._validate_input(description, 150, "Project description")
            if not valid_desc: return False, f"خطای اعتبارسنجی توضیحات: {desc_msg}"

        # 4. ساخت و اضافه کردن پروژه
        new_project = Project(name=name, description=description)
        self.projects.append(new_project)
        return True, f"پروژه '{name}' (ID: {new_project.id}) با موفقیت ایجاد شد."

    def list_projects(self) -> List[dict]:
        """لیست کردن پروژه‌ها با اطلاعات خلاصه."""
        summary_list = []
        for project in self.projects:
            total_tasks = len(project.tasks)
            completed_tasks = sum(1 for task in project.tasks if task.is_completed)

            summary_list.append({
                "id": project.id,
                "name": project.name,
                "description": project.description,
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "created_at": project.created_at.strftime("%Y-%m-%d")
            })
        return summary_list

    def remove_project(self, project_id: int) -> Tuple[bool, str]:
        """حذف یک پروژه و تمام تسک‌های آن."""
        project, error_msg = self._get_project_by_id(project_id)
        if not project:
            return False, error_msg

        # بروزرسانی تعداد کل تسک‌ها قبل از حذف
        num_tasks = len(project.tasks)
        self.total_tasks_count -= num_tasks

        self.projects.remove(project)
        return True, f"پروژه '{project.name}' (ID: {project_id}) و تمام {num_tasks} تسک آن با موفقیت حذف شدند."

    # --- عملیات Task CRUD ---

    def add_task(self, project_id: int, title: str,
                 description: Optional[str] = None, due_date: Optional[date] = None) -> Tuple[bool, str]:
        """افزودن تسک جدید به یک پروژه."""

        project, error_msg = self._get_project_by_id(project_id)
        if not project:
            return False, error_msg

        # 1. کنترل سقف کل تسک‌ها (NFR)
        if self.total_tasks_count >= self.MAX_TASKS:
            return False, f"خطا: سقف کل تسک‌ها ({self.MAX_TASKS}) رسیده است."

        # 2. اعتبارسنجی عنوان
        valid_title, title_msg = self._validate_input(title, 30, "Task title")
        if not valid_title: return False, f"خطای اعتبارسنجی عنوان: {title_msg}"

        # 3. ساخت و اضافه کردن تسک
        new_task = Task(title=title, description=description, due_date=due_date)
        project.tasks.append(new_task)
        self.total_tasks_count += 1

        return True, f"تسک '{title}' (ID: {new_task.id}) با موفقیت به پروژه '{project.name}' اضافه شد."

    def remove_task(self, project_id: int, task_id: int) -> Tuple[bool, str]:
        """حذف یک تسک از پروژه."""
        project, error_msg = self._get_project_by_id(project_id)
        if not project: return False, error_msg

        task, error_msg = self._get_task_by_id(project, task_id)
        if not task: return False, error_msg

        project.tasks.remove(task)
        self.total_tasks_count -= 1

        return True, f"تسک '{task.title}' (ID: {task_id}) با موفقیت از پروژه '{project.name}' حذف شد."

    def toggle_task_completion(self, project_id: int, task_id: int) -> Tuple[bool, str]:
        """تغییر وضعیت تکمیل شدن تسک."""
        project, error_msg = self._get_project_by_id(project_id)
        if not project: return False, error_msg

        task, error_msg = self._get_task_by_id(project, task_id)
        if not task: return False, error_msg

        task.is_completed = not task.is_completed
        status = "تکمیل شده" if task.is_completed else "ناتمام"

        return True, f"وضعیت تسک '{task.title}' (ID: {task_id}) به '{status}' تغییر یافت."

    def edit_task(self, project_id: int, task_id: int,
                  new_title: Optional[str] = None, new_description: Optional[str] = None,
                  new_due_date: Optional[date] = None) -> Tuple[bool, str]:
        """ویرایش عنوان، توضیحات یا تاریخ سررسید تسک."""
        project, error_msg = self._get_project_by_id(project_id)
        if not project: return False, error_msg

        task, error_msg = self._get_task_by_id(project, task_id)
        if not task: return False, error_msg

        changes = []

        # ویرایش عنوان
        if new_title is not None and new_title != task.title:
            valid_title, title_msg = self._validate_input(new_title, 30, "Task title")
            if not valid_title: return False, f"خطای اعتبارسنجی عنوان: {title_msg}"

            task.title = new_title
            changes.append("عنوان")

        # ویرایش توضیحات
        if new_description is not None and new_description != task.description:
            task.description = new_description
            changes.append("توضیحات")

        # ویرایش تاریخ سررسید
        if new_due_date is not None and new_due_date != task.due_date:
            task.due_date = new_due_date
            changes.append("تاریخ سررسید")

        if not changes:
            return False, "هیچ تغییری برای اعمال وجود نداشت."

        changes_str = ", ".join(changes)
        return True, f"تسک '{task.title}' با موفقیت ویرایش شد. فیلدهای تغییر یافته: {changes_str}"



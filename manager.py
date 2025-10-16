from typing import List, Optional, Tuple, Dict, Any
from dotenv import load_dotenv
import os
from datetime import date

from .models import Project, Task


class ToDoListManager:


    MAX_PROJECTS: int
    MAX_TASKS: int
    projects: List[Project]

    def __init__(self):

        load_dotenv()
        self.MAX_PROJECTS = int(os.getenv("MAX_NUMBER_OF_PROJECT", 50))
        self.MAX_TASKS = int(os.getenv("MAX_NUMBER_OF_TASK", 200))
        self.projects = []
        print(f"ToDoList Initialized. Max Projects: {self.MAX_PROJECTS}, Max Total Tasks: {self.MAX_TASKS}")

    def _is_project_name_unique(self, name: str) -> bool:

        return not any(project.name == name for project in self.projects)

    def _validate_project_input(self, name: str, description: Optional[str]) -> Optional[str]:

        if len(name.split()) > 30:
            return "Project name exceeds the 30-word limit."
        if description and len(description.split()) > 150:
            return "Project description exceeds the 150-word limit."
        return None

    def _validate_task_input(self, title: str) -> Optional[str]:

        if len(title.split()) > 30:
            return "Task title exceeds the 30-word limit."
        return None

    def get_project_by_id(self, project_id: int) -> Optional[Project]:

        for project in self.projects:
            if project.id == project_id:
                return project
        return None

    def get_task_by_id(self, project_id: int, task_id: int) -> Tuple[Optional[Project], Optional[Task]]:

        project = self.get_project_by_id(project_id)
        if project:
            for task in project.tasks:
                if task.id == task_id:
                    return project, task
        return None, None

    def _get_total_tasks_count(self) -> int:

        return sum(len(p.tasks) for p in self.projects)

    def add_project(self, name: str, description: Optional[str] = None) -> Tuple[bool, str]:

        if len(self.projects) >= self.MAX_PROJECTS:
            return False, f"خطا: سقف تعداد پروژه ({self.MAX_PROJECTS}) رسیده است."
        validation_error = self._validate_project_input(name, description)
        if validation_error:
            return False, f"خطای اعتبارسنجی: {validation_error}"
        if not self._is_project_name_unique(name):
            return False, f"خطا: پروژه‌ای با نام '{name}' از قبل موجود است."

        try:
            new_project = Project(name=name, description=description)
            self.projects.append(new_project)
            return True, f"پروژه '{name}' با موفقیت ساخته شد. شناسه: {new_project.id}"
        except Exception as e:
            return False, f"خطای غیرمنتظره در حین ساخت پروژه: {e}"

    def list_projects(self) -> List[Dict[str, Any]]:

        if not self.projects:
            return []

        project_list = []
        for project in self.projects:
            total_tasks = len(project.tasks)
            completed_tasks = sum(1 for task in project.tasks if task.is_completed)

            project_list.append({
                "id": project.id,
                "name": project.name,
                "description": project.description,
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "created_at": project.created_at.strftime("%Y-%m-%d"),
            })

        return project_list


    def add_task(
            self,
            project_id: int,
            title: str,
            description: Optional[str] = None,
            due_date: Optional[date] = None
    ) -> Tuple[bool, str]:

        project = self.get_project_by_id(project_id)

        if not project:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."
        if self._get_total_tasks_count() >= self.MAX_TASKS:
            return False, f"خطا: سقف کل تسک‌ها ({self.MAX_TASKS}) رسیده است."
        validation_error = self._validate_task_input(title)
        if validation_error:
            return False, f"خطای اعتبارسنجی: {validation_error}"

        try:
            new_task = Task(title=title, description=description, due_date=due_date)
            project.tasks.append(new_task)
            return True, f"تسک '{title}' با موفقیت به پروژه '{project.name}' اضافه شد. شناسه تسک: {new_task.id}"
        except Exception as e:
            return False, f"خطای غیرمنتظره در حین ساخت تسک: {e}"

    def remove_task(self, project_id: int, task_id: int) -> Tuple[bool, str]:

        project, task = self.get_task_by_id(project_id, task_id)

        if not project:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."
        if not task:
            return False, f"خطا: تسکی با شناسه {task_id} در پروژه '{project.name}' یافت نشد."

        try:
            project.tasks.remove(task)
            return True, f"تسک '{task.title}' (ID: {task_id}) با موفقیت از پروژه '{project.name}' حذف شد."
        except ValueError:
            return False, "خطای داخلی در حذف تسک."

    def toggle_task_completion(self, project_id: int, task_id: int) -> Tuple[bool, str]:

        project, task = self.get_task_by_id(project_id, task_id)

        if not project:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."
        if not task:
            return False, f"خطا: تسکی با شناسه {task_id} در پروژه '{project.name}' یافت نشد."

        task.is_completed = not task.is_completed
        status = "تکمیل شده" if task.is_completed else "ناتمام"

        return True, f"وضعیت تسک '{task.title}' (ID: {task_id}) در پروژه '{project.name}' به '{status}' تغییر یافت."


    def edit_task(
            self,
            project_id: int,
            task_id: int,
            new_title: Optional[str] = None,
            new_description: Optional[str] = None,
            new_due_date: Optional[date] = None
    ) -> Tuple[bool, str]:

        project, task = self.get_task_by_id(project_id, task_id)

        if not task:
            return False, f"خطا: تسکی با شناسه {task_id} در پروژه {project_id} یافت نشد."

        changes = []

        if new_title is not None and new_title != task.title:
            validation_error = self._validate_task_input(new_title)
            if validation_error:
                return False, f"خطای اعتبارسنجی عنوان: {validation_error}"
            task.title = new_title
            changes.append("عنوان")

        if new_description is not None and new_description != task.description:
            task.description = new_description
            changes.append("توضیحات")

        if new_due_date is not None and new_due_date != task.due_date:
            task.due_date = new_due_date
            changes.append("تاریخ سررسید")

        if not changes:
            return False, "پیام: هیچ تغییری برای اعمال وجود نداشت."

        return True, f"تسک '{task_id}' در پروژه '{project.name}' با موفقیت ویرایش شد. موارد تغییر یافته: {', '.join(changes)}"

    def remove_project(self, project_id: int) -> Tuple[bool, str]:


        project = self.get_project_by_id(project_id)

        if not project:
            return False, f"خطا: پروژه‌ای با شناسه {project_id} یافت نشد."

        try:
            self.projects.remove(project)
            return True, f"پروژه '{project.name}' (ID: {project_id}) و تمام {len(project.tasks)} تسک آن با موفقیت حذف شدند."
        except ValueError:
            return False, "خطای داخلی در حذف پروژه."



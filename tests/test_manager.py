import unittest
import os
from datetime import date, timedelta
from unittest.mock import patch, MagicMock

import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from todolist.manager import ToDoListManager
from todolist.models import Project, Task


class TestToDoListManager(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        os.environ["MAX_NUMBER_OF_PROJECT"] = "3"
        os.environ["MAX_NUMBER_OF_TASK"] = "10"

    def setUp(self):


        self.manager = ToDoListManager()
        self.manager.projects = []

        Project.current_id = 1
        Task.current_id = 1


    def test_manager_initialization_with_env(self):

        self.assertEqual(self.manager.MAX_PROJECTS, 3)
        self.assertEqual(self.manager.MAX_TASKS, 10)

    def test_add_project_exceeds_max_projects(self):

        for i in range(1, 4):
            success, msg = self.manager.add_project(f"Project {i}")
            self.assertTrue(success)


        success, msg = self.manager.add_project("Project 4")
        self.assertFalse(success)

    self.assertIn("سقف تعداد پروژه (3) رسیده است.", msg)
    self.assertEqual(len(self.manager.projects), 3)


def test_add_task_exceeds_max_tasks(self):

    self.manager.add_project("Big Project")
    project_id = self.manager.projects[0].id

    for i in range(1, 11):
        success, msg = self.manager.add_task(project_id, f"Task {i}")
        self.assertTrue(success)


    success, msg = self.manager.add_task(project_id, "Task 11")
    self.assertFalse(success)
    self.assertIn("سقف کل تسک‌ها (10) رسیده است.", msg)
    self.assertEqual(self.manager.projects[0].tasks[9].title, "Task 10")


def test_project_name_uniqueness(self):

    self.manager.add_project("Unique Name")
    success, msg = self.manager.add_project("Unique Name")
    self.assertFalse(success)
    self.assertIn("پروژه‌ای با نام 'Unique Name' از قبل موجود است.", msg)


def test_project_name_word_limit(self):

    long_name = " ".join([f"word{i}" for i in range(31)])
    success, msg = self.manager.add_project(long_name)
    self.assertFalse(success)
    self.assertIn("Project name exceeds the 30-word limit.", msg)

    valid_name = " ".join([f"word{i}" for i in range(30)])
    success, _ = self.manager.add_project(valid_name)
    self.assertTrue(success)


def test_project_description_word_limit(self):

    long_desc = " ".join([f"word{i}" for i in range(151)])  # 151 کلمه
    success, msg = self.manager.add_project("Test Project", description=long_desc)
    self.assertFalse(success)
    self.assertIn("Project description exceeds the 150-word limit.", msg)

    valid_desc = " ".join([f"word{i}" for i in range(150)])  # 150 کلمه
    success, _ = self.manager.add_project("Test Project 2", description=valid_desc)
    self.assertTrue(success)


def test_task_title_word_limit(self):

    self.manager.add_project("Project A")
    project_id = self.manager.projects[0].id

    long_title = " ".join([f"word{i}" for i in range(31)])
    success, msg = self.manager.add_task(project_id, long_title)
    self.assertFalse(success)
    self.assertIn("Task title exceeds the 30-word limit.", msg)

    valid_title = " ".join([f"word{i}" for i in range(30)])
    success, _ = self.manager.add_task(project_id, valid_title)
    self.assertTrue(success)



def test_add_and_list_projects(self):

    self.manager.add_project("Project X", "Description X")
    self.manager.add_project("Project Y")


    project_x_id = self.manager.projects[0].id
    self.manager.add_task(project_x_id, "T1")
    self.manager.add_task(project_x_id, "T2")
    self.manager.toggle_task_completion(project_x_id, 1)

    projects_list = self.manager.list_projects()

    self.assertEqual(len(projects_list), 2)

    project_x = projects_list[0]
    self.assertEqual(project_x['name'], "Project X")
    self.assertEqual(project_x['total_tasks'], 2)
    self.assertEqual(project_x['completed_tasks'], 1)

    # تست اطلاعات پروژه Y
    project_y = projects_list[1]
    self.assertEqual(project_y['name'], "Project Y")
    self.assertEqual(project_y['total_tasks'], 0)
    self.assertEqual(project_y['completed_tasks'], 0)


def test_remove_project(self):
    """تست حذف پروژه."""
    self.manager.add_project("To Be Deleted")  # ID 1
    self.manager.add_project("To Remain")  # ID 2

    # افزودن تسک برای تست حذف Cascade
    project_1_id = self.manager.projects[0].id
    self.manager.add_task(project_1_id, "Task 1")

    # حذف پروژه
    success, msg = self.manager.remove_project(project_1_id)

    self.assertTrue(success)
    self.assertIn("و تمام 1 تسک آن با موفقیت حذف شدند.", msg)
    self.assertEqual(len(self.manager.projects), 1)
    self.assertEqual(self.manager.projects[0].name, "To Remain")


def test_add_and_remove_task(self):
    """تست افزودن و حذف تسک."""
    self.manager.add_project("Project Test")
    project_id = self.manager.projects[0].id


    success_add, msg_add = self.manager.add_task(project_id, "Task A")
    self.assertTrue(success_add)
    self.assertEqual(len(self.manager.projects[0].tasks), 1)

    success_remove, msg_remove = self.manager.remove_task(project_id, 1)
    self.assertTrue(success_remove)
    self.assertIn("تسک 'Task A' (ID: 1) با موفقیت از پروژه 'Project Test' حذف شد.", msg_remove)
    self.assertEqual(len(self.manager.projects[0].tasks), 0)

    success_fail, msg_fail = self.manager.remove_task(project_id, 1)
    self.assertFalse(success_fail)
    self.assertIn("تسکی با شناسه 1 در پروژه 'Project Test' یافت نشد.", msg_fail)


def test_toggle_task_completion(self):

    self.manager.add_project("Status Check")
    project_id = self.manager.projects[0].id
    self.manager.add_task(project_id, "Task Status")  # ID 1
    task = self.manager.projects[0].tasks[0]

    self.assertFalse(task.is_completed)

    success, msg = self.manager.toggle_task_completion(project_id, 1)
    self.assertTrue(success)
    self.assertTrue(task.is_completed)
    self.assertIn("به 'تکمیل شده' تغییر یافت.", msg)

    success, msg = self.manager.toggle_task_completion(project_id, 1)
    self.assertTrue(success)
    self.assertFalse(task.is_completed)
    self.assertIn("به 'ناتمام' تغییر یافت.", msg)


def test_edit_task(self):

    today = date.today()
    tomorrow = today + timedelta(days=1)

    self.manager.add_project("Edit Test")
    project_id = self.manager.projects[0].id
    self.manager.add_task(project_id, "Old Title", "Old Desc", today)
    task = self.manager.projects[0].tasks[0]


    success, msg = self.manager.edit_task(
        project_id, 1,
        new_title="New Title",
        new_description="New Desc"
    )
    self.assertTrue(success)
    self.assertIn("عنوان", msg)
    self.assertIn("توضیحات", msg)
    self.assertEqual(task.title, "New Title")
    self.assertEqual(task.description, "New Desc")

    success, msg = self.manager.edit_task(project_id, 1, new_due_date=tomorrow)
    self.assertTrue(success)
    self.assertIn("تاریخ سررسید", msg)
    self.assertEqual(task.due_date, tomorrow)

    success_no_change, msg_no_change = self.manager.edit_task(
        project_id, 1,
        new_title="New Title",
        new_due_date=tomorrow
    )
    self.assertFalse(success_no_change)
    self.assertIn("هیچ تغییری برای اعمال وجود نداشت.", msg_no_change)


def test_edit_task_word_limit_validation(self):

    self.manager.add_project("Project V")
    project_id = self.manager.projects[0].id
    self.manager.add_task(project_id, "Valid Title")  # ID 1

    long_title = " ".join([f"word{i}" for i in range(31)])  # 31 کلمه

    success, msg = self.manager.edit_task(project_id, 1, new_title=long_title)

    self.assertFalse(success)
    self.assertIn("خطای اعتبارسنجی عنوان: Task title exceeds the 30-word limit.", msg)
    self.assertEqual(self.manager.projects[0].tasks[0].title, "Valid Title")  # باید برنگردد



if __name__ == '__main__':

    unittest.main()




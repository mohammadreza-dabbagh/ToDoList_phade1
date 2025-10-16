import unittest
import os
from datetime import date, timedelta
from unittest.mock import patch, MagicMock

# تنظیم PATH برای import کردن ماژول‌های todolist
import sys

# فرض می‌کنیم که این فایل در tests/ قرار دارد و todolist در پوشه والد (..)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import کلاس‌های اصلی اپلیکیشن
from todolist.manager import ToDoListManager
from todolist.models import Project, Task


# فرض می‌کنیم فایل .env برای تست‌ها در ریشه پروژه وجود دارد
class TestToDoListManager(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """آماده‌سازی محیط برای کل کلاس تست."""
        # در طول تست، متغیرهای محیطی را برای سقف‌های تعریف شده شبیه‌سازی می‌کنیم
        os.environ["MAX_NUMBER_OF_PROJECT"] = "3"
        os.environ["MAX_NUMBER_OF_TASK"] = "10"

    def setUp(self):
        """راه‌اندازی مجدد Manager قبل از هر تست."""
        # ToDoListManager را با سقف‌های جدید (3 پروژه، 10 تسک) مقداردهی اولیه می‌کنیم
        self.manager = ToDoListManager()
        self.manager.projects = []  # اطمینان از پاک بودن لیست پروژه‌ها قبل از هر تست
        # Reset ID counters for predictable IDs in tests (اختیاری اما مفید)
        Project.current_id = 1
        Task.current_id = 1

    # ----------------------------------------------------
    # I. تست نیازمندی‌های غیرعملیاتی (Non-Functional Requirements)
    # ----------------------------------------------------

    def test_manager_initialization_with_env(self):
        """تست می‌کند که ثابت‌های MAX_PROJECTS و MAX_TASKS به‌درستی از .env خوانده شده‌اند."""
        self.assertEqual(self.manager.MAX_PROJECTS, 3)
        self.assertEqual(self.manager.MAX_TASKS, 10)

    def test_add_project_exceeds_max_projects(self):
        """تست کنترل سقف تعداد پروژه‌ها (NFR)."""
        # پر کردن سقف پروژه‌ها (3 پروژه)
        for i in range(1, 4):
            success, msg = self.manager.add_project(f"Project {i}")
            self.assertTrue(success)

        # تلاش برای افزودن پروژه چهارم
        success, msg = self.manager.add_project("Project 4")
        self.assertFalse(success)
        self.assertIn("سقف تعداد پروژه (3) رسیده است.", msg)
        self.assertEqual(len(self.manager.projects), 3)

    def test_add_task_exceeds_max_tasks(self):
        """تست کنترل سقف تعداد کل تسک‌ها (NFR)."""
        # ایجاد یک پروژه برای نگهداری تسک‌ها
        self.manager.add_project("Big Project")
        project_id = self.manager.projects[0].id

        # افزودن 10 تسک (رسیدن به سقف)
        for i in range(1, 11):
            success, msg = self.manager.add_task(project_id, f"Task {i}")
            self.assertTrue(success)

        # تلاش برای افزودن تسک یازدهم
        success, msg = self.manager.add_task(project_id, "Task 11")
        self.assertFalse(success)
        self.assertIn("سقف کل تسک‌ها (10) رسیده است.", msg)
        self.assertEqual(self.manager.projects[0].tasks[9].title, "Task 10")

    # ----------------------------------------------------
    # II. تست Acceptance Criteria (اعتبارسنجی‌ها)
    # ----------------------------------------------------

    def test_project_name_uniqueness(self):
        """تست می‌کند که نام پروژه باید یکتا باشد."""
        self.manager.add_project("Unique Name")
        success, msg = self.manager.add_project("Unique Name")
        self.assertFalse(success)
        self.assertIn("پروژه‌ای با نام 'Unique Name' از قبل موجود است.", msg)

    def test_project_name_word_limit(self):
        """تست محدودیت ۳۰ واژه‌ای برای نام پروژه."""
        long_name = " ".join([f"word{i}" for i in range(31)])  # 31 کلمه
        success, msg = self.manager.add_project(long_name)
        self.assertFalse(success)
        self.assertIn("Project name exceeds the 30-word limit.", msg)

        valid_name = " ".join([f"word{i}" for i in range(30)])  # 30 کلمه
        success, _ = self.manager.add_project(valid_name)
        self.assertTrue(success)

    def test_project_description_word_limit(self):
        """تست محدودیت ۱۵۰ واژه‌ای برای توضیحات پروژه."""
        long_desc = " ".join([f"word{i}" for i in range(151)])  # 151 کلمه
        success, msg = self.manager.add_project("Test Project", description=long_desc)
        self.assertFalse(success)
        self.assertIn("Project description exceeds the 150-word limit.", msg)

        valid_desc = " ".join([f"word{i}" for i in range(150)])  # 150 کلمه
        success, _ = self.manager.add_project("Test Project 2", description=valid_desc)
        self.assertTrue(success)

    def test_task_title_word_limit(self):
        """تست محدودیت ۳۰ واژه‌ای برای عنوان تسک."""
        self.manager.add_project("Project A")
        project_id = self.manager.projects[0].id

        long_title = " ".join([f"word{i}" for i in range(31)])  # 31 کلمه
        success, msg = self.manager.add_task(project_id, long_title)
        self.assertFalse(success)
        self.assertIn("Task title exceeds the 30-word limit.", msg)

        valid_title = " ".join([f"word{i}" for i in range(30)])  # 30 کلمه
        success, _ = self.manager.add_task(project_id, valid_title)
        self.assertTrue(success)

    # ----------------------------------------------------
    # III. تست عملیات CRUD (Project & Task)
    # ----------------------------------------------------

    def test_add_and_list_projects(self):
        """تست ساخت پروژه و متد list_projects."""
        self.manager.add_project("Project X", "Description X")
        self.manager.add_project("Project Y")

        # افزودن تسک برای تست شمارش
        project_x_id = self.manager.projects[0].id
        self.manager.add_task(project_x_id, "T1")
        self.manager.add_task(project_x_id, "T2")
        self.manager.toggle_task_completion(project_x_id, 1)  # T1 را کامل کن

        projects_list = self.manager.list_projects()

        self.assertEqual(len(projects_list), 2)

        # تست اطلاعات پروژه X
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

        # افزودن تسک
        success_add, msg_add = self.manager.add_task(project_id, "Task A")  # ID 1
        self.assertTrue(success_add)
        self.assertEqual(len(self.manager.projects[0].tasks), 1)

        # حذف تسک
        success_remove, msg_remove = self.manager.remove_task(project_id, 1)
        self.assertTrue(success_remove)
        self.assertIn("تسک 'Task A' (ID: 1) با موفقیت از پروژه 'Project Test' حذف شد.", msg_remove)
        self.assertEqual(len(self.manager.projects[0].tasks), 0)

        # تلاش برای حذف مجدد
        success_fail, msg_fail = self.manager.remove_task(project_id, 1)
        self.assertFalse(success_fail)
        self.assertIn("تسکی با شناسه 1 در پروژه 'Project Test' یافت نشد.", msg_fail)

    def test_toggle_task_completion(self):
        """تست تغییر وضعیت تکمیل شدن تسک."""
        self.manager.add_project("Status Check")
        project_id = self.manager.projects[0].id
        self.manager.add_task(project_id, "Task Status")  # ID 1
        task = self.manager.projects[0].tasks[0]

        # وضعیت اولیه
        self.assertFalse(task.is_completed)

        # تغییر وضعیت به تکمیل شده
        success, msg = self.manager.toggle_task_completion(project_id, 1)
        self.assertTrue(success)
        self.assertTrue(task.is_completed)
        self.assertIn("به 'تکمیل شده' تغییر یافت.", msg)

        # تغییر وضعیت به ناتمام
        success, msg = self.manager.toggle_task_completion(project_id, 1)
        self.assertTrue(success)
        self.assertFalse(task.is_completed)
        self.assertIn("به 'ناتمام' تغییر یافت.", msg)

    def test_edit_task(self):
        """تست ویرایش تسک (عنوان، توضیحات، تاریخ)."""
        today = date.today()
        tomorrow = today + timedelta(days=1)

        self.manager.add_project("Edit Test")
        project_id = self.manager.projects[0].id
        self.manager.add_task(project_id, "Old Title", "Old Desc", today)  # ID 1
        task = self.manager.projects[0].tasks[0]

        # 1. ویرایش عنوان و توضیحات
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

        # 2. ویرایش تاریخ سررسید
        success, msg = self.manager.edit_task(project_id, 1, new_due_date=tomorrow)
        self.assertTrue(success)
        self.assertIn("تاریخ سررسید", msg)
        self.assertEqual(task.due_date, tomorrow)

        # 3. عدم تغییر
        success_no_change, msg_no_change = self.manager.edit_task(
            project_id, 1,
            new_title="New Title",
            new_due_date=tomorrow
        )
        self.assertFalse(success_no_change)
        self.assertIn("هیچ تغییری برای اعمال وجود نداشت.", msg_no_change)

    def test_edit_task_word_limit_validation(self):
        """تست می‌کند که اعتبارسنجی واژه هنگام ویرایش عنوان تسک اعمال می‌شود."""
        self.manager.add_project("Project V")
        project_id = self.manager.projects[0].id
        self.manager.add_task(project_id, "Valid Title")  # ID 1

        long_title = " ".join([f"word{i}" for i in range(31)])  # 31 کلمه

        success, msg = self.manager.edit_task(project_id, 1, new_title=long_title)

        self.assertFalse(success)
        self.assertIn("خطای اعتبارسنجی عنوان: Task title exceeds the 30-word limit.", msg)
        self.assertEqual(self.manager.projects[0].tasks[0].title, "Valid Title")  # باید برنگردد


# اگر این فایل به‌طور مستقیم اجرا شود، تست‌ها اجرا می‌شوند.
if __name__ == '__main__':
    # برای اجرای تست‌ها کافی است دستور زیر را در ترمینال در ریشه پروژه اجرا کنید:
    # poetry run python -m unittest tests.test_manager
    unittest.main()
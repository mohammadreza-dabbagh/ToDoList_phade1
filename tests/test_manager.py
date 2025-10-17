import unittest
import os
from datetime import date, timedelta
from typing import List

# تنظیم MAX_NUMBER_OF_PROJECT و MAX_NUMBER_OF_TASK برای اجرای تست‌ها
os.environ["MAX_NUMBER_OF_PROJECT"] = "3"
os.environ["MAX_NUMBER_OF_TASK"] = "10"

from todolist.manager import ToDoListManager
# ایمپورت شمارنده‌های ID از models برای ریست کردن در هر تست
from todolist.models import task_id_generator, project_id_generator


class TestToDoListManager(unittest.TestCase):
    """کلاس تست برای ToDoListManager."""

    def setUp(self):
        """
        راه‌اندازی متغیرهای تست قبل از هر متد تست.
        نکته: برای اطمینان از اینکه هر تست با IDها از ابتدا (۱) شروع می‌شود،
        شمارنده‌های ID را ریست می‌کنیم.
        """
        self.manager = ToDoListManager()
        self.project_name = "Project Alpha"
        self.task_title = "Buy groceries"
        self.due_date = date.today() + timedelta(days=7)
        self.long_title = " ".join([f"Word{i}" for i in range(31)])

        # ********** خطوط حیاتی برای رفع Failureها **********
        # ریست کردن شمارنده‌های ID برای Task و Project
        task_id_generator.current_id = 0
        project_id_generator.current_id = 0
        # *************************************************

        # اضافه کردن یک پروژه پیش‌فرض که شناسه آن همیشه 1 باشد
        success, msg = self.manager.add_project(self.project_name, "A test project.")
        self.assertTrue(success, f"Setup failed: {msg}")
        self.project_id = self.manager.projects[0].id  # باید 1 باشد

        # اضافه کردن یک تسک پیش‌فرض که شناسه آن همیشه 1 باشد
        success, msg = self.manager.add_task(self.project_id, self.task_title, due_date=self.due_date)
        self.assertTrue(success, f"Setup failed: {msg}")
        self.task_id = self.manager.projects[0].tasks[0].id  # باید 1 باشد

    def tearDown(self):
        """پاکسازی پس از هر تست (اختیاری)."""
        pass

    # --- تست‌های Project ---

    def test_add_and_list_project(self):
        """تست افزودن و لیست کردن پروژه‌ها."""
        # تست اضافه کردن یک پروژه جدید
        project_name_2 = "Project Beta"
        success, msg = self.manager.add_project(project_name_2, "Another test project.")
        self.assertTrue(success, msg)
        self.assertEqual(len(self.manager.projects), 2)

        # تست لیست کردن پروژه‌ها
        projects = self.manager.list_projects()
        self.assertEqual(len(projects), 2)
        self.assertIn(project_name_2, [p['name'] for p in projects])

    def test_add_project_max_limit(self):
        """تست محدودیت حداکثر تعداد پروژه."""
        self.manager.add_project("P2")
        self.manager.add_project("P3")
        # اکنون سقف 3 پروژه پر شده است
        success, msg = self.manager.add_project("P4")
        self.assertFalse(success)
        self.assertIn("خطا: سقف تعداد پروژه (3) رسیده است.", msg)
        self.assertEqual(len(self.manager.projects), 3)

    def test_add_project_duplicate_name(self):
        """تست عدم افزودن پروژه با نام تکراری."""
        success, msg = self.manager.add_project(self.project_name, "Duplicate test.")
        self.assertFalse(success)
        self.assertIn("خطا: پروژه‌ای با نام 'Project Alpha' از قبل موجود است.", msg)

    def test_add_project_word_limit_validation(self):
        """تست اعتبارسنجی واژه هنگام افزودن پروژه (نام و توضیحات)."""
        # تست نام پروژه طولانی
        long_name = self.long_title
        success, msg = self.manager.add_project(long_name, "Valid description.")
        self.assertFalse(success)
        self.assertIn("خطای اعتبارسنجی نام: Project name exceeds the 30-word limit.", msg)

        # تست توضیحات پروژه طولانی
        long_description = " ".join([f"word{i}" for i in range(151)])
        success, msg = self.manager.add_project("Project Long Desc", long_description)
        self.assertFalse(success)
        self.assertIn("خطای اعتبارسنجی توضیحات: Project description exceeds the 150-word limit.", msg)

    def test_remove_project(self):
        """تست حذف یک پروژه موجود."""
        project_name_to_remove = "Project To Remove"
        self.manager.add_project(project_name_to_remove)

        # پیدا کردن ID پروژه برای حذف
        remove_id = next(p.id for p in self.manager.projects if p.name == project_name_to_remove)

        success, msg = self.manager.remove_project(remove_id)
        self.assertTrue(success, msg)
        self.assertNotIn(project_name_to_remove, [p.name for p in self.manager.projects])
        self.assertEqual(len(self.manager.projects), 1)  # Project Alpha باقی می‌ماند

        # تست حذف پروژه ناموجود
        success, msg = self.manager.remove_project(999)
        self.assertFalse(success)
        self.assertIn("خطا: پروژه‌ای با شناسه 999 یافت نشد.", msg)

    def test_remove_project_updates_total_task_count(self):
        """تست می‌کند که حذف پروژه، total_tasks_count را بروزرسانی می‌کند."""
        self.manager.add_project("Temp Project", "Holds tasks.")
        temp_project_id = self.manager.projects[-1].id
        self.manager.add_task(temp_project_id, "Task 1")
        self.manager.add_task(temp_project_id, "Task 2")

        # اکنون باید 3 تسک کلی داشته باشیم (1 از Alpha + 2 از Temp)
        self.assertEqual(self.manager.total_tasks_count, 3)

        # حذف Temp Project (2 تسک داشت)
        success, msg = self.manager.remove_project(temp_project_id)
        self.assertTrue(success)

        # باید به 1 تسک برگردد
        self.assertEqual(self.manager.total_tasks_count, 1)

    # --- تست‌های Task ---

    def test_add_and_remove_task(self):
        """تست افزودن و حذف تسک."""
        # تسک پیش‌فرض (ID=1) در setUp اضافه شده است.
        self.assertEqual(len(self.manager.projects[0].tasks), 1)

        # اضافه کردن تسک دوم
        task_title_2 = "Take out the trash"
        success_add, msg_add = self.manager.add_task(self.project_id, task_title_2)
        self.assertTrue(success_add, msg_add)
        self.assertEqual(len(self.manager.projects[0].tasks), 2)
        self.assertEqual(self.manager.total_tasks_count, 2)

        # حذف تسک پیش‌فرض (ID: 1)
        success_remove, msg_remove = self.manager.remove_task(self.project_id, self.task_id)
        self.assertTrue(success_remove, msg_remove)
        self.assertEqual(len(self.manager.projects[0].tasks), 1)
        self.assertEqual(self.manager.total_tasks_count, 1)

        # تست حذف تسک ناموجود
        success_fail, msg_fail = self.manager.remove_task(self.project_id, 999)
        self.assertFalse(success_fail)
        self.assertIn("خطا: تسکی با شناسه 999 در پروژه 'Project Alpha' یافت نشد.", msg_fail)

    def test_add_task_max_limit(self):
        """تست محدودیت حداکثر تعداد تسک."""

        # 1 تسک در setUp اضافه شده است.
        for i in range(2, self.manager.MAX_TASKS + 1):
            self.manager.add_task(self.project_id, f"Task {i}")

        self.assertEqual(self.manager.total_tasks_count, self.manager.MAX_TASKS)  # باید 10 باشد

        # افزودن تسک یازدهم باید شکست بخورد
        success, msg = self.manager.add_task(self.project_id, "Extra Task")
        self.assertFalse(success)
        self.assertIn("خطا: سقف کل تسک‌ها (10) رسیده است.", msg)

    def test_toggle_task_completion(self):
        """تست تغییر وضعیت تکمیل شدن تسک."""
        # وضعیت اولیه: False
        task = self.manager.projects[0].tasks[0]
        self.assertFalse(task.is_completed)

        # تغییر وضعیت به True
        success, msg = self.manager.toggle_task_completion(self.project_id, self.task_id)
        self.assertTrue(success, msg)
        self.assertTrue(task.is_completed)
        self.assertIn("تکمیل شده", msg)

        # تغییر وضعیت به False
        success, msg = self.manager.toggle_task_completion(self.project_id, self.task_id)
        self.assertTrue(success, msg)
        self.assertFalse(task.is_completed)
        self.assertIn("ناتمام", msg)

        # تست تغییر وضعیت تسک ناموجود
        success, msg = self.manager.toggle_task_completion(self.project_id, 999)
        self.assertFalse(success)
        self.assertIn("خطا: تسکی با شناسه 999 در پروژه 'Project Alpha' یافت نشد.", msg)

    def test_edit_task(self):
        """تست ویرایش تسک (عنوان، توضیحات، تاریخ)."""
        new_title = "New Task Title"
        new_description = "Updated description."
        new_due_date = date.today() + timedelta(days=10)

        # ویرایش هر سه فیلد
        success, msg = self.manager.edit_task(
            self.project_id, self.task_id,
            new_title=new_title,
            new_description=new_description,
            new_due_date=new_due_date
        )
        self.assertTrue(success, msg)

        task = self.manager.projects[0].tasks[0]
        self.assertEqual(task.title, new_title)
        self.assertEqual(task.description, new_description)
        self.assertEqual(task.due_date, new_due_date)
        self.assertIn("عنوان, توضیحات, تاریخ سررسید", msg)

        # تست ویرایش تسک ناموجود
        success, msg = self.manager.edit_task(self.project_id, 999, new_title="Test")
        self.assertFalse(success)
        self.assertIn("خطا: تسکی با شناسه 999 در پروژه 'Project Alpha' یافت نشد.", msg)

    def test_edit_task_word_limit_validation(self):
        """تست می‌کند که اعتبارسنجی واژه هنگام ویرایش عنوان تسک اعمال می‌شود."""

        # تست ویرایش با عنوان طولانی
        success, msg = self.manager.edit_task(
            self.project_id, self.task_id,
            new_title=self.long_title
        )
        self.assertFalse(success)
        # پیام خطا باید دقیقاً با چیزی که در manager.py تعریف شده است مطابقت داشته باشد
        self.assertIn("خطای اعتبارسنجی عنوان: Task title exceeds the 30-word limit.", msg)

        # تست ویرایش با توضیحات طولانی
        long_description = " ".join([f"word{i}" for i in range(151)])
        success, msg = self.manager.edit_task(
            self.project_id, self.task_id,
            new_description=long_description
        )
        self.assertFalse(success)
        self.assertIn("خطای اعتبارسنجی توضیحات: Task description exceeds the 150-word limit.", msg)

    def test_get_tasks_by_project(self):
        """تست واکشی تسک‌ها بر اساس پروژه."""
        # تسک پیش‌فرض در setUp اضافه شده است.
        self.manager.add_task(self.project_id, "Another Task")

        tasks = self.manager.projects[0].tasks
        self.assertEqual(len(tasks), 2)

        task_titles = [t.title for t in tasks]
        self.assertIn(self.task_title, task_titles)
        self.assertIn("Another Task", task_titles)

    def test_find_task_in_non_existent_project(self):
        """تست تلاش برای یافتن تسک در پروژه‌ای که وجود ندارد."""
        # تلاش برای حذف یک تسک از پروژه 999 (ناموجود)
        success, msg = self.manager.remove_task(999, self.task_id)
        self.assertFalse(success)
        self.assertIn("خطا: پروژه‌ای با شناسه 999 یافت نشد.", msg)

    def test_add_task_long_description_validation(self):
        """تست اعتبارسنجی توضیحات هنگام افزودن تسک."""
        long_description = " ".join([f"word{i}" for i in range(151)])
        success, msg = self.manager.add_task(
            self.project_id,
            "Short Title",
            description=long_description
        )
        self.assertFalse(success)
        self.assertIn("خطای اعتبارسنجی توضیحات: Task description exceeds the 150-word limit.", msg)

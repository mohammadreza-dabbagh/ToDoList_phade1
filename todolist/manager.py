# todolist/todo_list_app/manager.py
from typing import List
from dotenv import load_dotenv  # برای خواندن مقادیر از .env [cite: 143]
import os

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
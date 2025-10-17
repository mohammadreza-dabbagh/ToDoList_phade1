To-Do List Application Core Manager

This project implements the core business logic for a feature-rich To-Do List application using Python. It provides a robust, modular system for managing projects and associated tasks, complete with validation and dynamic configuration.

🌟 Key Features

The ToDoListManager class handles all essential functionalities:

Project Management: Create, list, and delete project entities.

Task Management (CRUD): Add, remove, edit, and toggle the completion status of tasks within specific projects.

Word Limit Validation: Enforces strict word count limits on project names (30 words), project descriptions (150 words), and task titles and descriptions.

Capacity Limits: Dynamically enforces maximum limits on the total number of projects and total number of tasks across all projects, configurable via environment variables.

Modular Design: Uses separate Python modules for data models (models.py) and business logic (manager.py).

⚙️ Setup and Installation

This project uses Poetry for dependency management.

Prerequisites

You must have Python (3.8+) and Poetry installed on your system.

Installation Steps

Clone the Repository:

git clone [https://github.com/mohammadreza-dabbagh/ToDoList_phade1.git](https://github.com/mohammadreza-dabbagh/ToDoList_phade1.git)
cd ToDoList_phade1


Install Dependencies:
Poetry will read the pyproject.toml file and install all required packages into a dedicated virtual environment.

poetry install


✅ Running Tests

The project includes a comprehensive test suite using Python's built-in unittest module to ensure all business rules and validation logic function correctly.

To run all tests:

poetry run python -m unittest tests.test_manager


A successful run should result in the OK status, confirming the integrity of the core logic.

🛠 Configuration

The system limits can be customized using environment variables:

Variable

Default Value

Description

MAX_NUMBER_OF_PROJECT

5

The maximum number of projects allowed in the list.

MAX_NUMBER_OF_TASK

20

The maximum number of tasks allowed across ALL projects.

Example (using a .env file or terminal)

# Example command line setting:
export MAX_NUMBER_OF_PROJECT=10


📂 Project Structure

.
├── todolist/
│   ├── __init__.py
│   ├── manager.py          # Core business logic (ToDoListManager)
│   └── models.py           # Data models (Project, Task) and ID management
├── tests/
│   ├── __init__.py
│   └── test_manager.py     # Unit tests for ToDoListManager
├── pyproject.toml          # Poetry configuration and dependencies
└── poetry.lock             # Exact dependency versions

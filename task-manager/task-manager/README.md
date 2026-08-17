# Task Manager

A simple web-based task manager built with Flask and SQLite. Supports adding,
viewing, editing, deleting, searching, and filtering tasks — both through a
server-rendered web UI and a JSON REST API.

## Features
- Create / view / edit / delete tasks
- Search tasks by title or description (`?q=`)
- Filter tasks by status (`?status=pending|in_progress|done`) and priority (`?priority=low|medium|high`)
- Server-side validation with clear error messages
- JSON API under `/api/tasks` for programmatic access and automated testing

## Tech stack
- Python 3.11+
- Flask 3, Flask-SQLAlchemy
- SQLite (file-based, zero setup)
- pytest for automated tests

## Project structure
```
task-manager/
├── app.py                 # Flask app factory / entry point
├── extensions.py          # Shared SQLAlchemy instance
├── models.py               # Task model
├── validators.py          # Input validation
├── routes.py               # HTML views + JSON API routes
├── templates/               # Jinja2 templates
├── static/css/style.css      # Styling
├── tests/test_app.py         # pytest test suite
├── requirements.txt
└── .github/workflows/ci.yml  # Runs tests on every push/PR
```

## Local setup

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd task-manager

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

The app will be available at `http://127.0.0.1:5000`.

## Running tests

```bash
pytest -v
```

## API reference

| Method | Endpoint            | Description              |
|--------|----------------------|---------------------------|
| GET    | `/api/tasks`          | List tasks (supports `q`, `status`, `priority`) |
| GET    | `/api/tasks/<id>`      | Get one task |
| POST   | `/api/tasks`          | Create a task |
| PUT/PATCH | `/api/tasks/<id>`   | Update a task |
| DELETE | `/api/tasks/<id>`      | Delete a task |

Example:
```bash
curl -X POST http://127.0.0.1:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Finish report", "priority": "high", "due_date": "2026-06-18"}'
```

## Git workflow for the team

1. `main` is always deployable — never push directly to it.
2. Create a feature branch per task: `git checkout -b feature/<short-name>`.
3. Commit in small, descriptive chunks: `git commit -m "Add search/filter to task list"`.
4. Push and open a Pull Request into `main`.
5. At least one teammate reviews before merging.
6. Make sure the **GitHub Actions** check is green before merging.
7. Pull `main` and rebase your branch regularly to avoid large conflicts.

## Notes for the autograder / instructor repo
This repo ships its own `.github/workflows/ci.yml` that runs `pytest`. If your
GitHub Classroom repository already provides a protected autograder workflow,
**do not overwrite or delete it** — merge this one alongside it, or remove
this file if it conflicts, and rely on the Classroom-provided workflow instead.

"""
Basic test suite for the Task Manager.
Covers: create, read, update, delete, search, filter, and validation errors.

Run with:  pytest -v
"""
import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_index_loads(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_create_task_api(client):
    resp = client.post("/api/tasks", json={"title": "Write report", "priority": "high"})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["title"] == "Write report"
    assert data["priority"] == "high"
    assert data["status"] == "pending"


def test_create_task_missing_title_fails(client):
    resp = client.post("/api/tasks", json={"description": "no title here"})
    assert resp.status_code == 400
    assert "title" in resp.get_json()["errors"]


def test_get_task(client):
    created = client.post("/api/tasks", json={"title": "Task A"}).get_json()
    resp = client.get(f"/api/tasks/{created['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["title"] == "Task A"


def test_get_nonexistent_task_returns_404(client):
    resp = client.get("/api/tasks/9999")
    assert resp.status_code == 404


def test_update_task(client):
    created = client.post("/api/tasks", json={"title": "Old title"}).get_json()
    resp = client.patch(f"/api/tasks/{created['id']}", json={"title": "New title", "status": "done"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["title"] == "New title"
    assert data["status"] == "done"


def test_update_with_invalid_status_fails(client):
    created = client.post("/api/tasks", json={"title": "Task"}).get_json()
    resp = client.patch(f"/api/tasks/{created['id']}", json={"status": "not_a_status"})
    assert resp.status_code == 400


def test_delete_task(client):
    created = client.post("/api/tasks", json={"title": "To delete"}).get_json()
    resp = client.delete(f"/api/tasks/{created['id']}")
    assert resp.status_code == 200

    follow_up = client.get(f"/api/tasks/{created['id']}")
    assert follow_up.status_code == 404


def test_search_by_title(client):
    client.post("/api/tasks", json={"title": "Buy groceries"})
    client.post("/api/tasks", json={"title": "Write essay"})

    resp = client.get("/api/tasks?q=groceries")
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "Buy groceries"


def test_filter_by_status_and_priority(client):
    client.post("/api/tasks", json={"title": "T1", "status": "done", "priority": "low"})
    client.post("/api/tasks", json={"title": "T2", "status": "pending", "priority": "high"})

    resp = client.get("/api/tasks?status=done")
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "T1"

    resp = client.get("/api/tasks?priority=high")
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["title"] == "T2"


def test_invalid_due_date_format_rejected(client):
    resp = client.post("/api/tasks", json={"title": "Bad date", "due_date": "18-06-2026"})
    assert resp.status_code == 400
    assert "due_date" in resp.get_json()["errors"]

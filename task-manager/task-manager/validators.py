"""Input validation helpers for Task Manager forms/API payloads."""
from datetime import datetime
from models import Task


class ValidationError(Exception):
    """Raised when submitted task data fails validation."""
    def __init__(self, errors: dict):
        super().__init__("Validation failed")
        self.errors = errors


def validate_task_data(data: dict, partial: bool = False) -> dict:
    """
    Validate raw form/JSON data for creating or updating a Task.
    Returns a cleaned dict ready to assign to a Task instance.
    Raises ValidationError with a dict of field -> message on failure.
    """
    errors = {}
    cleaned = {}

    title = (data.get("title") or "").strip()
    if not title and not partial:
        errors["title"] = "Title is required."
    elif title and len(title) > 150:
        errors["title"] = "Title must be at most 150 characters."
    if title:
        cleaned["title"] = title

    description = (data.get("description") or "").strip()
    if len(description) > 1000:
        errors["description"] = "Description must be at most 1000 characters."
    cleaned["description"] = description

    status = (data.get("status") or "pending").strip().lower()
    if status not in Task.VALID_STATUSES:
        errors["status"] = f"Status must be one of {Task.VALID_STATUSES}."
    else:
        cleaned["status"] = status

    priority = (data.get("priority") or "medium").strip().lower()
    if priority not in Task.VALID_PRIORITIES:
        errors["priority"] = f"Priority must be one of {Task.VALID_PRIORITIES}."
    else:
        cleaned["priority"] = priority

    due_date_raw = (data.get("due_date") or "").strip()
    if due_date_raw:
        try:
            cleaned["due_date"] = datetime.strptime(due_date_raw, "%Y-%m-%d").date()
        except ValueError:
            errors["due_date"] = "Due date must be in YYYY-MM-DD format."
    else:
        cleaned["due_date"] = None

    if errors:
        raise ValidationError(errors)

    return cleaned

"""
Routes for the Task Manager.

Two layers are exposed:
  - HTML views under /            (server-rendered, for humans)
  - JSON API under /api/tasks     (for the autograder / programmatic tests)
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from extensions import db
from models import Task
from validators import validate_task_data, ValidationError

bp = Blueprint("tasks", __name__)


# ---------------------------------------------------------------- helpers --
def _apply_search_and_filter(query):
    """Apply ?q=, ?status=, ?priority= query params to a Task query."""
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip().lower()
    priority = request.args.get("priority", "").strip().lower()

    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(Task.title.ilike(like), Task.description.ilike(like))
        )
    if status in Task.VALID_STATUSES:
        query = query.filter(Task.status == status)
    if priority in Task.VALID_PRIORITIES:
        query = query.filter(Task.priority == priority)
    return query


# ---------------------------------------------------------------- HTML UI --
@bp.route("/")
def index():
    query = _apply_search_and_filter(Task.query)
    tasks = query.order_by(Task.created_at.desc()).all()
    return render_template(
        "index.html",
        tasks=tasks,
        q=request.args.get("q", ""),
        status=request.args.get("status", ""),
        priority=request.args.get("priority", ""),
    )


@bp.route("/tasks/new", methods=["GET", "POST"])
def new_task():
    if request.method == "POST":
        try:
            cleaned = validate_task_data(request.form)
        except ValidationError as e:
            for msg in e.errors.values():
                flash(msg, "error")
            return render_template("task_form.html", task=request.form, mode="create"), 400

        task = Task(**cleaned)
        db.session.add(task)
        db.session.commit()
        flash("Task created successfully.", "success")
        return redirect(url_for("tasks.index"))

    return render_template("task_form.html", task=None, mode="create")


@bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)

    if request.method == "POST":
        try:
            cleaned = validate_task_data(request.form)
        except ValidationError as e:
            for msg in e.errors.values():
                flash(msg, "error")
            return render_template("task_form.html", task=request.form, mode="edit", task_id=task_id), 400

        for field, value in cleaned.items():
            setattr(task, field, value)
        db.session.commit()
        flash("Task updated successfully.", "success")
        return redirect(url_for("tasks.index"))

    return render_template("task_form.html", task=task, mode="edit", task_id=task_id)


@bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("tasks.index"))


@bp.route("/tasks/<int:task_id>")
def view_task(task_id):
    task = Task.query.get_or_404(task_id)
    return render_template("task_detail.html", task=task)


# ---------------------------------------------------------------- JSON API --
@bp.route("/api/tasks", methods=["GET"])
def api_list_tasks():
    query = _apply_search_and_filter(Task.query)
    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tasks]), 200


@bp.route("/api/tasks/<int:task_id>", methods=["GET"])
def api_get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify(task.to_dict()), 200


@bp.route("/api/tasks", methods=["POST"])
def api_create_task():
    payload = request.get_json(silent=True) or {}
    try:
        cleaned = validate_task_data(payload)
    except ValidationError as e:
        return jsonify({"errors": e.errors}), 400

    task = Task(**cleaned)
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@bp.route("/api/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def api_update_task(task_id):
    task = Task.query.get_or_404(task_id)
    payload = request.get_json(silent=True) or {}
    try:
        cleaned = validate_task_data(payload, partial=(request.method == "PATCH"))
    except ValidationError as e:
        return jsonify({"errors": e.errors}), 400

    for field, value in cleaned.items():
        setattr(task, field, value)
    db.session.commit()
    return jsonify(task.to_dict()), 200


@bp.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def api_delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"deleted": task_id}), 200

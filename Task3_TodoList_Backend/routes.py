"""REST endpoints for creating and managing tasks."""

from datetime import date

from flask import Blueprint, jsonify, request
from models import Task, db


tasks_bp = Blueprint("tasks", __name__)
VALID_PRIORITIES = {"low", "medium", "high"}


def read_task_data(data, existing_task=None):
    """Validate JSON fields and return values ready to save.

    For updates, omitted fields keep their current values. A supplied empty
    title is still rejected, and a supplied due_date must use YYYY-MM-DD.
    """
    values = {}
    if "title" in data or existing_task is None:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            return None, "Title is required and cannot be empty."
        values["title"] = title.strip()

    if "priority" in data:
        priority = data["priority"]
        if not isinstance(priority, str) or priority.lower() not in VALID_PRIORITIES:
            return None, "Priority must be low, medium, or high."
        values["priority"] = priority.lower()
    elif existing_task is None:
        values["priority"] = "medium"

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return None, "Description must be a string or null."
        values["description"] = description
    elif existing_task is None:
        values["description"] = None

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return None, "Completed must be true or false."
        values["completed"] = data["completed"]
    elif existing_task is None:
        values["completed"] = False

    if "category" in data:
        category = data["category"]
        if category is not None and not isinstance(category, str):
            return None, "Category must be a string or null."
        values["category"] = category
    elif existing_task is None:
        values["category"] = None

    if "due_date" in data:
        due_date = data["due_date"]
        if due_date is None or due_date == "":
            values["due_date"] = None
        elif not isinstance(due_date, str):
            return None, "Due date must use YYYY-MM-DD format or be null."
        else:
            try:
                values["due_date"] = date.fromisoformat(due_date)
            except ValueError:
                return None, "Due date must use YYYY-MM-DD format."
    elif existing_task is None:
        values["due_date"] = None

    return values, None


@tasks_bp.route("/tasks", methods=["POST"])
def create_task():
    """Create a task and return HTTP 201."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    values, error = read_task_data(data)
    if error:
        return jsonify({"error": error}), 400

    task = Task(**values)
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@tasks_bp.route("/tasks", methods=["GET"])
def get_tasks():
    """Return tasks with optional search, filters, and pagination."""
    query = Task.query

    search = request.args.get("search", "").strip()
    if search:
        query = query.filter(
            db.or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%"))
        )

    status = request.args.get("status")
    if status:
        status = status.lower()
        if status not in {"pending", "completed"}:
            return jsonify({"error": "Status must be pending or completed."}), 400
        query = query.filter(Task.completed.is_(status == "completed"))

    category = request.args.get("category")
    if category:
        query = query.filter(Task.category == category)

    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        return jsonify({"error": "Page and limit must be whole numbers."}), 400
    if page < 1 or limit < 1:
        return jsonify({"error": "Page and limit must be greater than zero."}), 400

    pagination = query.order_by(Task.id).paginate(
        page=page, per_page=limit, error_out=False
    )
    return jsonify({
        "tasks": [task.to_dict() for task in pagination.items],
        "page": page,
        "limit": limit,
        "total": pagination.total,
        "pages": pagination.pages,
    }), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    """Return one task, or a clear 404 error."""
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found."}), 404
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Update the supplied task fields."""
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    values, error = read_task_data(data, existing_task=task)
    if error:
        return jsonify({"error": error}), 400

    for field, value in values.items():
        setattr(task, field, value)
    db.session.commit()
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task and confirm the result."""
    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found."}), 404

    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted successfully."}), 200

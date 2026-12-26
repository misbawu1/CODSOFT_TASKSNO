"""Routes that create, read, update, and delete student records."""

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from models import Student, db


students_bp = Blueprint("students", __name__)
ALLOWED_FIELDS = {"name", "age", "email", "course", "grade"}


def validate_student_data(data, require_name_and_email=False):
    """Check student input and return a cleaned dictionary or an error."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."

    if require_name_and_email:
        for field in ("name", "email"):
            value = data.get(field)
            if not isinstance(value, str) or not value.strip():
                return None, f"{field.capitalize()} is required and cannot be empty."

    unknown_fields = set(data) - ALLOWED_FIELDS
    if unknown_fields:
        return None, f"Unknown field(s): {', '.join(sorted(unknown_fields))}."

    cleaned = {}
    for field, value in data.items():
        if field in {"name", "email", "course", "grade"}:
            if value is not None and not isinstance(value, str):
                return None, f"{field.capitalize()} must be text or null."
            if field in {"name", "email"}:
                if not isinstance(value, str) or not value.strip():
                    return None, f"{field.capitalize()} cannot be empty."
                value = value.strip()
            cleaned[field] = value
        elif field == "age":
            if value is not None and (not isinstance(value, int) or isinstance(value, bool)):
                return None, "Age must be a whole number or null."
            cleaned[field] = value

    return cleaned, None


@students_bp.route("/students", methods=["POST"])
def create_student():
    """Create a student. Name and email must be supplied."""
    data = request.get_json(silent=True)
    student_data, error = validate_student_data(data, require_name_and_email=True)
    if error:
        return jsonify({"error": error}), 400

    student = Student(**student_data)
    db.session.add(student)
    try:
        db.session.commit()
    except IntegrityError:
        # The email column is unique, so a duplicate email cannot be saved.
        db.session.rollback()
        return jsonify({"error": "A student with this email already exists."}), 400

    return jsonify(student.to_dict()), 201


@students_bp.route("/students", methods=["GET"])
def get_students():
    """Return all student records."""
    students = Student.query.order_by(Student.id).all()
    return jsonify([student.to_dict() for student in students]), 200


@students_bp.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    """Return one student, or 404 when that ID does not exist."""
    student = db.session.get(Student, student_id)
    if student is None:
        return jsonify({"error": "Student not found."}), 404
    return jsonify(student.to_dict()), 200


@students_bp.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """Update the student fields included in the JSON request."""
    student = db.session.get(Student, student_id)
    if student is None:
        return jsonify({"error": "Student not found."}), 404

    data = request.get_json(silent=True)
    student_data, error = validate_student_data(data)
    if error:
        return jsonify({"error": error}), 400

    for field, value in student_data.items():
        setattr(student, field, value)

    try:
        db.session.commit()
    except IntegrityError:
        # Roll back if the updated email belongs to a different student.
        db.session.rollback()
        return jsonify({"error": "A student with this email already exists."}), 400

    return jsonify(student.to_dict()), 200


@students_bp.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    """Delete one student record."""
    student = db.session.get(Student, student_id)
    if student is None:
        return jsonify({"error": "Student not found."}), 404

    db.session.delete(student)
    db.session.commit()
    return jsonify({"message": "Student deleted successfully."}), 200

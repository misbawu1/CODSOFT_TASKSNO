"""REST endpoints for creating and managing contacts."""

import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from models import Contact, db


contacts_bp = Blueprint("contacts", __name__)
ALLOWED_FIELDS = {"name", "phone", "email", "address"}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_contact_data(data, require_name_and_phone=False):
    """Check a JSON object and return cleaned fields or an error message."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."

    if require_name_and_phone:
        for field in ("name", "phone"):
            value = data.get(field)
            if not isinstance(value, str) or not value.strip():
                return None, f"{field.capitalize()} is required and cannot be empty."

    unknown_fields = set(data) - ALLOWED_FIELDS
    if unknown_fields:
        return None, f"Unknown field(s): {', '.join(sorted(unknown_fields))}."

    cleaned = {}
    for field, value in data.items():
        if field in {"name", "phone", "email", "address"}:
            if value is not None and not isinstance(value, str):
                return None, f"{field.capitalize()} must be text or null."

            if field in {"name", "phone"}:
                if not isinstance(value, str) or not value.strip():
                    return None, f"{field.capitalize()} cannot be empty."
                value = value.strip()

            if field == "email":
                value = value.strip() if isinstance(value, str) else value
                if value == "":
                    value = None
                if value is not None and not EMAIL_PATTERN.fullmatch(value):
                    return None, "Email must be a valid email address."

            cleaned[field] = value

    return cleaned, None


def find_duplicate_contact(field, value, current_id=None):
    """Return True when another contact already uses this phone or email."""
    if value is None:
        return False

    query = Contact.query.filter(getattr(Contact, field) == value)
    if current_id is not None:
        query = query.filter(Contact.id != current_id)
    return query.first() is not None


@contacts_bp.route("/", methods=["GET"])
def home():
    """Show that the API is running."""
    return jsonify({"message": "Contact Management API is running"}), 200


@contacts_bp.route("/contacts", methods=["POST"])
def create_contact():
    """Validate and create a new contact."""
    data = request.get_json(silent=True)
    contact_data, error = validate_contact_data(data, require_name_and_phone=True)
    if error:
        return jsonify({"error": error}), 400

    for field in ("phone", "email"):
        if find_duplicate_contact(field, contact_data.get(field)):
            return jsonify({"error": f"A contact with this {field} already exists."}), 400

    contact = Contact(**contact_data)
    db.session.add(contact)
    try:
        db.session.commit()
    except IntegrityError:
        # The database constraints also protect against duplicate requests
        # that arrive at nearly the same time.
        db.session.rollback()
        return jsonify({"error": "Phone and email must be unique."}), 400

    return jsonify(contact.to_dict()), 201


@contacts_bp.route("/contacts", methods=["GET"])
def get_contacts():
    """List contacts with optional search and pagination."""
    query = Contact.query

    search = request.args.get("search", "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Contact.name.ilike(pattern),
                Contact.phone.ilike(pattern),
                Contact.email.ilike(pattern),
            )
        )

    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        return jsonify({"error": "Page and limit must be whole numbers."}), 400

    if page < 1 or limit < 1:
        return jsonify({"error": "Page and limit must be greater than zero."}), 400

    pagination = query.order_by(Contact.id).paginate(
        page=page, per_page=limit, error_out=False
    )
    return jsonify({
        "contacts": [contact.to_dict() for contact in pagination.items],
        "page": page,
        "limit": limit,
        "total": pagination.total,
        "pages": pagination.pages,
    }), 200


@contacts_bp.route("/contacts/<int:contact_id>", methods=["GET"])
def get_contact(contact_id):
    """Return one contact or a 404 response."""
    contact = db.session.get(Contact, contact_id)
    if contact is None:
        return jsonify({"error": "Contact not found."}), 404
    return jsonify(contact.to_dict()), 200


@contacts_bp.route("/contacts/<int:contact_id>", methods=["PUT"])
def update_contact(contact_id):
    """Update the supplied fields on an existing contact."""
    contact = db.session.get(Contact, contact_id)
    if contact is None:
        return jsonify({"error": "Contact not found."}), 404

    data = request.get_json(silent=True)
    contact_data, error = validate_contact_data(data)
    if error:
        return jsonify({"error": error}), 400

    for field in ("phone", "email"):
        if field in contact_data and find_duplicate_contact(
            field, contact_data[field], current_id=contact_id
        ):
            return jsonify({"error": f"A contact with this {field} already exists."}), 400

    for field, value in contact_data.items():
        setattr(contact, field, value)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Phone and email must be unique."}), 400

    return jsonify(contact.to_dict()), 200


@contacts_bp.route("/contacts/<int:contact_id>", methods=["DELETE"])
def delete_contact(contact_id):
    """Delete one contact."""
    contact = db.session.get(Contact, contact_id)
    if contact is None:
        return jsonify({"error": "Contact not found."}), 404

    db.session.delete(contact)
    db.session.commit()
    return jsonify({"message": "Contact deleted successfully."}), 200

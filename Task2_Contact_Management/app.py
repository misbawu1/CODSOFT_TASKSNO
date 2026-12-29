"""Application entry point for the Contact Management API."""

from flask import Flask
from models import db
from routes import contacts_bp


def create_app():
    """Create Flask, connect the database, and register the routes."""
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///contacts.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(contacts_bp)

    # Create the contacts table when the app first starts.
    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    # Start the local development server.
    app.run(debug=False)

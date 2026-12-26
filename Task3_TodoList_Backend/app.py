"""Application entry point for the To-Do List API."""

from flask import Flask
from models import db
from routes import tasks_bp


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # SQLite stores the database in this project folder.
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(tasks_bp)

    # Create the database tables the first time the app runs.
    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    # debug=True reloads the server when code changes during development.
    app.run(debug=True)

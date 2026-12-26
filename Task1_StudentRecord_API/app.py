"""Start the Student Records Flask API."""

from flask import Flask
from models import db
from routes import students_bp


def create_app():
    """Create the app and connect it to the SQLite database."""
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(students_bp)

    # Make the students table if it does not exist yet.
    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    # Run the API locally for development and Postman demos.
    app.run(debug=True)

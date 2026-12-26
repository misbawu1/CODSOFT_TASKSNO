"""Database connection and Student model."""

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Student(db.Model):
    """A student record saved in the SQLite database."""

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    course = db.Column(db.String(100), nullable=True)
    grade = db.Column(db.String(20), nullable=True)

    def to_dict(self):
        """Return this student as a dictionary for a JSON response."""
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "email": self.email,
            "course": self.course,
            "grade": self.grade,
        }

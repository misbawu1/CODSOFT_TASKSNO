# Student Records API

A simple Flask REST API for student records. It uses SQLite to store data and Flask-SQLAlchemy to work with the database.

## Project files

- `app.py` creates and starts the Flask application.
- `models.py` defines the database and Student model.
- `routes.py` contains the API endpoints and input checks.
- `requirements.txt` lists the Python packages to install.

## Install

Open PowerShell in this folder and create a virtual environment:

```powershell
py -m venv .venv
```

Activate it and install the packages:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Or install and run without activation using `\.venv\Scripts\python`.

## Run

```powershell
python app.py
```

The API is available at `http://127.0.0.1:5000`. The `students.db` SQLite database and its table are created automatically when the app starts.

For POST and PUT requests in Postman, select **Body → raw → JSON**. All request and response bodies are JSON.

## API endpoints

| Method | Endpoint | What it does | Success status |
| --- | --- | --- | --- |
| POST | `/students` | Create a student. Name and email are required. | 201 Created |
| GET | `/students` | Get all students. | 200 OK |
| GET | `/students/<id>` | Get one student by ID. | 200 OK |
| PUT | `/students/<id>` | Update the fields included in the request. | 200 OK |
| DELETE | `/students/<id>` | Delete one student. | 200 OK |

### Create a student

Request: `POST http://127.0.0.1:5000/students`

```json
{
  "name": "Ava Patel",
  "age": 20,
  "email": "ava@example.com",
  "course": "Computer Science",
  "grade": "A"
}
```

Example response (201):

```json
{
  "id": 1,
  "name": "Ava Patel",
  "age": 20,
  "email": "ava@example.com",
  "course": "Computer Science",
  "grade": "A"
}
```

If name or email is missing or empty, the API returns 400, for example:

```json
{"error": "Name is required and cannot be empty."}
```

Email must be unique; trying to reuse an email returns 400.

### Get all students

Request: `GET http://127.0.0.1:5000/students`

Example response (200):

```json
[
  {
    "id": 1,
    "name": "Ava Patel",
    "age": 20,
    "email": "ava@example.com",
    "course": "Computer Science",
    "grade": "A"
  }
]
```

### Get one student

Request: `GET http://127.0.0.1:5000/students/1`

Example response (200):

```json
{
  "id": 1,
  "name": "Ava Patel",
  "age": 20,
  "email": "ava@example.com",
  "course": "Computer Science",
  "grade": "A"
}
```

If the ID does not exist, the API returns 404:

```json
{"error": "Student not found."}
```

### Update a student

Request: `PUT http://127.0.0.1:5000/students/1`

You can send just the fields to change. Example request:

```json
{
  "course": "Data Science",
  "grade": "A+"
}
```

The response is 200 and contains the updated student object. A missing student returns 404.

### Delete a student

Request: `DELETE http://127.0.0.1:5000/students/1`

Example response (200):

```json
{"message": "Student deleted successfully."}
```

A missing student returns 404.

## CodSoft internship submission note

The internship brief asks students to maintain a separate GitHub repository named `CODSOFT_TASKSNO`, submit its link through the task submission form shared later by email, and post a LinkedIn video explaining the project with the repository link. It also recommends including `#codsoft` in the task video post.

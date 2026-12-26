# To-Do List Backend

A beginner-friendly REST API built with Python, Flask, SQLite, and Flask-SQLAlchemy.
It stores tasks locally in `todo.db`, which is created automatically when the app starts.

## Install

Open a terminal in this project folder. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install the packages:

```powershell
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Alternatively, install with `\.venv\Scripts\python -m pip install -r requirements.txt` and run using `\.venv\Scripts\python app.py` without activating.

## Run

```powershell
python app.py
```

The API runs at `http://127.0.0.1:5000`. Keep this terminal open while sending requests from Postman. JSON request examples below use that base URL.

## API endpoints

All responses are JSON. For POST and PUT, choose **Body → raw → JSON** in Postman and set `Content-Type: application/json`.

| Method | Endpoint | Purpose | Success code |
| --- | --- | --- | --- |
| POST | `/tasks` | Create a task | 201 |
| GET | `/tasks` | List tasks; supports `search`, `status`, `category`, `page`, and `limit` query parameters | 200 |
| GET | `/tasks/<id>` | Get one task | 200 (404 when missing) |
| PUT | `/tasks/<id>` | Update supplied task fields | 200 (404 when missing) |
| DELETE | `/tasks/<id>` | Delete a task | 200 (404 when missing) |

### POST `/tasks`

Request:

```json
{
  "title": "Record demo video",
  "description": "Show the task API in Postman",
  "priority": "high",
  "category": "Internship",
  "due_date": "2026-12-30"
}
```

Response (201; `id` is assigned by the database):

```json
{
  "id": 1,
  "title": "Record demo video",
  "description": "Show the task API in Postman",
  "completed": false,
  "priority": "high",
  "category": "Internship",
  "due_date": "2026-12-30",
  "created_at": "2026-12-26T12:00:00Z"
}
```

`title` is required. `priority` may be `low`, `medium`, or `high`; it defaults to `medium`. Other fields are optional.

### GET `/tasks`

Request examples:

```text
GET http://127.0.0.1:5000/tasks
GET http://127.0.0.1:5000/tasks?search=demo&status=pending&category=Internship&page=1&limit=10
```

`status` accepts `pending` or `completed`. Search checks title and description. Filters can be combined. Page and limit must be positive whole numbers.

Response (200):

```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Record demo video",
      "description": "Show the task API in Postman",
      "completed": false,
      "priority": "high",
      "category": "Internship",
      "due_date": "2026-12-30",
      "created_at": "2026-12-26T12:00:00Z"
    }
  ],
  "page": 1,
  "limit": 10,
  "total": 1,
  "pages": 1
}
```

### GET `/tasks/<id>`

Request: `GET http://127.0.0.1:5000/tasks/1`

Response (200): same task object shown in the POST example. Missing ID response (404):

```json
{"error": "Task not found."}
```

### PUT `/tasks/<id>`

Send only fields you want to change. This example marks the task complete:

```json
{"completed": true}
```

Request: `PUT http://127.0.0.1:5000/tasks/1`

Response (200):

```json
{
  "id": 1,
  "title": "Record demo video",
  "description": "Show the task API in Postman",
  "completed": true,
  "priority": "high",
  "category": "Internship",
  "due_date": "2026-12-30",
  "created_at": "2026-12-26T12:00:00Z"
}
```

To mark it pending again, send `{"completed": false}`. Missing ID response (404): `{"error":"Task not found."}`.

### DELETE `/tasks/<id>`

Request: `DELETE http://127.0.0.1:5000/tasks/1`

Response (200):

```json
{"message": "Task deleted successfully."}
```

Missing ID response (404): `{"error":"Task not found."}`.

## Beginner code map

- `app.py` creates/configures Flask, connects the database, registers routes, and starts the local server.
- `models.py` defines the database connection and the columns each task has. `to_dict()` prepares a task for JSON responses.
- `routes.py` contains the API URLs. Each route reads JSON or query parameters, validates input, uses the model to read or change data, and returns JSON with an HTTP status code.

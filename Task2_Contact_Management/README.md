# Contact Management API

A small REST API for storing and managing contacts. It uses Flask for the web API, Flask-SQLAlchemy to work with data, and SQLite for a local database file.

## Project files

- `app.py` creates the Flask app, connects the database, registers routes, and starts the server.
- `models.py` defines the Contact database table and its JSON conversion method.
- `routes.py` contains validation and all API endpoints.
- `requirements.txt` lists Flask and Flask-SQLAlchemy.

## Install

Open PowerShell in this folder and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the same terminal and activate again. Or use `\.venv\Scripts\python -m pip install -r requirements.txt` without activating.

## Run

```powershell
python app.py
```

The server runs at `http://127.0.0.1:5000`. The SQLite file is created automatically in Flask-SQLAlchemy's instance folder.

In Postman, use the base URL above. For POST and PUT requests select **Body → raw → JSON**. Set `Content-Type: application/json`.

## Endpoints

| Method | Endpoint | Purpose | Success status |
| --- | --- | --- | --- |
| GET | `/` | Check that the API is running | 200 |
| POST | `/contacts` | Create a contact | 201 |
| GET | `/contacts` | List and search contacts with pagination | 200 |
| GET | `/contacts/<id>` | Get one contact | 200 (404 if missing) |
| PUT | `/contacts/<id>` | Update supplied contact fields | 200 (404 if missing) |
| DELETE | `/contacts/<id>` | Delete a contact | 200 (404 if missing) |

### GET `/`

Request: `GET http://127.0.0.1:5000/`

Response (200):

```json
{"message": "Contact Management API is running"}
```

### POST `/contacts`

Name and phone are required. Phone must be unique. Email is optional, but if supplied it must be a valid email address and unique.

Request: `POST http://127.0.0.1:5000/contacts`

```json
{
  "name": "Jordan Lee",
  "phone": "+1-555-0102",
  "email": "jordan@example.com",
  "address": "42 Cedar Street"
}
```

Response (201; the database assigns `id` and `created_at`):

```json
{
  "id": 1,
  "name": "Jordan Lee",
  "phone": "+1-555-0102",
  "email": "jordan@example.com",
  "address": "42 Cedar Street",
  "created_at": "2026-12-26T12:00:00Z"
}
```

### GET `/contacts`

Search checks name, phone, and email. Pagination values must be positive whole numbers.

Request: `GET http://127.0.0.1:5000/contacts?search=jordan&page=1&limit=10`

Response (200):

```json
{
  "contacts": [
    {
      "id": 1,
      "name": "Jordan Lee",
      "phone": "+1-555-0102",
      "email": "jordan@example.com",
      "address": "42 Cedar Street",
      "created_at": "2026-12-26T12:00:00Z"
    }
  ],
  "page": 1,
  "limit": 10,
  "total": 1,
  "pages": 1
}
```

### GET `/contacts/<id>`

Request: `GET http://127.0.0.1:5000/contacts/1`

Response (200): the contact object shown in the POST example. A missing ID returns 404:

```json
{"error": "Contact not found."}
```

### PUT `/contacts/<id>`

Send only the fields you want to change. This example changes the address:

Request: `PUT http://127.0.0.1:5000/contacts/1`

```json
{"address": "7 Oak Avenue"}
```

Response (200): the updated contact object with the new address. A missing ID returns 404.

### DELETE `/contacts/<id>`

Request: `DELETE http://127.0.0.1:5000/contacts/1`

Response (200):

```json
{"message": "Contact deleted successfully."}
```

A missing ID returns 404 with `{"error":"Contact not found."}`.

## Validation examples

- Missing or blank name/phone returns 400 with a clear error.
- Invalid email such as `not-an-email` returns 400.
- Reusing a phone or email returns 400.
- Invalid `page` or `limit` values return 400.

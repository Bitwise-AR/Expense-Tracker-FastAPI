# Smart Expense Tracker API

A production-quality FastAPI REST API for tracking expenses with local JSON-file persistence. It supports creating, listing, filtering, totaling, and deleting expenses without requiring a database.

## Features

- Add expenses with automatically generated UUIDs
- List all expenses
- Filter expenses by category, case-insensitively
- Calculate overall totals
- Calculate category totals
- Delete expenses by UUID
- Centralized error responses
- Atomic, pretty-formatted JSON storage
- Swagger UI at `/docs` and Redoc at `/redoc`

## Folder Structure

```text
expense-tracker/
README.md
AI_NOTES.md
requirements.txt
pyproject.toml
.gitignore

src/
    main.py
    routes.py
    schemas.py
    models.py
    services.py
    storage.py
    exceptions.py
    utils.py
    config.py

    data/
        expenses.json

tests/
    test_expenses.py
```

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run Server

```bash
uvicorn src.main:app --reload
```

Open:

- Swagger UI: http://127.0.0.1:8000/docs
- Redoc: http://127.0.0.1:8000/redoc

## Run Tests

```bash
pytest
```

Tests use temporary JSON files, so `src/data/expenses.json` is not modified.

## API Examples

### Create an expense

```bash
curl -X POST http://127.0.0.1:8000/expenses ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Lunch\",\"amount\":250.50,\"category\":\"Food\",\"date\":\"2026-07-29\"}"
```

Response:

```json
{
  "success": true,
  "data": {
    "id": "22bd6e30-23fc-45e4-b2bf-b935d18fa2f1",
    "title": "Lunch",
    "amount": 250.5,
    "category": "Food",
    "date": "2026-07-29"
  }
}
```

### List all expenses

```bash
curl http://127.0.0.1:8000/expenses
```

### Filter by category

```bash
curl "http://127.0.0.1:8000/expenses?category=Food"
```

### Get total

```bash
curl http://127.0.0.1:8000/expenses/total
```

Response:

```json
{
  "success": true,
  "data": {
    "total": 4500
  }
}
```

### Get category total

```bash
curl "http://127.0.0.1:8000/expenses/total?category=Food"
```

Response:

```json
{
  "success": true,
  "data": {
    "category": "Food",
    "total": 1700
  }
}
```

### Delete an expense

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/22bd6e30-23fc-45e4-b2bf-b935d18fa2f1
```

Successful deletes return `204 No Content`.

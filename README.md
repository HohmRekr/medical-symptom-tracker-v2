# Medical Symptom Tracker V2

A FastAPI backend rebuild of an earlier Tkinter symptom tracker prototype, developed as a focused backend and API portfolio project.

---

## Overview

Medical Symptom Tracker V2 is a REST API that allows users to log personal symptoms and severity scores, retrieve stored entries, and view derived summaries, trend analysis, and structured reports.

The original version was a desktop application built with Tkinter and CSV-based storage. This rebuild replaces that foundation with a modern backend stack: FastAPI for routing, Pydantic for validation, SQLAlchemy for database access, and SQLite for persistence.

The goal of this project is to demonstrate backend API development skills, controlled MVP scope, validation, persistence, testing, and documentation. This project is not intended to function as production clinical software.

---

## Current Features

- Root and health check endpoints
- Symptom logging via `POST /symptoms`
- Symptom validation against a fixed list of accepted symptoms
- Severity validation from 1 to 10
- Case-insensitive and whitespace-tolerant symptom input
- SQLite persistence so data survives server restarts
- Retrieve all logged symptom entries
- Retrieve one symptom entry by ID
- Delete one symptom entry by ID
- Summary endpoint with total entries, average severity, highest severity, most common symptom, and latest entry
- Trends endpoint showing the dominant symptom over the last 5 days with a basic non-diagnostic recommendation
- Report endpoint combining entries, summary, trend analysis, and disclaimer
- Swagger UI available at `/docs`
- Automated test suite covering route, schema, CRUD, summary, trend, and report behavior

---

## Tech Stack

|    Tool    |                  Purpose                  |
|------------|-------------------------------------------|
| Python     | Core language                             |
| FastAPI    | Web framework and API routing             |
| Pydantic   | Request and response validation           |
| SQLAlchemy | ORM and database session management       |
| SQLite     | Lightweight file-based database           |
| Uvicorn    | ASGI development server                   |
| Pytest     | Automated testing                         |
| HTTPX      | Required internally by FastAPI TestClient |

---

## API Routes

| Method |           Path           |                                   Purpose                                    |
|--------|--------------------------|------------------------------------------------------------------------------|
| GET    | `/`                      | API landing guide with routes, valid symptoms, severity scale, and docs link |
| GET    | `/health`                | Health check endpoint                                                        |
| POST   | `/symptoms`              | Log a new symptom entry                                                      |
| GET    | `/symptoms`              | Retrieve all symptom entries                                                 |
| GET    | `/symptoms/{symptom_id}` | Retrieve one symptom entry by ID                                             |
| DELETE | `/symptoms/{symptom_id}` | Delete one symptom entry by ID                                               |
| GET    | `/summary`               | Return summary statistics across all entries                                 |
| GET    | `/trends`                | Return dominant symptom trend over the last 5 days                           |
| GET    | `/report`                | Return a structured report with entries, summary, trend, and disclaimer      |

---

## Valid Symptoms

Symptom input is validated against this fixed list:

- Pain
- Swelling
- Fatigue
- Nausea
- Appetite
- Sleep

Input is case-insensitive and leading/trailing spaces are stripped automatically.

Examples that normalize correctly:

- `pain`
- `Pain`
- `PAIN`
- ` pain `

All normalize to:

```text
Pain
```

---

## Setup Instructions

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment

On macOS / Linux:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the development server

```bash
python -m uvicorn app.main:app --reload
```

### 5. Open Swagger UI

Open this URL in your browser:

```text
http://127.0.0.1:8000/docs
```

All routes can be tested interactively through Swagger without a frontend or external REST client.

---

## Running Tests

Run the full test suite from the project root:

```bash
python -m pytest
```

Current test count:

```text
21 tests
```

Test coverage includes:

|               Test File               |                            Coverage                            |
|---------------------------------------|----------------------------------------------------------------|
| `tests/test_home.py`                  | Root and health check routes                                   |
| `tests/test_schemas.py`               | Pydantic validation, normalization, and rejection cases        |
| `tests/test_symptoms.py`              | Symptom CRUD routes with isolated test database                |
| `tests/test_summary_trends_report.py` | Summary, trends, and report routes with isolated test database |

The database-backed tests use separate SQLite test databases and FastAPI dependency overrides so the real development database is not touched during tests.

---

## Example API Request

### POST `/symptoms`

```json
{
  "symptom": "pain",
  "severity": 7
}
```

The symptom input is case-insensitive. For example, `pain`, `Pain`, and `PAIN` are all accepted and normalized to `Pain`.

---

## Example Successful Response

```json
{
  "message": "Symptom logged successfully.",
  "entry": {
    "id": 1,
    "symptom": "Pain",
    "severity": 7,
    "logged_at": "2026-05-22T10:30:00.123456"
  }
}
```

---

## Example Summary Response

### GET `/summary`

```json
{
  "total_entries": 3,
  "average_severity": 6.7,
  "highest_severity": 9,
  "most_common_symptom": "Pain",
  "latest_entry": {
    "id": 3,
    "symptom": "Fatigue",
    "severity": 4,
    "logged_at": "2026-05-22T10:30:00.123456"
  }
}
```

---

## Example Trend Response

### GET `/trends`

```json
{
  "period_days": 5,
  "dominant_symptom": "Pain",
  "occurrence_count": 2,
  "average_severity": 8.0,
  "recommendation": "Monitor pain severity and consider contacting a healthcare professional if it persists, worsens, or becomes severe."
}
```

---

## Example Report Response

### GET `/report`

```json
{
  "generated_at": "2026-05-22T10:30:00.123456",
  "entries": [
    {
      "id": 1,
      "symptom": "Pain",
      "severity": 7,
      "logged_at": "2026-05-22T10:00:00.123456"
    }
  ],
  "summary": {
    "total_entries": 1,
    "average_severity": 7.0,
    "highest_severity": 7,
    "most_common_symptom": "Pain",
    "latest_entry": {
      "id": 1,
      "symptom": "Pain",
      "severity": 7,
      "logged_at": "2026-05-22T10:00:00.123456"
    }
  },
  "trend": {
    "period_days": 5,
    "dominant_symptom": "Pain",
    "occurrence_count": 1,
    "average_severity": 7.0,
    "recommendation": "Monitor pain severity and consider contacting a healthcare professional if it persists, worsens, or becomes severe."
  },
  "disclaimer": "This report is for personal symptom tracking only and is not a medical diagnosis."
}
```

---

## Current Limitations

- No frontend yet; API only
- No authentication or user accounts
- No patient profiles or multi-user support
- SQLite only; not intended for concurrent multi-user production workloads
- No PDF or CSV export yet
- Trend analysis uses a fixed 5-day window
- Summary and trend logic currently include some duplicated calculations across routes
- Not production medical software
- Not medical diagnostic software
- Recommendations are non-diagnostic and intended for personal tracking support only

---

## Planned Improvements

- Simple frontend interface
- Patient/profile intake fields
- PostgreSQL support for a more production-like database setup
- PDF and CSV report export
- Improved report formatting
- Service layer refactor to reduce duplicated summary/trend/report logic
- Deployment configuration
- More robust date/time handling
- Expanded test coverage as features grow
- AI-assisted summary suggestions as a post-MVP enhancement

---

## Portfolio Notes

This project demonstrates:

- Rebuilding an older desktop prototype into a backend API
- FastAPI route design
- Pydantic request and response validation
- Custom validation for business rules
- SQLAlchemy ORM usage
- SQLite persistence
- Database session dependency management
- REST-style route design
- Error handling with validation responses and 404 responses
- Derived data endpoints for summary and trend analysis
- Composite report endpoint
- Layered automated testing
- Test database isolation with FastAPI dependency overrides
- Clear project documentation
- Controlled MVP scope without overbuilding

---

## Disclaimer

This application is for personal symptom logging and portfolio demonstration only.

It is not a medical device, does not provide medical advice, does not diagnose conditions, and is not a substitute for professional healthcare guidance.
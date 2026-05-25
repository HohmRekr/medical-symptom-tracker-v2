# Architecture Notes — Medical Symptom Tracker V2

This file documents the internal backend architecture of Medical Symptom Tracker V2 and explains how the main components connect: routing, validation, database access, response shaping, and testing.

---

## High-Level Summary

|         Layer         |    Tool    |                           Responsibility                            |
|-----------------------|------------|---------------------------------------------------------------------|
| HTTP routing          | FastAPI    | Receives requests and dispatches them to route functions            |
| Validation            | Pydantic   | Validates and normalizes request and response data                  |
| ORM / database access | SQLAlchemy | Defines models, manages sessions, and executes database operations  |
| Database              | SQLite     | Persists symptom entries to disk                                    |
| Testing               | Pytest     | Verifies behavior across routes, schemas, and database-backed flows |

---

## Folder Structure

```text
medical-symptom-tracker-v2/
│
├── app/
│   ├── __init__.py
│   ├── main.py              Entry point: app creation, router registration, table creation
│   ├── database.py          Engine, SessionLocal, Base, get_db dependency
│   ├── models.py            SymptomEntry SQLAlchemy model
│   ├── schemas.py           Pydantic request and response schemas
│   └── routes/
│       ├── __init__.py
│       ├── home.py          GET /, GET /health
│       ├── symptoms.py      POST /symptoms, GET /symptoms, GET /symptoms/{symptom_id}, DELETE /symptoms/{symptom_id}
│       ├── summary.py       GET /summary
│       ├── trends.py        GET /trends
│       └── reports.py       GET /report
│
├── tests/
│   ├── __init__.py
│   ├── test_home.py                    Root and health route tests
│   ├── test_schemas.py                 Pydantic validation unit tests
│   ├── test_symptoms.py                Symptom CRUD route tests with isolated test database
│   └── test_summary_trends_report.py   Summary, trends, and report route tests with isolated test database
│
├── docs/
│   ├── ARCHITECTURE_NOTES.md    This file
│   ├── API_PLAN.md              Route specifications and future API improvements
│   └── PROJECT_BRIEF.md         Project purpose, MVP scope, and portfolio context
│
├── README.md
├── requirements.txt
└── .gitignore
```

Note: `symptom_tracker.db` is created locally when the app runs, but it is intentionally excluded from version control through `.gitignore`.

---

## Application Startup Flow

When the server starts with:

```bash
python -m uvicorn app.main:app --reload
```

the startup flow is:

1. Uvicorn loads `app.main`.
2. Uvicorn looks for the FastAPI object named `app`.
3. `main.py` imports `Base` and `engine` from `app.database`.
4. `main.py` imports `app.models`.
5. Importing `app.models` registers `SymptomEntry` with `Base.metadata`.
6. `Base.metadata.create_all(bind=engine)` creates the `symptom_entries` table if it does not already exist.
7. The FastAPI app instance is created.
8. Routers are registered with `app.include_router(...)`.
9. The server begins accepting requests.

Importing `app.models` before calling `create_all` is required. `create_all` can only create tables that have already been registered with `Base.metadata`.

---

## Request Flow

General request flow:

```text
HTTP request
→ FastAPI app
→ Route file
→ Pydantic validation, if applicable
→ Route function
→ Database session through Depends(get_db)
→ SQLAlchemy model or query
→ SQLite database
→ Response model
→ JSON response
```

For example, `POST /symptoms` follows this path:

```text
Client sends JSON
→ FastAPI receives POST /symptoms
→ SymptomLogRequest validates symptom and severity
→ log_symptom route creates a SymptomEntry object
→ SQLAlchemy session adds and commits the entry
→ SQLite stores the row
→ db.refresh(entry) loads generated fields such as id
→ SymptomLogResponse shapes the output
→ JSON response returns to the client
```

For read-only routes such as `GET /summary`, `GET /trends`, and `GET /report`, no request body validation occurs. They still use a database session and response schemas.

---

## Route Organization

Each route file owns one domain of behavior. Routes are registered in `main.py`, but the route logic lives in feature-specific files.

|      File     |           Responsibility           |                                              Routes                                              |
|---------------|------------------------------------|--------------------------------------------------------------------------------------------------|
| `home.py`     | API landing guide and health check | `GET /`, `GET /health`                                                                           |
| `symptoms.py` | Symptom CRUD operations            | `POST /symptoms`, `GET /symptoms`, `GET /symptoms/{symptom_id}`, `DELETE /symptoms/{symptom_id}` |
| `summary.py`  | Summary statistics                 | `GET /summary`                                                                                   |
| `trends.py`   | Five-day trend analysis            | `GET /trends`                                                                                    |
| `reports.py`  | Composite report output            | `GET /report`                                                                                    |

`main.py` does not contain feature logic. Its job is to assemble the application.

---

## Schema Layer

All Pydantic schemas live in `app/schemas.py`.

|         Schema         | Direction |                        Purpose                              |
|------------------------|-----------|-------------------------------------------------------------|
| `SymptomLogRequest`    | Inbound   | Validates symptom name and severity for `POST /symptoms`    |
| `SymptomEntryResponse` | Outbound  | Defines the shape of a single returned symptom entry        |
| `SymptomLogResponse`   | Outbound  | Defines the `POST /symptoms` response: message plus entry   |
| `SymptomListResponse`  | Outbound  | Defines the `GET /symptoms` response: entries array         |
| `LatestEntryResponse`  | Outbound  | Defines the nested latest-entry object in summary responses |
| `SummaryResponse`      | Outbound  | Defines the `GET /summary` response                         |
| `TrendResponse`        | Outbound  | Defines the `GET /trends` response                          |
| `ReportSummaryBlock`   | Outbound  | Defines the summary block nested inside `GET /report`       |
| `ReportTrendBlock`     | Outbound  | Defines the trend block nested inside `GET /report`         |
| `ReportResponse`       | Outbound  | Defines the full `GET /report` response                     |

Request schemas, response schemas, and database models are intentionally separate.

- Request schemas define what the client may send.
- Response schemas define what the API returns.
- Database models define how data is stored.

Adding `response_model` to a route decorator applies the response schema to the route return value, improves Swagger documentation, and helps keep API output consistent.

---

## Database Layer

`app/database.py` defines:

- `DATABASE_URL` — SQLite connection string pointing to `symptom_tracker.db`
- `engine` — SQLAlchemy engine managing the database connection
- `SessionLocal` — session factory for creating database sessions
- `Base` — declarative base class that SQLAlchemy models inherit from
- `get_db()` — dependency function that creates a session, yields it to the route, and closes it afterward

`app/models.py` defines:

- `SymptomEntry` — SQLAlchemy model mapped to the `symptom_entries` table

The `SymptomEntry` table includes:

- `id`
- `symptom`
- `severity`
- `logged_at`
- `created_at`

Session lifecycle per request:

```text
Depends(get_db)
→ get_db() creates SessionLocal()
→ session is yielded to the route
→ route performs add, commit, refresh, query, or delete
→ finally block closes the session
```

SQLite stores data in `symptom_tracker.db` at the project root. This file is ignored by Git.

---

## Testing Architecture

The test suite currently contains 21 tests across four test files.

```text
tests/
├── test_home.py                    Stateless route tests
├── test_schemas.py                 Pydantic validation tests
├── test_symptoms.py                Database-backed symptom CRUD route tests
└── test_summary_trends_report.py   Database-backed summary, trend, and report tests
```

### Stateless Tests

`test_home.py` tests:

- `GET /`
- `GET /health`

`test_schemas.py` tests:

- valid symptom and severity input
- lowercase symptom normalization
- whitespace trimming
- invalid symptom rejection
- severity below 1 rejection
- severity above 10 rejection

These tests do not touch the database.

### Database-Backed Tests

`test_symptoms.py` tests:

- `POST /symptoms`
- `GET /symptoms`
- `GET /symptoms/{symptom_id}`
- `DELETE /symptoms/{symptom_id}`
- validation failure responses

`test_summary_trends_report.py` tests:

- `GET /summary`
- `GET /trends`
- `GET /report`
- empty-state behavior
- populated-state behavior

Database-backed tests use isolated SQLite test databases and FastAPI dependency overrides.

The key pattern is:

```text
Set app.dependency_overrides[get_db]
→ Create tables in the test database
→ Run the test
→ Clear dependency overrides
→ Drop tables
```

This prevents tests from touching `symptom_tracker.db` and prevents dependency override leakage between test files.

---

## Accepted MVP Tradeoffs / Technical Debt

|              Area               |                         Current State                        |                     Future Direction                     |
|---------------------------------|--------------------------------------------------------------|----------------------------------------------------------|
| Database                        | SQLite                                                       | PostgreSQL for production-like deployments               |
| Service layer                   | No service layer yet; some summary/trend logic is duplicated | Extract shared logic into `app/services/`                |
| Migrations                      | `create_all` only                                            | Use Alembic for schema migrations                        |
| Pagination                      | No pagination                                                | Add limit/offset or cursor pagination to `GET /symptoms` |
| Filtering                       | No filtering                                                 | Add filters for symptom, date range, and severity        |
| Authentication                  | None                                                         | Add authentication before multi-user deployment          |
| Patient profiles                | None                                                         | Add patient/profile model and relationships              |
| Valid symptoms in root response | Hardcoded in `home.py`                                       | Import from one shared source of truth                   |
| Trend window                    | Fixed at 5 days                                              | Make configurable through query parameters               |
| Timezone handling               | Uses `datetime.now()`                                        | Use timezone-aware UTC datetimes                         |
| Exports                         | JSON report only                                             | Add PDF and CSV export routes                            |

These are intentional MVP tradeoffs, not accidental omissions.

---

## Future Architecture Improvements

Potential future improvements include:

- Add a service layer under `app/services/`
- Move summary and trend calculation into reusable service functions
- Replace SQLite with PostgreSQL for production-like usage
- Add Alembic migrations for schema changes
- Add an API version prefix such as `/api/v1`
- Add pagination and filtering to `GET /symptoms`
- Add patient/profile data models
- Add frontend UI
- Add deployment configuration
- Use timezone-aware datetime handling
- Add PDF and CSV export routes
- Add AI-assisted summaries after the core backend is stable

---

## Architecture Summary

The application follows a simple layered backend structure:

```text
FastAPI routes
→ Pydantic schemas
→ SQLAlchemy sessions and models
→ SQLite persistence
→ Pydantic response models
→ JSON API responses
```

The current architecture is intentionally simple, testable, and portfolio-ready. It supports the MVP while leaving clear paths for future production-oriented improvements.
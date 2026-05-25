# Project Brief — Medical Symptom Tracker V2

A FastAPI backend rebuild of an earlier Tkinter symptom tracker prototype, developed as a focused backend and API portfolio project.

---

## Project Background

The original application was a local Tkinter desktop prototype with CSV-based storage. It supported four core actions:

- **Log Symptom** — record a symptom and severity score
- **View Summary** — display aggregate statistics
- **Trend Analysis** — identify the most frequent symptom over a recent period
- **Export Summary** — write a summary report to a file

Version 2 rebuilds those ideas as a structured backend API project using FastAPI, Pydantic, SQLAlchemy, SQLite, and Pytest.

The goal is to replace a fragile local prototype with a maintainable, testable, documented backend foundation.

---

## Problem Statement

Users tracking ongoing symptoms often rely on memory, which can be unreliable for identifying patterns over time.

A backend system can support symptom tracking by:

- Validating symptom input against a controlled list
- Enforcing structured severity scoring
- Persisting entries across sessions
- Summarizing historical data
- Identifying simple recent trends
- Generating structured reports

This application is for personal symptom logging and portfolio demonstration only. It is not clinical software and does not diagnose, treat, or interpret medical conditions.

---

## Target Users

|            User             |                       Context                       |
|-----------------------------|-----------------------------------------------------|
| Individual user             | Tracking personal symptoms and severity over time   |
| Caregiver or support person | Reviewing symptom history for someone in their care |
| Developer / reviewer        | Evaluating the backend project as a portfolio piece |
| Future frontend user        | Consuming the API through a UI not yet built        |

---

## MVP Scope — Completed

|                                  Feature                                   |  Status  |
|----------------------------------------------------------------------------|----------|
| API landing guide at `GET /`                                               | Complete |
| Health check endpoint at `GET /health`                                     | Complete |
| Symptom logging via `POST /symptoms`                                       | Complete |
| Valid symptom validation: Pain, Swelling, Fatigue, Nausea, Appetite, Sleep | Complete |
| Severity validation from 1 to 10                                           | Complete |
| Case-insensitive and whitespace-tolerant symptom input                     | Complete |
| SQLite persistence                                                         | Complete |
| Retrieve all symptoms with `GET /symptoms`                                 | Complete |
| Retrieve one symptom by ID with `GET /symptoms/{symptom_id}`               | Complete |
| Delete symptom by ID with `DELETE /symptoms/{symptom_id}`                  | Complete |
| Summary endpoint with `GET /summary`                                       | Complete |
| Trends endpoint with `GET /trends`                                         | Complete |
| Report endpoint with `GET /report`                                         | Complete |
| Swagger UI at `/docs`                                                      | Complete |
| Automated test suite with 21 tests across 4 test files                     | Complete |

---

## Non-MVP — Intentionally Postponed

The following features are out of scope for the current MVP. They are acknowledged but intentionally postponed.

- Frontend UI
- Patient profiles and multi-user support
- Authentication and authorization
- User accounts
- PDF and CSV export
- PostgreSQL or production database setup
- Deployment and hosting
- AI-assisted summaries
- Full medical compliance or clinical validation
- Voice-to-text or text-to-speech input
- Complex dashboards or data visualizations

---

## High-Level Architecture

```text
medical-symptom-tracker-v2/
│
├── app/
│   ├── main.py              FastAPI app setup, router registration, table creation
│   ├── database.py          SQLAlchemy engine, session factory, get_db dependency
│   ├── models.py            SymptomEntry database model
│   ├── schemas.py           Pydantic request and response schemas
│   └── routes/
│       ├── home.py          GET /, GET /health
│       ├── symptoms.py      POST /symptoms, GET /symptoms, GET /symptoms/{symptom_id}, DELETE /symptoms/{symptom_id}
│       ├── summary.py       GET /summary
│       ├── trends.py        GET /trends
│       └── reports.py       GET /report
│
├── tests/
│   ├── test_home.py                    Root and health route tests
│   ├── test_schemas.py                 Pydantic validation unit tests
│   ├── test_symptoms.py                Symptom CRUD route tests with isolated test database
│   └── test_summary_trends_report.py   Summary, trends, and report route tests with isolated test database
│
├── docs/
│   ├── PROJECT_BRIEF.md     Project purpose, scope, users, architecture, and roadmap
│   └── API_PLAN.md          Route specifications, validation rules, error behavior, and future API improvements
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Request Flow

```text
HTTP request
→ FastAPI app
→ Route file
→ Pydantic validation, if applicable
→ Route function
→ SQLAlchemy session through get_db
→ SQLite database
→ Response schema
→ JSON response
```

This flow is the core architecture pattern used throughout the project.

---

## Route Groups

|     File      |        Responsibility        |                                              Routes                                              |
|---------------|------------------------------|--------------------------------------------------------------------------------------------------|
| `home.py`     | API landing and health check | `GET /`, `GET /health`                                                                           |
| `symptoms.py` | Symptom CRUD operations      | `POST /symptoms`, `GET /symptoms`, `GET /symptoms/{symptom_id}`, `DELETE /symptoms/{symptom_id}` |
| `summary.py`  | Summary statistics           | `GET /summary`                                                                                   |
| `trends.py`   | Five-day trend analysis      | `GET /trends`                                                                                    |
| `reports.py`  | Composite report output      | `GET /report`                                                                                    |

---

## Portfolio Value

This project demonstrates:

- **Prototype rebuild** — migrating an older Tkinter/CSV app concept into a modern backend API
- **REST API design** — route design with appropriate HTTP methods and status behavior
- **Input validation** — Pydantic schemas with custom validators enforcing business rules
- **Persistence** — SQLAlchemy ORM with SQLite and dependency-injected session management
- **Testing** — layered test suite covering schema validation, stateless routes, and database-backed routes with isolated test databases
- **Documentation** — Swagger UI, README, API plan, and project brief
- **Scope control** — deliberate MVP boundaries, documented limitations, and a future roadmap
- **Technical communication** — clear documentation that explains what was built, why it was built, and what should come next

This project is relevant to Forward Deployed Engineer, Solutions Engineer, Technical Solutions Engineer, Implementation Engineer, and Solutions Architect-track roles because those roles require a mix of technical implementation, customer-aware thinking, documentation, and practical system design.

---

## Current Limitations

- SQLite only; not suitable for concurrent multi-user production workloads
- No frontend; API only
- No authentication or authorization
- No patient profiles or multi-user support
- No pagination or filtering on `GET /symptoms`
- No update route for existing symptom entries
- Not deployed; local development only
- No PDF or CSV export yet
- Summary and trend logic currently include some duplicated calculations across routes
- Trend analysis uses a fixed 5-day window
- `datetime.now()` is currently used; timezone handling can be improved later
- Recommendations are non-diagnostic and for personal tracking support only

---

## Future Roadmap

| Priority  |                           Improvement                            |
|-----------|------------------------------------------------------------------|
| Near-term | Simple frontend interface                                        |
| Near-term | Patient and profile intake fields                                |
| Near-term | Service layer refactor to extract shared summary and trend logic |
| Near-term | Pagination and filtering for `GET /symptoms`                     |
| Mid-term  | PostgreSQL support                                               |
| Mid-term  | PDF and CSV export routes                                        |
| Mid-term  | API versioning with an `/api/v1` prefix                          |
| Mid-term  | Deployment and hosting configuration                             |
| Mid-term  | Stronger timezone handling                                       |
| Later     | AI-assisted symptom summaries as a post-MVP enhancement          |

---

## Disclaimer

This application is for personal symptom logging and portfolio demonstration only.

It is not medical diagnostic software, does not provide medical advice, does not diagnose conditions, and is not a substitute for professional healthcare guidance.

All recommendations generated by the application are non-diagnostic and intended for personal tracking support only.
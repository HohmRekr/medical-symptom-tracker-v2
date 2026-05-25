# API Plan — Medical Symptom Tracker V2

This file documents the current API routes, request and response expectations, validation rules, error behavior, current limitations, and planned future improvements.

---

## Purpose

The purpose of this API plan is to keep the implemented backend routes documented and aligned with the working FastAPI application.

This document serves as a technical reference for:

- Current API routes
- Request body expectations
- Validation behavior
- Response behavior
- Error behavior
- Known limitations
- Future API improvements

---

## Current Routes

| Method |           Path           |                                   Purpose                                    |   Status    |
|--------|--------------------------|------------------------------------------------------------------------------|-------------|
| GET    | `/`                      | API landing guide with routes, valid symptoms, severity scale, and docs link | Implemented |
| GET    | `/health`                | Health check endpoint                                                        | Implemented |
| POST   | `/symptoms`              | Log a new symptom entry                                                      | Implemented |
| GET    | `/symptoms`              | Retrieve all symptom entries                                                 | Implemented |
| GET    | `/symptoms/{symptom_id}` | Retrieve one symptom entry by ID                                             | Implemented |
| DELETE | `/symptoms/{symptom_id}` | Delete one symptom entry by ID                                               | Implemented |
| GET    | `/summary`               | Return summary statistics across all entries                                 | Implemented |
| GET    | `/trends`                | Return dominant symptom trend over the last 5 days                           | Implemented |
| GET    | `/report`                | Return a structured report with entries, summary, trend, and disclaimer      | Implemented |

---

## Request Body — POST `/symptoms`

Example request:

```json
{
  "symptom": "pain",
  "severity": 7
}
```

---

## Validation Rules

|   Field    |                          Rule                          |
|------------|--------------------------------------------------------|
| `symptom`  | Must match one of the six valid symptom names          |
| `symptom`  | Input is case-insensitive                              |
| `symptom`  | Leading and trailing spaces are stripped automatically |
| `severity` | Must be an integer between 1 and 10 inclusive          |

Valid symptoms:

- Pain
- Swelling
- Fatigue
- Nausea
- Appetite
- Sleep

Examples of accepted symptom input:

```text
pain
Pain
PAIN
 pain 
```

All normalized symptom values are stored and returned in canonical display form.

Example:

```text
Pain
```

---

## Response Summaries

### Symptom Entry Response

Used by:

- `POST /symptoms`
- `GET /symptoms/{symptom_id}`

Returns a single symptom entry with:

- `id`
- `symptom`
- `severity`
- `logged_at`

`POST /symptoms` also includes a confirmation message.

---

### Symptom List Response

Used by:

- `GET /symptoms`

Returns:

- `entries`

The `entries` field contains an array of stored symptom entry objects.

---

### Summary Response

Used by:

- `GET /summary`

Returns:

- `total_entries`
- `average_severity`
- `highest_severity`
- `most_common_symptom`
- `latest_entry`

When no entries exist, nullable fields return `null`.

---

### Trend Response

Used by:

- `GET /trends`

Returns:

- `period_days`
- `dominant_symptom`
- `occurrence_count`
- `average_severity`
- `recommendation`

The current trend window is fixed at 5 days.

When no entries exist in the current trend period:

- `dominant_symptom` is `null`
- `occurrence_count` is `0`
- `average_severity` is `null`
- `recommendation` explains that no trend is available

---

### Report Response

Used by:

- `GET /report`

Returns:

- `generated_at`
- `entries`
- `summary`
- `trend`
- `disclaimer`

The report combines raw symptom entries, summary statistics, trend analysis, and a non-diagnostic disclaimer into one structured response.

---

## Error Behavior

|         Status Code          |                              Condition                               |
|------------------------------|----------------------------------------------------------------------|
| `200 OK`                     | Request succeeded                                                    |
| `422 Unprocessable Entity`   | Invalid request body, invalid symptom name, or severity outside 1–10 |
| `404 Not Found`              | No symptom entry exists with the requested ID                        |

Example 404 response:

```json
{
  "detail": "Symptom entry not found."
}
```

Invalid symptom or severity inputs are rejected by Pydantic before the route writes anything to the database.

---

## Current Limitations

- No authentication or authorization
- No patient profiles or multi-user support
- No pagination or filtering on `GET /symptoms`
- No update route using `PUT` or `PATCH`
- No PDF or CSV export yet
- SQLite only; not intended for concurrent multi-user production workloads
- Trend analysis uses a fixed 5-day window
- Summary and trend logic include some duplicated calculations across routes
- Recommendations are non-diagnostic and intended for personal tracking support only
- This is not production medical software

---

## Future API Improvements

Potential future improvements include:

- Add `PUT /symptoms/{symptom_id}` or `PATCH /symptoms/{symptom_id}` for updating entries
- Add pagination and filtering for `GET /symptoms`
- Add filtering by symptom name, date range, and severity
- Add patient/profile endpoints
- Add PostgreSQL support for a more production-like database setup
- Add `GET /report/pdf` and `GET /report/csv` export routes
- Add a versioned API prefix such as `/api/v1`
- Refactor shared summary and trend logic into service functions
- Add a simple frontend interface
- Add deployment configuration
- Add AI-assisted summary suggestions as a post-MVP enhancement

---

## Notes

This API is designed as a portfolio-focused backend MVP.

The current implementation prioritizes:

- Clear route design
- Input validation
- Database persistence
- Structured responses
- Automated tests
- Scope control
- Documentation

It is not intended to serve as clinical software or replace professional medical guidance.
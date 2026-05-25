# Interview Notes — Medical Symptom Tracker V2

## Purpose of This File

This file tracks the concepts, questions, and explanations I need to master for interviews.

The goal is not to memorize code line by line. The goal is to understand the architecture well enough to explain:

- What was built
- Why each piece exists
- How data flows through the app
- What tradeoffs were made
- What would change in a production version

---

# 1. Project Purpose

## Concept

Medical Symptom Tracker V2 is a FastAPI backend rebuild of an older Tkinter symptom tracker prototype.

The current app allows a user to submit valid symptom and severity entries, validates that input, stores it in SQLite, and retrieves saved symptom history through API routes.

Future planned features include summary, trend analysis, and export/report logic.

## Questions to Master

- What is Medical Symptom Tracker V2?
- Why was the old Tkinter project rebuilt instead of directly patched?
- What does the app currently do?
- What features are planned but not built yet?
- How does this project show backend/API development ability?
- How does this project support Solutions Engineer / Forward Deployed Engineer-style roles?

## Strong Answer to Learn Later

Medical Symptom Tracker V2 is a FastAPI backend rebuild of an older Tkinter symptom tracker prototype. Its current purpose is to let users submit valid symptom and severity entries, validate that input, store it in SQLite, and retrieve saved symptom history through API routes. The larger goal is to create a clean backend foundation that can later support summaries, trend analysis, and exportable reports.

---

# 2. Current App State

## Concept

The app currently has:

- Root endpoint
- Health endpoint
- Symptom logging endpoint
- Symptom retrieval endpoint
- Pydantic request validation
- Pydantic response schemas
- SQLite database persistence
- SQLAlchemy model/session setup
- Swagger documentation at `/docs`

The app does not yet have:

- Summary logic
- Trend analysis
- Export/report logic
- Tests
- Frontend UI
- Authentication
- Patient profiles

## Questions to Master

- What routes currently exist?
- What does `POST /symptoms` do?
- What does `GET /symptoms` do?
- What does the app validate?
- What does the app store?
- What does the app return?
- What is not built yet?
- Why is it important to separate current functionality from future functionality?

## Strong Answer to Learn Later

The app currently has a working FastAPI backend with root and health endpoints, a `POST /symptoms` endpoint that validates and saves symptom entries to SQLite, and a `GET /symptoms` endpoint that retrieves saved entries. It validates symptoms against the allowed list, validates severity from 1 to 10, stores entries with an ID and timestamp, and uses response schemas so the API output is structured and documented in Swagger. It does not yet have summary, trend analysis, reports, tests, or a frontend.

---

# 3. FastAPI

## Concept

FastAPI is the backend web framework used to create and run the API routes.

`app = FastAPI()` creates the main application object that Uvicorn runs.

FastAPI handles:

- Receiving HTTP requests
- Matching requests to routes
- Using Pydantic validation
- Returning JSON responses
- Generating Swagger documentation at `/docs`

## Questions to Master

- What is FastAPI?
- What does `app = FastAPI()` do?
- What is the difference between FastAPI and Uvicorn?
- Why use FastAPI for this project?
- What does FastAPI provide automatically?
- How does FastAPI connect with Pydantic?

## Strong Answer to Learn Later

FastAPI is the web framework powering the backend API. `app = FastAPI()` creates the main application instance that Uvicorn runs. FastAPI receives HTTP requests, routes them to the correct function, works with Pydantic for validation, returns JSON responses, and automatically generates interactive API documentation through Swagger.

---

# 4. Uvicorn

## Concept

Uvicorn is the local development server that runs the FastAPI app.

Command used:

```bash
python -m uvicorn app.main:app --reload

---


## GET /symptoms/{symptom_id}

This route retrieves one symptom entry by its database ID.

Strong answer:
`GET /symptoms/{symptom_id}` retrieves a single stored symptom entry. FastAPI reads the `symptom_id` path parameter from the URL, SQLAlchemy queries the `SymptomEntry` table for that ID, and if no matching row exists, the route raises a 404 error with `HTTPException`.

Key concepts to master later:
- Path parameters
- Why `symptom_id` is typed as `int`
- How FastAPI extracts URL values
- How SQLAlchemy filters by ID
- What `.first()` does
- Why missing records should return `404 Not Found`
- How `HTTPException` works
- How this route differs from `GET /symptoms`

---

## DELETE /symptoms/{symptom_id}

This route deletes one stored symptom entry by its database ID.

Strong answer:
`DELETE /symptoms/{symptom_id}` removes one symptom entry from the SQLite database. FastAPI reads the `symptom_id` path parameter from the URL, SQLAlchemy queries the `SymptomEntry` table for that ID, and if the row exists, the route deletes it and commits the change. If no matching row exists, it returns a 404 error.

Key concepts to master later:
- DELETE routes
- Path parameters
- Querying before deleting
- Why missing records return 404
- What `db.delete()` does
- Why `db.commit()` is needed after delete
- How this completes basic CRUD behavior

---

## DELETE route / db.delete()

- DELETE is an HTTP method used to remove a resource by ID.
- Pattern: lookup first with .first(), guard with 404 if None, then db.delete() + db.commit().
- db.delete(entry) stages the removal. db.commit() writes it permanently to SQLite.
- No response_model needed on delete — return a plain confirmation dict.
- Deletions are permanent. No built-in undo in this stack.
- IDs never reuse after deletion — SQLite auto-increment only moves forward.
- CRUD is now complete: POST (create), GET all, GET one, DELETE.
- Consistent route structure across all four operations makes the codebase readable
  and predictable — same session dependency, same 404 guard pattern, same commit flow.
- What is CRUD?

---

## GET /summary — aggregation route

- Aggregation means computing derived statistics from a collection of records.
- This route replicates the "View Summary" screen from the original Tkinter app.
- Counter(iterable) from collections tallies occurrences. .most_common(1)[0][0]
  returns the single most frequent item.
- max(entries, key=lambda e: e.logged_at) finds the most recent entry by
  comparing logged_at datetime values — no SQL ORDER BY needed at this scale.
- Optional[type] in Pydantic means the field can be None.
  Used here because averages/max/latest are undefined for empty datasets.
- Current approach: load all rows into Python, compute in Python.
  Alternative at scale: use SQL AVG(), MAX(), COUNT(), GROUP BY via SQLAlchemy.
- New route file = new router = one new import + one include_router in main.py.
  This is the standard pattern for every new feature group.

This route summarizes all stored symptom entries.

Strong answer:
`GET /summary` reads symptom entries from SQLite and calculates useful summary statistics, including total entries, average severity, highest severity, most common symptom, and latest entry. This is the first route that goes beyond basic CRUD because it derives meaning from stored data instead of only creating, reading, or deleting records.

Key concepts to master later:
- Aggregation logic
- Difference between CRUD and derived data
- Why summary logic reads from SQLite
- Why empty states return `None` / `null`
- How `Counter` finds the most common symptom
- How `max(..., key=lambda e: e.logged_at)` finds the latest entry
- Why loading all rows into Python is fine for MVP but not ideal at large scale
- How SQL aggregation could replace Python aggregation later
- Why `SummaryResponse` documents and enforces the output shape

---

## GET /trends — time-windowed aggregation route

- timedelta(days=5) represents a duration. datetime.now() - timedelta(days=5)
  produces a cutoff datetime exactly 5 days in the past.
- Filtering by time window in the database query (not in Python) is more efficient
  — only matching rows are transferred from SQLite to Python.
- SQLAlchemy filter syntax: .filter(Model.column >= value) maps to SQL WHERE.
- dominant_symptom = the symptom logged most often in the period.
- average_severity = computed only for entries matching the dominant symptom,
  not all entries in the window.
- RECOMMENDATIONS dict = a lookup table. Key is symptom name, value is safe text.
  .get(key, fallback) returns fallback if the key is not found — defensive coding.
- PERIOD_DAYS as a module-level constant = single source of truth.
  Change once, reflected everywhere it is used.
- Counter.most_common(1)[0][0] = most frequent item. [0] = first tuple (item, count),
  second [0] = the item itself.
- This route is read-only. No writes, no commits, no session mutations.

---

## Import Path Issue — Route Files

When `main.py` imports a router with:

`from app.routes.trends import router as trends_router`

Python expects a file located at:

`app/routes/trends.py`

The import path must match the folder and file structure exactly.

Key concepts to master later:
- Python import paths
- Difference between `routes/` and `services/`
- Why route files expose `router = APIRouter()`
- Why `main.py` must include each router
- Why creating a file in the wrong folder causes import errors

---

## GET /report — composite aggregation route

- A composite route assembles multiple data blocks into one response.
  The consumer gets everything in a single API call instead of making three.
- One DB call + Python filtering is more efficient than multiple DB calls
  when all the data is needed anyway.
- generated_at captured once at the top ensures timestamp consistency
  across the whole report. Calling datetime.now() twice risks inconsistency.
- Logic duplication (RECOMMENDATIONS, summary/trend calc) is accepted MVP debt.
  The clean solution is a services layer — functions in app/services/ that
  both the route and the report can import and call. Refactor after MVP.
- ReportSummaryBlock / ReportTrendBlock are separate schema classes even
  though they mirror SummaryResponse / TrendResponse. This lets them evolve
  independently without coupling two different parts of the API.
- DISCLAIMER and PERIOD_DAYS as module-level constants = single source of truth.
  Uppercase by Python convention = signals "this is a constant, do not reassign."
- Routes should not call other routes internally. Pass data or share logic
  via service functions instead. Calling routes internally creates hidden
  dependencies and makes debugging harder.

This route creates a structured report from stored symptom data.

Strong answer:
`GET /report` combines raw symptom entries, summary statistics, 5-day trend analysis, a generated timestamp, and a disclaimer into one structured JSON response. It rebuilds the original Tkinter Export Summary concept, but keeps the MVP backend-focused by returning JSON instead of PDF or CSV.

Key concepts to master later:
- Composite routes
- Report composition
- Difference between raw entries, summary, trend, and report
- Why JSON comes before PDF/CSV export
- Why medical-adjacent reports need disclaimers
- Why routes should not call other routes internally
- Why duplicated summary/trend logic is acceptable as MVP technical debt
- Why shared logic may later move into service files

---

## pytest + FastAPI TestClient — first tests

- pytest is Python's standard testing framework. It discovers test files
  (test_*.py) and test functions (test_*) automatically.
- TestClient wraps the FastAPI app and simulates HTTP requests in memory.
  No server needs to be running. The full routing + response stack is exercised.
- assert <condition> is how a test makes a claim. True = pass. False = fail
  with a clear error showing expected vs actual.
- Two asserts per test is standard: one for status code, one for response body.
- httpx is required by FastAPI's TestClient internally — install it, don't import it.
- tests/__init__.py (empty file) tells Python the tests/ folder is a package.
  Without it, pytest can hit import resolution errors on some setups.
- Importing app from app.main in tests triggers Base.metadata.create_all().
  Fine for stateless tests. Requires a test database override for DB-backed tests.
- The home tests are stateless — they pass or fail purely based on route logic,
  not on data, timing, or environment. This makes them the most reliable tests
  in the project and the right starting point.
- Test isolation: home tests do not share state with each other or with the DB.
  Each client.get() is an independent request.

The first automated tests cover the simplest API routes: GET / and GET /health.

Strong answer:
The project uses pytest and FastAPI's TestClient to test API routes without manually opening Swagger. The first tests confirm that the root endpoint and health endpoint return the expected status codes and JSON responses. This creates a testing foundation before adding more complex database-backed route tests.

Key concepts to master later:
- pytest
- TestClient
- status code assertions
- JSON response assertions
- Difference between manual Swagger testing and automated tests
- Why simple routes are tested before database routes

---

## Schema unit tests — testing Pydantic models directly

- Pydantic models can be instantiated directly in tests without any HTTP or DB.
  SymptomLogRequest(symptom="pain", severity=7) runs the full validator in one line.
- pytest.raises(ValidationError) is a context manager that asserts the wrapped
  code raises the specified exception. Test passes if it raises, fails if it doesn't.
- ValidationError is Pydantic's exception type for any field that fails validation —
  wrong type, out of range, failed custom validator, etc.
- Testing the schema in isolation means schema failures are immediately distinguishable
  from route failures or database failures. One layer, one responsibility.
- You do not need to test every valid symptom + every edge case. Testing the mechanism
  once (lowercase normalises, whitespace strips, invalid rejects) is sufficient.
  Trust the code path, not every possible input.
- Layered testing strategy:
    Layer 1 — schema tests: pure Pydantic, no HTTP, no DB (fastest, most isolated)
    Layer 2 — stateless route tests: HTTP via TestClient, no DB (test_home.py)
    Layer 3 — DB-backed route tests: full cycle with test database (next step)
- Each layer only tests what belongs to it. Route tests do not re-test validation.
  Schema tests do not re-test routing.

These tests verify that SymptomLogRequest correctly validates and normalizes incoming symptom data before route or database logic runs.

Strong answer:
The schema tests validate the Pydantic layer directly. They confirm that valid symptoms pass, lowercase and space-padded symptoms normalize to the canonical display value, invalid symptoms fail, and severity values outside 1–10 raise validation errors. This proves bad data is rejected before it reaches the database.

Key concepts to master later:
- Unit testing validation logic
- pytest
- ValidationError
- pytest.raises()
- Testing valid and invalid inputs
- Why schema tests do not need a database
- Why validation should be tested before database route tests

---

## Database-backed route tests — dependency override pattern

- app.dependency_overrides[get_db] = override_get_db replaces the real DB
  session with a test DB session for every route that uses Depends(get_db).
  No route code changes. The swap is invisible to the routes.
- A separate test engine + test DB file isolates test data from real data.
  symptom_tracker.db is never touched during tests.
- @pytest.fixture(autouse=True) applies a fixture to every test in the file
  automatically. No test needs to request it explicitly.
- yield inside a fixture separates setup (before yield) from teardown (after yield).
  create_all before yield, drop_all after yield = fresh DB per test.
- Base.metadata.create_all(bind=engine) creates all tables registered with Base.
  Base.metadata.drop_all(bind=engine) drops all of them. Together they reset state.
- Each test is self-contained: it creates its own data, acts on it, and asserts
  the result. No test relies on another test having run first.
- Capturing IDs from POST responses to use in subsequent GET/DELETE calls within
  the same test is the correct pattern. Never hardcode IDs in DB-backed tests.
- 422 = Pydantic validation rejected the input before it reached the route function.
- 404 = route ran, queried DB, found nothing, raised HTTPException.
- Both failure paths are tested independently because they fail for different reasons.

These tests verify the full route/database cycle for symptom endpoints.

Strong answer:
Database-backed route tests use FastAPI's TestClient with a separate test SQLite database. The tests override the normal get_db dependency so test requests write to test_symptom_tracker.db instead of the real development database. This allows POST, GET, GET by ID, DELETE, 404 behavior, and validation errors to be tested safely without polluting real app data.

Key concepts to master later:
- Test database isolation
- Dependency overrides
- Why route tests should not use the real development database
- Full request cycle testing
- Testing POST /symptoms
- Testing GET /symptoms
- Testing GET /symptoms/{id}
- Testing DELETE /symptoms/{id}
- Testing 404 behavior
- Testing 422 validation errors

---

## Testing derived-data routes — summary, trends, report

- Derived-data routes (summary, trends, report) compute results from stored data.
  Their tests must create data first, then call the route, then assert the result.
- Empty-state tests (no entries) are as important as populated tests.
  They confirm the route handles zero data gracefully without crashing.
- Loose assertions for long strings: use "word" in data["field"].lower()
  instead of exact equality. Avoids brittle tests that break on minor wording changes.
- Presence assertions for optional fields: assert data["field"] is not None
  confirms a field exists without re-testing its internal structure,
  which is covered elsewhere.
- Verifiable math: every numeric assertion in the tests can be checked by hand.
  If you can't verify the expected value manually, the assertion is a guess.
- Two test DB files (test_symptom_tracker.db, test_summary_trends_report.db)
  keep test suites independent. Add both to .gitignore.
- Module-level dependency_overrides has a subtle ordering risk in multi-file
  test suites. The robust pattern is to set and clear the override inside the
  fixture (autouse=True) rather than at module level. Good refactor candidate.
- Test coverage layers now complete:
    Layer 1 — schema: test_schemas.py (pure Pydantic, no HTTP, no DB)
    Layer 2 — stateless routes: test_home.py (HTTP, no DB)
    Layer 3 — CRUD routes: test_symptoms.py (HTTP + DB)
    Layer 4 — derived routes: test_summary_trends_report.py (HTTP + DB + computation)

These tests verify the derived-data routes.

Strong answer:
The summary, trends, and report tests validate that the app can calculate useful information from stored symptom entries. They use a separate test database, create their own data through POST /symptoms, and then verify that GET /summary, GET /trends, and GET /report return the expected calculated outputs.

Key concepts to master later:
- Testing derived data
- Testing empty states
- Testing aggregation logic
- Testing trend logic
- Testing composite report responses
- Why tests create their own data instead of relying on existing database state
- Why report tests compare nested response blocks
- Difference between testing CRUD routes and testing calculated output routes

---

## Test isolation bug — dependency_overrides leakage between files

ROOT CAUSE:
app.dependency_overrides is a global dict on the FastAPI app object.
When set at module level in multiple test files, the last imported module wins
for the entire test session. pytest imports all modules before running any tests.

SYMPTOM:
"no such table: symptom_entries" — tables were created in one DB,
but the route queried a different DB because the override was replaced.

FIX:
Move app.dependency_overrides[get_db] = override_get_db into the autouse fixture,
not at module level. Clear it with app.dependency_overrides.clear() after yield.

FIXTURE ORDER (correct pattern):
  1. Set override         ← route now uses this file's test DB
  2. create_all           ← tables exist in this file's test DB
  3. yield                ← test runs
  4. clear overrides      ← override removed, no leakage
  5. drop_all             ← DB cleaned

RULE:
Any global state that is modified during tests must be reset after each test.
app.dependency_overrides is global. Always set it in setup and clear it in teardown.

INTERVIEW POINT:
"How do you prevent test database leakage in FastAPI?"
→ Use dependency_overrides inside a scoped autouse fixture, not at module level.
   Set before yield, clear after yield. Each test file manages its own override
   and cleans up after itself.

FastAPI's app.dependency_overrides is global on the app object. If one test file sets app.dependency_overrides[get_db] at module level, that override can leak into other test files.

Problem:
A fixture may create tables in one test database, while the route uses a different test database because another file overwrote the dependency override. This can cause "no such table: symptom_entries."

Fix:
Set the dependency override inside a test fixture before each test and clear it after each test.

Strong answer:
Database-backed route tests need isolated dependency overrides. The test should create tables, set app.dependency_overrides[get_db] to the test database session, run the test, clear the override, and drop the tables. This prevents one test file from accidentally using another test file's database session.

---

## .gitignore — repo hygiene

- .gitignore tells Git which files and folders to never track, stage, or commit.
- Each line is a pattern. Trailing / means directory. * is a wildcard.
- Three categories of things to always ignore:
    1. Generated at runtime: __pycache__/, *.pyc, .pytest_cache/
    2. Local environment: .venv/, .env (secrets live here — never commit)
    3. Data files: *.db, *.sqlite — runtime data, not source code

- .gitignore only prevents UNTRACKED files from being added.
  If a file was already committed, .gitignore has no effect on it.
  To untrack: git rm --cached <filename>, then commit the removal.

- requirements.txt is NEVER ignored — it is how others install the project.
- Virtual environment folders (.venv/, venv/) are ALWAYS ignored —
  they contain gigabytes of packages that are re-installed from requirements.txt.

- Useful commands:
    git check-ignore -v <filename>   → confirm why a file is ignored
    git status --ignored             → list all currently ignored files
    git rm --cached <filename>       → stop tracking an already-committed file

- INTERVIEW POINT:
  "What goes in .gitignore?"
  → Generated files, local config, secrets (.env), data files, OS noise,
    and virtual environments. Never source code, never requirements.txt.

.gitignore prevents local-only files from being committed to the repository.

Strong answer:
The project uses .gitignore to keep generated files, local SQLite databases, test databases, cache folders, virtual environments, and environment variables out of GitHub. This keeps the repo clean, avoids leaking local data, and makes the project easier for another developer or reviewer to clone and run.

Key concepts to master later:
- Why database files usually should not be committed
- Difference between source code and generated/local files
- Why __pycache__ and .pytest_cache are ignored
- Why .env should not be committed
- Why requirements.txt should be committed
- How git status helps verify what will be committed

---

### 7. INTERVIEW_NOTES.md — add this

README — why it matters for portfolio projects

- A README is the first impression. Reviewers form opinions before reading code.
- Structure every README for multiple audiences:
Non-technical: overview, what it does, why it exists
Technical: route table, tech stack, setup steps, test coverage
Interviewer: portfolio notes, limitations, planned improvements
- Limitations section = self-awareness. Name what you did not build and why.
This is more impressive than pretending the project is complete.
- Planned improvements = shows you understand the gap between MVP and production.
- Always include a disclaimer on health/medical projects, even demo ones.
python -m uvicorn is safer than uvicorn alone across different environments.
- Keep it current. Stale READMEs (wrong test counts, outdated route tables)
signal that documentation is an afterthought.
- INTERVIEW POINT:
"Walk me through your project."
→ Start with the README sections in order: what it is, why it was built,
what it does, how it is tested, what its limits are, what comes next.
The README is a script for that answer.

The README explains the project to someone who has never seen the code.

Strong answer:
The README turns the project from a private coding exercise into a portfolio-ready artifact. It explains what the app does, why it exists, what routes are available, how to run it, how to test it, what the current limitations are, and what future improvements could be added.

Key concepts to master later:
- README as reviewer onboarding
- Difference between built features and future improvements
- Why setup instructions matter
- Why route tables help API reviewers
- Why limitations improve credibility
- How documentation supports technical interviews

---

## Root endpoint as API landing guide

- A well-designed API root (GET /) orients visitors immediately.
  It answers: what is this, where are the docs, what input is valid, what routes exist.
- This is a common convention in developer-friendly APIs.
  It demonstrates awareness of developer experience (DX), not just functionality.

- valid_symptoms in home.py is a hardcoded list — acceptable for stable MVP data.
  The clean version imports VALID_SYMPTOMS from schemas.py to keep one source of truth.
  This is a good example of accepted technical debt to note in interviews.

- Test design principle — loose assertions over strict equality:
  assert "Pain" in data["valid_symptoms"]     ← survives adding more symptoms
  assert "log_symptom" in data["available_routes"]   ← survives adding more routes
  vs.
  assert data == { ... entire dict ... }      ← breaks on any addition
  Brittle tests are worse than no tests — they create noise and erode trust.

- String continuation with parentheses:
  "long string " + "continued"  ← explicit concatenation
  ("long string "               ← implicit concatenation via parentheses (preferred)
   "continued")
  Both work. Parentheses version is cleaner for long descriptions.

- INTERVIEW POINT:
  "How would you improve a basic root endpoint?"
  → Return an API guide: description, docs URL, valid inputs, available routes.
    It costs nothing to add and signals that you think about the API consumer.

The root endpoint GET / now acts as a lightweight API landing guide.

Strong answer:
Instead of only returning a generic message, GET / now gives a reviewer or user a quick overview of the API, including the docs URL, valid symptoms, severity scale, available routes, and disclaimer. This improves usability without adding a frontend or terminal prompts.

Key concepts to master later:
- Difference between API landing response and frontend UI
- Why terminal prompts are not ideal for backend user guidance
- Why GET / can serve as an API guide
- Why tests need to update when response contracts change
- How this mirrors the old Tkinter home screen in API form

---

## API_PLAN.md — Technical API Documentation

Strong answer:
`API_PLAN.md` documents the current API routes, validation rules, response expectations, error behavior, current limitations, and future API improvements. It complements the README by acting as a more technical reference for how the API is structured and what each route is expected to do.

Key concepts to master later:
- README vs API_PLAN.md
- API documentation as technical reference
- Route table documentation
- Request and response expectations
- Validation rules
- Error code documentation
- Current limitations
- Future API roadmap
- Why documentation must stay aligned with code

Important distinction:
`README.md` is the public project overview. It explains what the project is, how to run it, and why it matters.

`docs/API_PLAN.md` is the technical API reference. It explains the current routes, request bodies, validation behavior, response behavior, error handling, limitations, and planned API improvements.

Interview point:
If asked, "How do you document your API?" a strong answer is:

"I maintain both a README and an API plan. The README explains the project at a portfolio level, while the API plan documents the actual route structure, validation rules, response expectations, error behavior, current limitations, and future API improvements. This keeps the project understandable to both reviewers and technical collaborators."

Interview point:
If asked, "What would you improve next?" point to the Future API Improvements section:
- service layer refactor
- pagination/filtering
- PostgreSQL
- versioned API prefix
- PDF/CSV export
- patient/profile endpoints

Interview point:
If asked, "What are the limitations of your current implementation?" point to:
- no authentication
- no patient profiles
- SQLite only
- no pagination
- no update route
- fixed 5-day trend window
- non-diagnostic recommendations only

Why this matters:
A project with current documentation signals that it was planned, built, and maintained deliberately rather than hacked together.

---

## PROJECT_BRIEF.md — purpose and portfolio positioning

- A project brief answers WHY — why it exists, who it is for, what decisions were made.
  API_PLAN.md answers WHAT — what routes exist, what they return, what is planned.
  README.md answers HOW — how to install, run, and test it.
  All three serve different readers. All three are needed.

- MVP scope table with status checkmarks = visible progress tracking.
  Interviewers can see at a glance what is done and what is not.

- Non-MVP / intentionally postponed section is powerful in interviews.
  It shows you made deliberate tradeoffs, not that you ran out of time.
  "I chose not to build X yet because..." is a stronger answer than "I didn't get to X."

- Portfolio value section = your pitch, written in advance.
  Name the roles this project is relevant to. Name the skills it demonstrates.
  Do not make the reviewer guess why this project matters.

- Disclaimer is non-optional for health-adjacent projects.
  Any app involving symptoms, severity, or recommendations needs explicit
  language that it is not medical software. Include it every time.

- Request flow in one line:
  HTTP request → FastAPI router → Pydantic validation → Route function
  → SQLAlchemy session → SQLite
  Memorise this. It answers "walk me through your architecture" in interviews.

- INTERVIEW POINT:
  "Tell me about this project."
  → Use the brief sections in order: background → problem → MVP → architecture
    → what it demonstrates → what comes next.
    The brief is the script for that answer.

Strong answer:
`PROJECT_BRIEF.md` explains the project at the product and portfolio level. It defines the project purpose, background, problem statement, target users, MVP scope, non-MVP scope, architecture direction, limitations, and future roadmap. It helps a reviewer understand why the project exists before reading the code.

Key concepts to master later:
- Project brief vs README vs API plan
- MVP scope
- Non-MVP scope
- Problem statement
- Target users
- Portfolio positioning
- Current limitations
- Future roadmap
- Why scope control matters

---

## ARCHITECTURE_NOTES.md — internal documentation

- Three-document documentation structure:
    PROJECT_BRIEF.md   → why it exists (business / intent level)
    API_PLAN.md        → what routes do (API contract level)
    ARCHITECTURE_NOTES.md → how it works internally (code level)

- Startup sequence — critical to understand and memorise:
    1. Uvicorn loads app.main:app
    2. Base and engine imported from database.py
    3. app.models imported → registers SymptomEntry with Base.metadata
    4. create_all(bind=engine) → creates tables if missing
    5. FastAPI app created, routers included, server starts

- WHY import app.models before create_all:
    create_all only creates tables that Base.metadata knows about.
    Base.metadata only knows about a model after the class is defined.
    The class is defined when the module is imported.
    No import = no registration = no table created.

- Request flow in one line:
    HTTP → FastAPI router → Pydantic validation → Depends(get_db)
    → SQLAlchemy → SQLite → response_model → JSON

- Schema separation principle:
    Pydantic models = API contract (what the client sends and receives)
    SQLAlchemy models = database structure (what is stored)
    These should never be merged. They serve different layers.

- Technical debt table = structured honesty in interviews.
    Name what you didn't build and why. Show you understand the tradeoff.
    SQLite vs PostgreSQL, no service layer, no migrations — all explainable.

- Alembic = the tool for database migrations in SQLAlchemy projects.
    create_all is fine for MVP. Alembic is needed when schema changes
    must be applied to existing databases without losing data.

- INTERVIEW POINT:
    "Walk me through your architecture."
    → Use this document as the script:
      FastAPI routes → Pydantic validates → SQLAlchemy sessions →
      SQLite persists → response schema filters output → JSON returned.
      Tests use dependency_overrides to swap the real DB for a test DB.
      Technical debt is known and documented.

Strong answer:
`ARCHITECTURE_NOTES.md` explains how the backend works internally. It documents the startup flow, request flow, route organization, schema layer, database layer, testing architecture, accepted MVP tradeoffs, and future architecture improvements.

Key concepts to master later:
- Startup flow
- Request flow
- Route organization
- Schema separation
- Database sessions
- SQLAlchemy model registration
- Response models
- Test database isolation
- Dependency override pattern
- MVP technical debt
- Future architecture roadmap

Core startup flow:
Uvicorn loads `app.main:app`, `main.py` imports `Base` and `engine`, imports `app.models` so SQLAlchemy registers the models, runs `Base.metadata.create_all(bind=engine)`, creates the FastAPI app, includes routers, and starts accepting requests.

Core request flow:
HTTP request → FastAPI app → route file → Pydantic validation → route function → `Depends(get_db)` → SQLAlchemy session → SQLite → response model → JSON response.

Important interview point:
Request schemas, response schemas, and database models are separate because they serve different layers. Request schemas validate incoming data, response schemas define the public API output, and database models define how data is stored internally.

Important testing point:
Database-backed tests use FastAPI dependency overrides to replace the real database session with a test database session. Overrides must be scoped inside fixtures and cleared after tests to prevent leakage between test files.

---


# Architecture

## Overview

The system follows a classic layered/clean architecture, separating
HTTP concerns from business logic from persistence:

```
┌─────────────────────────────────────────────────────────────┐
│  Frontend (static HTML/CSS/JS)                              │
│  - Executive dashboard, genre table, screening log, scenario │
└───────────────────────────┬───────────────────────────────────┘
                            │ HTTP (JSON)
┌───────────────────────────▼───────────────────────────────────┐
│  API layer  (backend/app/api/*)                              │
│  - FastAPI routers: request/response mapping, HTTP errors    │
└───────────────────────────┬───────────────────────────────────┘
                            │
┌───────────────────────────▼───────────────────────────────────┐
│  Service layer (backend/app/services/*)                      │
│  - screening_service: CRUD + validation                      │
│  - analytics_service: Executive Summary, Genre/Monthly rollup│
│  - scenario_service:  what-if revenue/profit calculator      │
└───────────────────────────┬───────────────────────────────────┘
                            │
┌───────────────────────────▼───────────────────────────────────┐
│  Persistence layer (backend/app/models.py, database.py)      │
│  - SQLAlchemy ORM models: Screen, Genre, Screening            │
│  - SQLite by default (swappable for PostgreSQL via env var)   │
└─────────────────────────────────────────────────────────────┘
```

## Why this stack

* **FastAPI** — async-capable, automatic OpenAPI docs (`/docs`), and
  Pydantic-based validation map cleanly onto a data-entry-heavy domain
  like a box-office log.
* **SQLAlchemy + SQLite** — the dataset (single-venue, ~120 screenings/yr)
  does not need a heavyweight database server. `DATABASE_URL` can be
  pointed at PostgreSQL for a multi-venue/production deployment with no
  code changes, since the ORM is dialect-agnostic.
* **Plain HTML/CSS/JS frontend** — no build tooling required; the whole
  project runs from `pip install` + a static file server, which keeps
  the "fully runnable after extraction" requirement simple to satisfy.

## Key design decisions

1. **Reports are computed, not stored.** The Executive Summary and
   Genre/Monthly rollup are pure functions of the `Screening` table, just
   like the spreadsheet recalculates its formulas. This guarantees the
   dashboard is always in sync with the underlying log — there is no
   "stale cache" failure mode.
2. **Scenario Model is stateless.** It is a calculator, not a database
   entity — mirroring the workbook's what-if sheet, which is not tied to
   any specific historical data.
3. **Genre/Screen normalisation.** Free-text columns in the spreadsheet
   became foreign-key relationships, enabling referential integrity and
   consistent reporting (see `docs/ER_DIAGRAM.md`).
4. **Service layer isolates business rules from HTTP.** All spreadsheet
   formulas were ported into `app/services/*`, each function documenting
   the exact cell/formula it replaces (see inline docstrings and
   `docs/ASSUMPTIONS.md`). This makes the mapping from spreadsheet to code
   auditable and testable independent of the web framework.

## Data flow: seeding

```
data/sample_screenings.csv
        │
        ▼
backend/app/seed_data.py  (parses CSV, looks up/creates Genre & Screen,
                            inserts Screening rows, skips duplicates)
        │
        ▼
   SQLite database (cinema.db)
        │
        ▼
   API + Frontend
```

## Testing strategy

* **Service-level unit tests** exercise business logic against an
  in-memory SQLite database, with expected values cross-checked against
  the original workbook's cached formula results (see
  `backend/tests/test_analytics_service.py`,
  `backend/tests/test_scenario_service.py`).
* **API integration tests** use FastAPI's `TestClient` to verify HTTP
  status codes, validation errors, and response shapes end-to-end.

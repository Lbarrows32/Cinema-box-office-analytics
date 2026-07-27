# Cinema Box Office Analytics

A from-scratch backend + dashboard that reverse-engineers a cinema
box-office revenue-tracking spreadsheet into a fully working,
database-backed application — no Excel dependency required.

## 1. Project Overview

The original workbook tracked a single multiplex cinema's box-office
performance across five worksheets: an executive KPI summary, a monthly
revenue-vs-budget chart, a 120-row screening log, a genre/monthly rollup,
and a "what-if" revenue scenario model.

This project re-implements every one of those calculations in code, backed
by a relational database, exposed through a documented REST API, and
visualised in a lightweight web dashboard:

- **Screening Log** → CRUD-able `Screening` records (film, screen, date,
  tickets, revenue, occupancy, customer type, format)
- **Executive Summary** → live-computed KPIs (total revenue, occupancy,
  best-performing genre, membership count, etc.)
- **Genre / Monthly rollup** → revenue and attendance grouped by month and
  genre
- **Revenue Scenario Model** → an interactive what-if calculator for
  occupancy targets, concession income, film-hire cost, and gross profit

See `docs/ASSUMPTIONS.md` for a full account of every ambiguity or bug
found in the source spreadsheet and how it was resolved.

## 2. Features

- REST API (FastAPI) with auto-generated OpenAPI docs at `/docs`
- Full CRUD for screenings with server-side validation (e.g.
  tickets sold cannot exceed seat capacity)
- Executive dashboard KPIs computed live from the screening log (never
  stale, never hand-maintained)
- Genre × month revenue/occupancy rollup
- Interactive revenue scenario planner (current vs. target occupancy)
- SQLite by default; swap to PostgreSQL via one environment variable
- Structured logging, centralised configuration, global error handling
- Static HTML/CSS/JS dashboard — no frontend build step required
- Unit + integration test suite (pytest)
- Docker/Compose support

## 3. Architecture

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full breakdown.
In short: **Frontend → FastAPI routers → Service layer → SQLAlchemy ORM →
SQLite/PostgreSQL**, with all spreadsheet formulas ported into the service
layer (`backend/app/services/`) and documented inline against the exact
cell/formula they replace.

```
cinema-box-office-analytics/
├── backend/
│   ├── app/
│   │   ├── api/                # FastAPI routers
│   │   ├── services/            # Ported business logic
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── database.py          # Engine/session setup
│   │   ├── config.py            # Centralised settings
│   │   ├── logging_config.py
│   │   ├── seed_data.py         # CSV → DB seeding script
│   │   └── main.py              # App entrypoint
│   ├── tests/                   # pytest suite
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/                    # Static dashboard (HTML/CSS/JS)
├── data/
│   └── sample_screenings.csv    # 120 sample screening records
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── ER_DIAGRAM.md
│   ├── DATABASE_SCHEMA.md
│   └── ASSUMPTIONS.md
├── Dockerfile
├── docker-compose.yml
├── COMMITS.md
├── LICENSE
└── .gitignore
```

## 4. Installation

### Prerequisites

- Python 3.11+
- pip

### Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Seed the database with sample data

```bash
python -m app.seed_data
# -> Inserted 120 screening records.
```

Re-seed from scratch at any time with `python -m app.seed_data --reset`.

### Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

- Dashboard: <http://localhost:8000/>
- API docs (Swagger): <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

### Run with Docker

```bash
docker compose up --build
```

## 5. Usage

### Explore the dashboard

Open <http://localhost:8000/> and use the tabs to view the Executive
Summary KPIs, the Genre/Monthly table, the full Screening Log, and to run
the Revenue Scenario Model with your own assumptions.

### Call the API directly

```bash
# Executive summary
curl http://localhost:8000/api/v1/analytics/executive-summary

# Genre/monthly rollup
curl http://localhost:8000/api/v1/analytics/genre-monthly

# Run a scenario
curl -X POST http://localhost:8000/api/v1/scenario/run \
  -H "Content-Type: application/json" \
  -d '{
    "annual_screenings": 4380, "avg_seat_capacity": 192,
    "current_occupancy_pct": 0.594, "target_occupancy_pct": 0.68,
    "avg_ticket_price": 14.2, "concession_revenue_ratio": 0.28,
    "annual_fixed_costs": 1840000, "film_hire_ratio": 0.48
  }'
```

Full endpoint reference: [`docs/API.md`](docs/API.md).

### Run the tests

```bash
cd backend
pytest -v
```

## 6. Future Improvements

- **Authentication/authorization** for multi-user, multi-venue deployments
- **Unique member tracking** (the source data only has a "Member" customer
  type, not member IDs — see `docs/ASSUMPTIONS.md` §8)
- **Real concession POS integration** to replace the 28% estimate with
  actual F&B transaction data
- **Multi-venue support** — add a `Venue` entity above `Screen`
- **Charting in the dashboard** (currently tables only; a charting library
  could visualise the monthly revenue trend and genre performance)
- **Bulk CSV import endpoint** for new screening batches, reusing the logic
  already in `seed_data.py`
- **Role-based scenario presets** (e.g. save/name multiple scenario
  configurations for comparison)
- **PostgreSQL migration tooling** (Alembic) for schema versioning in
  production deployments

## License

MIT — see [`LICENSE`](LICENSE).

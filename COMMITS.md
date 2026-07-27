# Example Commit History

The following is a realistic, illustrative commit log for how this project
would have been built incrementally. This file is provided as an example
only — it does not reflect an actual Git history, since the project was
generated as a complete deliverable.

```
a1b2c3d chore: initialise project structure, .gitignore, LICENSE
b2c3d4e feat(models): add Screen, Genre, Screening ORM models
c3d4e5f feat(schemas): add Pydantic request/response schemas with validation
d4e5f6a feat(db): configure SQLAlchemy engine/session, init_db helper
e5f6a7b feat(services): implement screening CRUD service with genre/screen lookup-or-create
f6a7b8c test(services): unit tests for screening create/update/delete + duplicate code guard
a7b8c9d feat(api): add /screenings CRUD routes with pagination and filters
b8c9d0e feat(services): implement analytics_service (executive summary + genre/monthly rollup)
c9d0e1f test(services): pin analytics results against workbook cached formula values
d0e1f2a feat(api): add /analytics routes for executive-summary and genre-monthly
e1f2a3b fix(analytics): correct revenue-variance calculation (was mislabeled ticket-count diff)
f2a3b4c feat(services): implement scenario_service what-if calculator
a3b4c5d fix(scenario): use revenue-based concession formula for target scenario (see ASSUMPTIONS.md)
b4c5d6e test(services): scenario model regression tests against workbook defaults
c5d6e7f feat(api): add /scenario/defaults and /scenario/run endpoints
d6e7f8a feat(seed): CSV-based database seeding script with idempotent inserts
e7f8a9b chore(data): add sample_screenings.csv (120 anonymised screening records)
f8a9b0c feat(frontend): static dashboard shell with tab navigation
a9b0c1d feat(frontend): executive summary KPI cards wired to API
b0c1d2e feat(frontend): genre/monthly and screening log tables
c1d2e3f feat(frontend): scenario model form with live results
d2e3f4a feat(app): FastAPI app wiring, CORS, global exception handler, static mount
e3f4a5b feat(logging): centralised logging configuration
f4a5b6c test(api): integration tests for health, screenings, analytics, scenario endpoints
a5b6c7d docs: add README, ARCHITECTURE.md, API.md, ER_DIAGRAM.md
b6c7d8e docs: add ASSUMPTIONS.md documenting spreadsheet reverse-engineering notes
c7d8e9f chore(docker): add Dockerfile and docker-compose.yml
d8e9f0a chore: pin dependency versions in requirements.txt
e9f0a1b test: raise coverage on edge cases (zero screenings, zero fixed costs)
f0a1b2c docs: finalise README installation/usage sections
```

# Service Template API

A clean, layered REST API service built with **Python 3.12**, **FastAPI**, **SQLAlchemy 2**, **Alembic**, and **PostgreSQL**. It ships with a sample one-to-many domain (`Project` -> `Task`), full CRUD with filtering, pagination, and sorting, consistent JSON error handling, a database-aware `/health` endpoint, real PostgreSQL integration tests, Docker Compose, CI, and a Render Blueprint.

## Live API (Swagger UI)

> **Important Note:** The hosted free-tier web service spins down after 15 minutes of inactivity. The first request after an idle period may take up to **1 minute** while the container wakes up.

- **Interactive API Docs (Swagger):** `https://<your-service-name>.onrender.com/docs`
- **Health Check:** `https://<your-service-name>.onrender.com/health`

*(Replace `<your-service-name>` with your actual Render service URL after deploying.)*

## Architecture

The codebase separates responsibilities into dedicated layers:

- `app/api/` - HTTP routers, dependency wiring, and uniform error handlers (no direct DB access).
- `app/services/` - Business rules and domain error handling.
- `app/repositories/` - SQLAlchemy 2 queries and persistence operations.
- `app/models/` - ORM table definitions.
- `app/schemas/` - Separate Pydantic v2 input/output contracts (`*Create`, `*Update`, `*Out`).
- `app/core/` - Environment-based configuration, engine/session setup, and custom exceptions.

## Quick Start (Local)

1. Optionally copy the example environment file (defaults work out of the box with Docker Compose):

    cp .env.example .env

2. Start PostgreSQL and the API in a single command (Alembic migrations run automatically on startup):

    docker compose up --build

3. Open Swagger UI at http://localhost:8000/docs or check http://localhost:8000/health.

## Running Tests and Linting

Tests run against a dedicated PostgreSQL test container (`db_test` on port `5433`), apply Alembic migrations automatically, and truncate tables between tests for isolation.

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    docker compose up -d db_test
    pytest -v
    ruff check .
    ruff format --check .
    pre-commit install

## Deploying to Render (Step-by-Step)

> **Database Retention Note:** Render's free PostgreSQL database expires after **30 days** (and is deleted after a 14-day grace period). Provision the Blueprint on the day you need the live deployment rather than weeks in advance.

1. Push this repository to GitHub (ensure no `.env` file or real secrets are committed).
2. In the Render Dashboard (https://dashboard.render.com/), click **New +** -> **Blueprint**.
3. Connect your GitHub repository. Render automatically detects `render.yaml` and plans two free resources:
   - `service-template-db` (managed PostgreSQL, free plan)
   - `service-template-api` (Docker web service, free plan, wired to `DATABASE_URL` and `/health`)
4. Click **Apply** to create the database and build/deploy the container.
5. On container startup, the service runs `alembic upgrade head` automatically and starts Uvicorn on Render's injected `PORT`.
6. Once live, verify `https://<your-service-name>.onrender.com/health` returns `{"status":"ok","database":"ok"}`, then update the Swagger link at the top of this README.

## Adapting to a New Domain

To replace `Project` and `Task` with your own entities (for example, `Customer` and `Order`), update the files in this order:

1. **Models (`app/models/`)**: Replace `project.py` and `task.py`, update tables, columns, enums, and relationships, and re-export them in `app/models/__init__.py`.
2. **Migrations (`alembic/versions/`)**: Replace `0001_initial_schema.py` (or generate a new revision with `alembic revision --autogenerate -m "initial schema"`).
3. **Schemas (`app/schemas/`)**: Replace `project.py` and `task.py` with your `*Create`, `*Update`, `*Out`, and `*SortBy` schemas.
4. **Repositories (`app/repositories/`)**: Replace `project.py` and `task.py` with queries, filters, and `SORT_COLUMNS` mappings for your tables.
5. **Services (`app/services/`)**: Replace `project.py` and `task.py` with your business logic and validation rules.
6. **API Layer (`app/api/`)**: Update dependency factories in `app/api/deps.py`, replace `app/api/routers/projects.py` and `app/api/routers/tasks.py`, and register them in `app/main.py`.
7. **Tests (`tests/`)**: Update reusable factories in `tests/conftest.py` and replace `test_projects.py` and `test_tasks.py`.
8. **Configuration (`render.yaml`, `README.md`)**: Update service/database names and documentation links.

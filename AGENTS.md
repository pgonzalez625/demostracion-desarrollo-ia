# AGENTS.md

## Project Snapshot

- Backend API for order tracking (`pedidos-backend`) implemented with Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, PyJWT, bcrypt, and PostgreSQL.
- Packaging/build is defined in `pyproject.toml` with Hatchling; install locally with `pip install -e ".[dev]"`.
- Runtime entrypoint: `app/main.py`; API routes are mounted under `settings.api_v1_prefix` from `app/api/v1/router.py`.
- Main code directories: `app/api`, `app/core`, `app/db`, `app/models`, `app/repositories`, `app/schemas`, `app/services`.
- Tests live in `tests/` and use pytest plus FastAPI `TestClient`; test DB sessions use in-memory SQLite via `tests/conftest.py`.
- PostgreSQL local service is defined in `docker-compose.yml`; Alembic migrations live in `alembic/versions`.
- README is partially stale: it says users/products/orders/JWT are pending, but the current source implements them.

## Required Workflow

- Read this file first, then route to only the relevant `context/*.md` files below.
- Inspect the related source before editing; context files are pointers, not a replacement for code.
- Make the smallest coherent change and keep API, service, repository, schema, model, and migration layers in sync when behavior crosses layers.
- Update tests when behavior changes; add or adjust Alembic migrations when SQLAlchemy model structure changes.
- Update the relevant `context/*.md` when ownership, flows, dependencies, commands, or important constraints change.
- Report changed files, validation run, and whether context files changed.

## Context Routing

- Auth, login, JWT, passwords, roles, current user, admin/customer permissions, or user listing: read `context/AUTH.md` first.
- Products, catalog CRUD, stock, active/inactive products, or product admin rules: read `context/PRODUCTS.md` first.
- Orders, order items, status transitions, cancellation, stock reservation/restoration, or customer/admin order visibility: read `context/ORDERS.md` first.
- Database sessions, SQLAlchemy models, migrations, PostgreSQL, Alembic autogenerate, or local DB setup: read `context/DATABASE.md` first.

## Validation

- Full test suite: `pytest`.
- Single file: `pytest tests/api/test_orders.py` or another explicit test file.
- Single test: `pytest tests/api/test_orders.py::test_name`.
- Lint: `ruff check .`.
- Format check: `ruff format --check .`.
- Local API: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`.
- Local PostgreSQL: `docker compose up -d`, then `alembic upgrade head` when migrations must be applied.

## File Change Policy

- Do not edit generated/runtime cache directories such as `.pytest_cache`, `.ruff_cache`, or `.venv`.
- Keep `.env` local; use `.env.example` for documented environment defaults.
- When adding a new SQLAlchemy model, import it through `app/models/__init__.py` so Alembic metadata discovery keeps seeing all tables.
- Preserve the existing route pattern: endpoint functions translate service exceptions into HTTP errors; business rules belong in services; database persistence belongs in repositories.

## Documentation Policy

- Keep README and context files aligned with code; if prose conflicts with executable config/source, trust source and fix prose when in scope.
- Keep context files short and operational; do not duplicate entire endpoint lists or schemas.

## Security Policy

- Never commit real secrets in `.env`; `SECRET_KEY` in `.env.example` and `app/core/config.py` is a development placeholder.
- Password hashing and token handling live in `app/core/security.py`; do not bypass `hash_password`, `verify_password`, `create_access_token`, or `decode_access_token`.
- Authorization is dependency-based in `app/api/deps.py`; use `require_admin`, `require_customer`, or `get_current_user` rather than ad hoc role checks in endpoints.

## Final Response Requirements

- State what changed and list validation commands run.
- If validation was skipped, say why.
- Mention any context files updated when relevant.

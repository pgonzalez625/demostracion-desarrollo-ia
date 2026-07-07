# Database And Migrations Context

- Source files: `app/db/base.py`, `app/db/session.py`, `app/models/__init__.py`, `alembic/env.py`, `alembic/versions/*.py`, `docker-compose.yml`, `.env.example`.
- Runtime database defaults to PostgreSQL via `DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/pedidos_db`.
- Local PostgreSQL service is `pedidos_postgres` from `docker-compose.yml`; start with `docker compose up -d` before running migrations against the default URL.
- Alembic ignores the placeholder URL in `alembic.ini`; `alembic/env.py` overwrites it from `settings.database_url`.
- Alembic metadata uses `Base.metadata` and imports `app.models` for model registration. Add new models to `app/models/__init__.py` before autogenerating migrations.
- Existing migrations create `users`, `products`, `orders`, and `order_items`.
- Tests do not require PostgreSQL: `tests/conftest.py` overrides FastAPI DB dependency with an in-memory SQLite engine and creates/drops all metadata per test.
- Relevant validation: `pytest` for SQLite-backed tests; `docker compose up -d` then `alembic upgrade head` for PostgreSQL migration verification.

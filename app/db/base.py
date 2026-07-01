from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Clase base declarativa para modelos SQLAlchemy."""


# Importar modelos aquí para que Alembic los detecte en autogenerate.
from app.models import User  # noqa: E402, F401

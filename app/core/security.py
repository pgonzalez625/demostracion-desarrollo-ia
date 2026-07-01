"""Utilidades de seguridad. La lógica JWT se implementará en tareas posteriores."""

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class EmailAlreadyRegisteredError(Exception):
    pass


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)

    def register_customer(self, user_create: UserCreate) -> User:
        existing_user = self.users.get_by_email(user_create.email)
        if existing_user is not None:
            raise EmailAlreadyRegisteredError

        user = User(
            name=user_create.name,
            email=user_create.email,
            password_hash=hash_password(user_create.password),
            role=UserRole.CUSTOMER,
            is_active=True,
        )
        created_user = self.users.create(user)
        self.db.commit()
        return created_user

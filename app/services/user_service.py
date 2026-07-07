from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserNotFoundError(Exception):
    pass


class UserService:
    def __init__(self, db: Session) -> None:
        self.users = UserRepository(db)

    def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return self.users.list(skip=skip, limit=limit)

    def get_user(self, user_id: int) -> User:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        return user

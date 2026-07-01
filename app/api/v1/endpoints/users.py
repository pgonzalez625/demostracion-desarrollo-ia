from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session, require_admin
from app.models.user import User
from app.schemas.user import UserRead
from app.services.user_service import UserNotFoundError, UserService

router = APIRouter(prefix="/users", tags=["users"])
DbSession = Annotated[Session, Depends(get_db_session)]
AdminUser = Annotated[User, Depends(require_admin)]


@router.get("", response_model=list[UserRead])
def list_users(
    db: DbSession,
    _admin: AdminUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[UserRead]:
    users = UserService(db).list_users(skip=skip, limit=limit)
    return [UserRead.model_validate(user) for user in users]


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: DbSession, _admin: AdminUser) -> UserRead:
    try:
        user = UserService(db).get_user(user_id)
    except UserNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found") from exc
    return UserRead.model_validate(user)

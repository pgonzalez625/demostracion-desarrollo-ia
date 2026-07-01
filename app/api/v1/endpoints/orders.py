from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db_session, require_admin, require_customer
from app.core.enums import OrderStatus
from app.models.user import User
from app.schemas.order import OrderCreate, OrderRead, OrderStatusUpdate
from app.services.order_service import (
    InsufficientStockError,
    InvalidOrderError,
    InvalidOrderStatusTransitionError,
    OrderAlreadyCancelledError,
    OrderNotFoundError,
    OrderService,
    ProductNotAvailableError,
    ProductNotFoundInOrderError,
)

router = APIRouter(prefix="/orders", tags=["orders"])
DbSession = Annotated[Session, Depends(get_db_session)]
CustomerUser = Annotated[User, Depends(require_customer)]
CurrentUser = Annotated[User, Depends(get_current_user)]
AdminUser = Annotated[User, Depends(require_admin)]


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(order_create: OrderCreate, db: DbSession, customer: CustomerUser) -> OrderRead:
    try:
        order = OrderService(db).create_order(order_create, customer)
    except InvalidOrderError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid order",
        ) from exc
    except ProductNotFoundInOrderError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        ) from exc
    except ProductNotAvailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is not available",
        ) from exc
    except InsufficientStockError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Insufficient stock",
        ) from exc

    return OrderRead.model_validate(order)


@router.get("", response_model=list[OrderRead])
def list_orders(
    db: DbSession,
    current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    status_filter: Annotated[OrderStatus | None, Query(alias="status")] = None,
    user_id: Annotated[int | None, Query(ge=1)] = None,
) -> list[OrderRead]:
    orders = OrderService(db).list_orders(
        current_user,
        skip=skip,
        limit=limit,
        status=status_filter,
        user_id=user_id,
    )
    return [OrderRead.model_validate(order) for order in orders]


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: int, db: DbSession, current_user: CurrentUser) -> OrderRead:
    try:
        order = OrderService(db).get_order(order_id, current_user)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        ) from exc
    return OrderRead.model_validate(order)


@router.patch("/{order_id}/status", response_model=OrderRead)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: DbSession,
    _admin: AdminUser,
) -> OrderRead:
    try:
        order = OrderService(db).update_order_status(order_id, status_update.status)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        ) from exc
    except InvalidOrderStatusTransitionError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invalid order status transition",
        ) from exc
    return OrderRead.model_validate(order)


@router.post("/{order_id}/cancel", response_model=OrderRead)
def cancel_order(order_id: int, db: DbSession, current_user: CurrentUser) -> OrderRead:
    try:
        order = OrderService(db).cancel_order(order_id, current_user)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        ) from exc
    except OrderAlreadyCancelledError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Order already cancelled",
        ) from exc
    except InvalidOrderStatusTransitionError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Invalid order status transition",
        ) from exc
    return OrderRead.model_validate(order)

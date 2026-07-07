from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.enums import OrderStatus
from app.models.order import Order


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, order: Order) -> Order:
        self.db.add(order)
        self.db.flush()
        self.db.refresh(order)
        return order

    def list_for_user(self, user_id: int, skip: int = 0, limit: int = 100) -> list[Order]:
        statement = (
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items))
            .order_by(Order.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        status: OrderStatus | None = None,
        user_id: int | None = None,
    ) -> list[Order]:
        statement = select(Order).options(selectinload(Order.items)).order_by(Order.id)
        if status is not None:
            statement = statement.where(Order.status == status)
        if user_id is not None:
            statement = statement.where(Order.user_id == user_id)
        statement = statement.offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def get_by_id_with_items(self, order_id: int) -> Order | None:
        statement = select(Order).where(Order.id == order_id).options(selectinload(Order.items))
        return self.db.scalar(statement)

    def update_status(self, order: Order, status: OrderStatus) -> Order:
        order.status = status
        self.db.flush()
        self.db.refresh(order)
        return order

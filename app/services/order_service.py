from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.enums import OrderStatus, UserRole
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.user import User
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderCreate


class InvalidOrderError(Exception):
    pass


class ProductNotAvailableError(Exception):
    pass


class ProductNotFoundInOrderError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class OrderNotFoundError(Exception):
    pass


class InvalidOrderStatusTransitionError(Exception):
    pass


class OrderAlreadyCancelledError(Exception):
    pass


class OrderService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.orders = OrderRepository(db)
        self.products = ProductRepository(db)

    def create_order(self, order_create: OrderCreate, customer: User) -> Order:
        quantities: dict[int, int] = defaultdict(int)
        for item in order_create.items:
            quantities[item.product_id] += item.quantity

        if not quantities:
            raise InvalidOrderError

        products = self.products.get_many_for_update(list(quantities))
        products_by_id = {product.id: product for product in products}

        missing_product_ids = set(quantities) - set(products_by_id)
        if missing_product_ids:
            raise ProductNotFoundInOrderError

        order_items: list[OrderItem] = []
        total = Decimal("0.00")
        for product_id, quantity in quantities.items():
            product = products_by_id[product_id]
            if not product.is_active:
                raise ProductNotAvailableError
            if quantity > product.stock:
                raise InsufficientStockError

            subtotal = product.price * quantity
            total += subtotal
            product.stock -= quantity
            order_items.append(
                OrderItem(
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=product.price,
                    subtotal=subtotal,
                )
            )

        order = Order(
            user_id=customer.id,
            status=OrderStatus.PENDING,
            total=total,
            items=order_items,
        )
        try:
            created_order = self.orders.create(order)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return created_order

    def list_customer_orders(self, customer: User, skip: int = 0, limit: int = 100) -> list[Order]:
        return self.orders.list_for_user(customer.id, skip=skip, limit=limit)

    def list_orders(
        self,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
        status: OrderStatus | None = None,
        user_id: int | None = None,
    ) -> list[Order]:
        if current_user.role == UserRole.ADMIN:
            return self.orders.list_all(skip=skip, limit=limit, status=status, user_id=user_id)
        return self.orders.list_for_user(current_user.id, skip=skip, limit=limit)

    def get_order(self, order_id: int, current_user: User) -> Order:
        order = self.orders.get_by_id_with_items(order_id)
        if order is None:
            raise OrderNotFoundError
        if current_user.role != UserRole.ADMIN and order.user_id != current_user.id:
            raise OrderNotFoundError
        return order

    def update_order_status(self, order_id: int, new_status: OrderStatus) -> Order:
        order = self.orders.get_by_id_with_items(order_id)
        if order is None:
            raise OrderNotFoundError
        if order.status == OrderStatus.CANCELLED:
            raise InvalidOrderStatusTransitionError
        if new_status == OrderStatus.CANCELLED:
            raise InvalidOrderStatusTransitionError

        updated_order = self.orders.update_status(order, new_status)
        self.db.commit()
        return updated_order

    def cancel_order(self, order_id: int, current_user: User) -> Order:
        order = self.orders.get_by_id_with_items(order_id)
        if order is None:
            raise OrderNotFoundError
        if current_user.role != UserRole.ADMIN and order.user_id != current_user.id:
            raise OrderNotFoundError
        if order.status == OrderStatus.CANCELLED:
            raise OrderAlreadyCancelledError
        if order.status == OrderStatus.DELIVERED:
            raise InvalidOrderStatusTransitionError

        try:
            for item in order.items:
                product = self.products.get_by_id(item.product_id, include_inactive=True)
                if product is not None:
                    product.stock += item.quantity
            cancelled_order = self.orders.update_status(order, OrderStatus.CANCELLED)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return cancelled_order

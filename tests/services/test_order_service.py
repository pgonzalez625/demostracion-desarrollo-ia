from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.security import hash_password
from app.models.product import Product
from app.models.user import User
from app.schemas.order import OrderCreate, OrderItemCreate
from app.services.order_service import OrderService


def create_customer(db_session: Session) -> User:
    user = User(
        name="customer",
        email="customer@example.com",
        password_hash=hash_password("StrongPass123"),
        role=UserRole.CUSTOMER,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def create_product(db_session: Session, stock: int = 5) -> Product:
    product = Product(name="Product", description=None, price="100.00", stock=stock, is_active=True)
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


def test_order_service_discounts_stock(db_session: Session) -> None:
    customer = create_customer(db_session)
    product = create_product(db_session, stock=5)

    order = OrderService(db_session).create_order(
        OrderCreate(items=[OrderItemCreate(product_id=product.id, quantity=2)]),
        customer,
    )

    db_session.refresh(product)
    assert order.total == 200
    assert product.stock == 3


def test_order_service_cancel_restores_stock(db_session: Session) -> None:
    customer = create_customer(db_session)
    product = create_product(db_session, stock=5)
    service = OrderService(db_session)
    order = service.create_order(
        OrderCreate(items=[OrderItemCreate(product_id=product.id, quantity=2)]),
        customer,
    )

    service.cancel_order(order.id, customer)

    db_session.refresh(product)
    assert product.stock == 5

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.security import create_access_token, hash_password
from app.models.user import User


def create_user(db_session: Session, email: str, role: UserRole) -> User:
    user = User(
        name=email.split("@")[0],
        email=email,
        password_hash=hash_password("StrongPass123"),
        role=role,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(subject=str(user.id), role=user.role.value)
    return {"Authorization": f"Bearer {token}"}


def test_admin_creates_product(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.post(
        "/api/v1/products",
        headers=auth_headers(admin),
        json={
            "name": "Teclado mecánico",
            "description": "Teclado compacto",
            "price": "180000.00",
            "stock": 25,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Teclado mecánico"
    assert body["price"] == "180000.00"
    assert body["stock"] == 25
    assert body["is_active"] is True


def test_customer_cannot_create_product(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.post(
        "/api/v1/products",
        headers=auth_headers(customer),
        json={"name": "Mouse", "price": "100.00", "stock": 5},
    )

    assert response.status_code == 403


def test_create_product_rejects_non_positive_price(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.post(
        "/api/v1/products",
        headers=auth_headers(admin),
        json={"name": "Mouse", "price": "0.00", "stock": 5},
    )

    assert response.status_code == 422


def test_create_product_rejects_negative_stock(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.post(
        "/api/v1/products",
        headers=auth_headers(admin),
        json={"name": "Mouse", "price": "100.00", "stock": -1},
    )

    assert response.status_code == 422

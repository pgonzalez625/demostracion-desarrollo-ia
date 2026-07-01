from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.enums import UserRole
from app.core.security import create_access_token, hash_password
from app.models.product import Product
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


def create_product(db_session: Session, name: str, is_active: bool = True) -> Product:
    product = Product(name=name, description=None, price="100.00", stock=5, is_active=is_active)
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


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


def test_list_products_returns_active_products(client: TestClient, db_session: Session) -> None:
    create_product(db_session, "Active product")
    create_product(db_session, "Inactive product", is_active=False)

    response = client.get("/api/v1/products")

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["name"] == "Active product"


def test_get_product_returns_active_product(client: TestClient, db_session: Session) -> None:
    product = create_product(db_session, "Active product")

    response = client.get(f"/api/v1/products/{product.id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Active product"


def test_get_product_returns_404_for_missing_product(client: TestClient) -> None:
    response = client.get("/api/v1/products/999")

    assert response.status_code == 404


def test_get_product_returns_404_for_inactive_product(
    client: TestClient,
    db_session: Session,
) -> None:
    product = create_product(db_session, "Inactive product", is_active=False)

    response = client.get(f"/api/v1/products/{product.id}")

    assert response.status_code == 404


def test_admin_updates_product(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    product = create_product(db_session, "Old name")

    response = client.put(
        f"/api/v1/products/{product.id}",
        headers=auth_headers(admin),
        json={
            "name": "New name",
            "description": "Updated",
            "price": "250.00",
            "stock": 10,
            "is_active": True,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "New name"
    assert body["price"] == "250.00"
    assert body["stock"] == 10


def test_admin_partially_updates_product(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    product = create_product(db_session, "Old name")

    response = client.patch(
        f"/api/v1/products/{product.id}",
        headers=auth_headers(admin),
        json={"stock": 12},
    )

    assert response.status_code == 200
    assert response.json()["stock"] == 12


def test_customer_cannot_update_product(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, "Product")

    response = client.patch(
        f"/api/v1/products/{product.id}",
        headers=auth_headers(customer),
        json={"stock": 12},
    )

    assert response.status_code == 403


def test_update_product_returns_404_for_missing_product(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.patch(
        "/api/v1/products/999",
        headers=auth_headers(admin),
        json={"stock": 12},
    )

    assert response.status_code == 404


def test_update_product_rejects_invalid_price(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    product = create_product(db_session, "Product")

    response = client.patch(
        f"/api/v1/products/{product.id}",
        headers=auth_headers(admin),
        json={"price": "0.00"},
    )

    assert response.status_code == 422


def test_update_product_rejects_invalid_stock(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    product = create_product(db_session, "Product")

    response = client.patch(
        f"/api/v1/products/{product.id}",
        headers=auth_headers(admin),
        json={"stock": -1},
    )

    assert response.status_code == 422


def test_admin_deactivates_product(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    product = create_product(db_session, "Product")

    response = client.delete(f"/api/v1/products/{product.id}", headers=auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["is_active"] is False


def test_customer_cannot_delete_product(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, "Product")

    response = client.delete(f"/api/v1/products/{product.id}", headers=auth_headers(customer))

    assert response.status_code == 403


def test_delete_product_returns_404_for_missing_product(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.delete("/api/v1/products/999", headers=auth_headers(admin))

    assert response.status_code == 404


def test_deactivated_product_cannot_be_used_in_order(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, "Product")
    client.delete(f"/api/v1/products/{product.id}", headers=auth_headers(admin))

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )

    assert response.status_code == 400

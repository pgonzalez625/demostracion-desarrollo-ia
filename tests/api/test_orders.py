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


def create_product(
    db_session: Session,
    name: str = "Product",
    stock: int = 5,
    is_active: bool = True,
) -> Product:
    product = Product(name=name, description=None, price="100.00", stock=stock, is_active=is_active)
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


def test_customer_creates_order_and_stock_is_discounted(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 2}]},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user_id"] == customer.id
    assert body["status"] == "pendiente"
    assert body["total"] == "200.00"
    assert body["items"][0]["subtotal"] == "200.00"

    db_session.refresh(product)
    assert product.stock == 3


def test_admin_cannot_create_order(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    product = create_product(db_session)

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(admin),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )

    assert response.status_code == 403


def test_create_order_rejects_empty_items(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": []},
    )

    assert response.status_code == 422


def test_create_order_rejects_inactive_product(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, is_active=False)

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )

    assert response.status_code == 400


def test_create_order_rejects_missing_product(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": 999, "quantity": 1}]},
    )

    assert response.status_code == 404


def test_create_order_rejects_insufficient_stock(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=1)

    response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 2}]},
    )

    assert response.status_code == 409
    db_session.refresh(product)
    assert product.stock == 1


def test_customer_lists_own_orders(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    other_customer = create_user(db_session, "other@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    client.post(
        "/api/v1/orders",
        headers=auth_headers(other_customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )

    response = client.get("/api/v1/orders", headers=auth_headers(customer))

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["user_id"] == customer.id


def test_customer_lists_orders_with_pagination(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    for _ in range(3):
        client.post(
            "/api/v1/orders",
            headers=auth_headers(customer),
            json={"items": [{"product_id": product.id, "quantity": 1}]},
        )

    response = client.get("/api/v1/orders?skip=1&limit=1", headers=auth_headers(customer))

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_customer_lists_empty_orders(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.get("/api/v1/orders", headers=auth_headers(customer))

    assert response.status_code == 200
    assert response.json() == []


def test_admin_lists_all_orders(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    other_customer = create_user(db_session, "other@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    for user in [customer, other_customer]:
        client.post(
            "/api/v1/orders",
            headers=auth_headers(user),
            json={"items": [{"product_id": product.id, "quantity": 1}]},
        )

    response = client.get("/api/v1/orders", headers=auth_headers(admin))

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_admin_filters_orders_by_status(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )

    response = client.get("/api/v1/orders?status=pendiente", headers=auth_headers(admin))

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_admin_filters_orders_by_user_id(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    other_customer = create_user(db_session, "other@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    for user in [customer, other_customer]:
        client.post(
            "/api/v1/orders",
            headers=auth_headers(user),
            json={"items": [{"product_id": product.id, "quantity": 1}]},
        )

    response = client.get(f"/api/v1/orders?user_id={customer.id}", headers=auth_headers(admin))

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["user_id"] == customer.id


def test_order_owner_gets_order_detail(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]

    response = client.get(f"/api/v1/orders/{order_id}", headers=auth_headers(customer))

    assert response.status_code == 200
    assert response.json()["id"] == order_id


def test_admin_gets_any_order_detail(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]

    response = client.get(f"/api/v1/orders/{order_id}", headers=auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["id"] == order_id


def test_customer_gets_404_for_other_customer_order(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    other_customer = create_user(db_session, "other@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(other_customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]

    response = client.get(f"/api/v1/orders/{order_id}", headers=auth_headers(customer))

    assert response.status_code == 404


def test_get_order_returns_404_for_missing_order(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.get("/api/v1/orders/999", headers=auth_headers(customer))

    assert response.status_code == 404


def test_admin_updates_order_status(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers(admin),
        json={"status": "confirmado"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "confirmado"


def test_customer_cannot_update_order_status(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers(customer),
        json={"status": "confirmado"},
    )

    assert response.status_code == 403


def test_update_order_status_rejects_invalid_status(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.patch(
        "/api/v1/orders/1/status",
        headers=auth_headers(admin),
        json={"status": "invalid"},
    )

    assert response.status_code == 422


def test_update_order_status_rejects_cancelled_order(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]
    client.post(f"/api/v1/orders/{order_id}/cancel", headers=auth_headers(admin))

    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers(admin),
        json={"status": "confirmado"},
    )

    assert response.status_code == 409


def test_update_order_status_rejects_cancel_delivered_order(
    client: TestClient,
    db_session: Session,
) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]
    client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers(admin),
        json={"status": "entregado"},
    )

    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers(admin),
        json={"status": "cancelado"},
    )

    assert response.status_code == 409


def test_customer_cancels_own_pending_order_and_stock_is_restored(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 2}]},
    )
    order_id = create_response.json()["id"]
    db_session.refresh(product)
    assert product.stock == 3

    response = client.post(f"/api/v1/orders/{order_id}/cancel", headers=auth_headers(customer))

    assert response.status_code == 200
    assert response.json()["status"] == "cancelado"
    db_session.refresh(product)
    assert product.stock == 5


def test_admin_cancels_order(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]

    response = client.post(f"/api/v1/orders/{order_id}/cancel", headers=auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["status"] == "cancelado"


def test_cancel_order_rejects_already_cancelled_order(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]
    client.post(f"/api/v1/orders/{order_id}/cancel", headers=auth_headers(customer))

    response = client.post(f"/api/v1/orders/{order_id}/cancel", headers=auth_headers(customer))

    assert response.status_code == 409


def test_cancel_order_rejects_delivered_order(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)
    product = create_product(db_session, stock=5)
    create_response = client.post(
        "/api/v1/orders",
        headers=auth_headers(customer),
        json={"items": [{"product_id": product.id, "quantity": 1}]},
    )
    order_id = create_response.json()["id"]
    client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=auth_headers(admin),
        json={"status": "entregado"},
    )

    response = client.post(f"/api/v1/orders/{order_id}/cancel", headers=auth_headers(customer))

    assert response.status_code == 409

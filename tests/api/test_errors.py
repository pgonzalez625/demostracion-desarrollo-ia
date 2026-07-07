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


def test_404_error_has_consistent_shape(client: TestClient) -> None:
    response = client.get("/api/v1/products/999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_403_error_has_consistent_shape(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.get("/api/v1/users", headers=auth_headers(customer))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_409_error_has_consistent_shape(client: TestClient) -> None:
    payload = {"name": "Pablo Gonzalez", "email": "pablo@example.com", "password": "StrongPass123"}
    client.post("/api/v1/auth/register", json=payload)

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"


def test_422_error_has_consistent_shape(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "", "email": "invalid", "password": "short"},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["details"]

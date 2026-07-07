from datetime import UTC, datetime, timedelta

import jwt
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums import UserRole
from app.core.security import decode_access_token, hash_password, verify_password
from app.models.user import User


def test_register_customer_creates_customer_user(client: TestClient, db_session: Session) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Pablo Gonzalez", "email": "pablo@example.com", "password": "StrongPass123"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Pablo Gonzalez"
    assert body["email"] == "pablo@example.com"
    assert body["role"] == "cliente"
    assert body["is_active"] is True
    assert "password" not in body
    assert "password_hash" not in body

    user = db_session.get(User, body["id"])
    assert user is not None
    assert user.password_hash != "StrongPass123"
    assert verify_password("StrongPass123", user.password_hash)


def test_register_customer_rejects_duplicate_email(client: TestClient) -> None:
    payload = {"name": "Pablo Gonzalez", "email": "pablo@example.com", "password": "StrongPass123"}

    first_response = client.post("/api/v1/auth/register", json=payload)
    second_response = client.post("/api/v1/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_customer_rejects_invalid_payload(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "", "email": "not-an-email", "password": "short"},
    )

    assert response.status_code == 422


def test_login_returns_bearer_token_for_active_user(client: TestClient) -> None:
    register_payload = {
        "name": "Pablo Gonzalez",
        "email": "pablo@example.com",
        "password": "StrongPass123",
    }
    client.post("/api/v1/auth/register", json=register_payload)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "pablo@example.com", "password": "StrongPass123"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]

    payload = decode_access_token(body["access_token"])
    assert payload["role"] == "cliente"
    assert payload["sub"]


def test_login_rejects_unknown_user(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": "StrongPass123"},
    )

    assert response.status_code == 401


def test_login_rejects_wrong_password(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"name": "Pablo Gonzalez", "email": "pablo@example.com", "password": "StrongPass123"},
    )

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "pablo@example.com", "password": "WrongPass123"},
    )

    assert response.status_code == 401


def test_login_rejects_inactive_user(client: TestClient, db_session: Session) -> None:
    user = User(
        name="Inactive User",
        email="inactive@example.com",
        password_hash=hash_password("StrongPass123"),
        role=UserRole.CUSTOMER,
        is_active=False,
    )
    db_session.add(user)
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "inactive@example.com", "password": "StrongPass123"},
    )

    assert response.status_code == 403


def test_auth_me_returns_current_user(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"name": "Pablo Gonzalez", "email": "pablo@example.com", "password": "StrongPass123"},
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "pablo@example.com", "password": "StrongPass123"},
    )
    token = login_response.json()["access_token"]

    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "pablo@example.com"
    assert body["role"] == "cliente"


def test_auth_me_rejects_expired_token(client: TestClient) -> None:
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": "1",
            "role": "cliente",
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
        },
        settings.secret_key,
        algorithm=settings.algorithm,
    )

    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


def test_auth_me_rejects_malformed_token(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer malformed-token"})

    assert response.status_code == 401


def test_auth_me_rejects_inactive_user(client: TestClient, db_session: Session) -> None:
    user = User(
        name="Inactive User",
        email="inactive@example.com",
        password_hash=hash_password("StrongPass123"),
        role=UserRole.CUSTOMER,
        is_active=False,
    )
    db_session.add(user)
    db_session.commit()
    token = jwt.encode(
        {
            "sub": str(user.id),
            "role": user.role.value,
            "iat": datetime.now(UTC),
            "exp": datetime.now(UTC) + timedelta(minutes=30),
        },
        settings.secret_key,
        algorithm=settings.algorithm,
    )

    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 403

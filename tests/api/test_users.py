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


def test_admin_lists_users(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.get("/api/v1/users", headers=auth_headers(admin))

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_customer_cannot_list_users(client: TestClient, db_session: Session) -> None:
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.get("/api/v1/users", headers=auth_headers(customer))

    assert response.status_code == 403


def test_admin_gets_user_by_id(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)
    customer = create_user(db_session, "customer@example.com", UserRole.CUSTOMER)

    response = client.get(f"/api/v1/users/{customer.id}", headers=auth_headers(admin))

    assert response.status_code == 200
    assert response.json()["email"] == "customer@example.com"


def test_admin_gets_404_for_missing_user(client: TestClient, db_session: Session) -> None:
    admin = create_user(db_session, "admin@example.com", UserRole.ADMIN)

    response = client.get("/api/v1/users/999", headers=auth_headers(admin))

    assert response.status_code == 404

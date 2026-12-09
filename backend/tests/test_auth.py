from datetime import datetime, timedelta, timezone

import jwt

from app.database.mongodb import db
from app.models.user import UserInDB
from app.services.security import (
    hash_password,
    JWT_SECRET_KEY,
    JWT_ALGORITHM
)

def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Test Citizen",
            "email": "test@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["full_name"] == "Test Citizen"
    assert data["email"] == "test@example.com"
    assert data["role"] == "citizen"
    assert "password_hash" not in data


def test_duplicate_email_registration(client):
    user_data = {
        "full_name": "Test Citizen",
        "email": "duplicate@example.com",
        "password": "TestPassword123"
    }

    first_response = client.post(
        "/auth/register",
        json=user_data
    )

    second_response = client.post(
        "/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_user(client):
    user_data = {
        "full_name": "Test Citizen",
        "email": "login@example.com",
        "password": "TestPassword123"
    }

    client.post("/auth/register", json=user_data)

    response = client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    user_data = {
        "full_name": "Test Citizen",
        "email": "wrongpass@example.com",
        "password": "TestPassword123"
    }

    client.post("/auth/register", json=user_data)

    response = client.post(
        "/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_get_current_user(client):
    user_data = {
        "full_name": "Test Citizen",
        "email": "currentuser@example.com",
        "password": "TestPassword123"
    }

    client.post("/auth/register", json=user_data)

    login_response = client.post(
        "/auth/login",
        json={
            "email": "currentuser@example.com",
            "password": "TestPassword123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "currentuser@example.com"
    assert response.json()["role"] == "citizen"


def test_admin_can_access_admin_check(client):
    admin = UserInDB(
        full_name="Test Admin",
        email="admin@example.com",
        password_hash=hash_password("AdminPassword123"),
        role="admin"
    )

    db["users"].insert_one(admin.model_dump())

    login_response = client.post(
        "/auth/login",
        json={
            "email": "admin@example.com",
            "password": "AdminPassword123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/admin-check",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Admin access granted"


def test_citizen_cannot_access_admin_check(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Test Citizen",
            "email": "citizen@example.com",
            "password": "TestPassword123"
        }
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "citizen@example.com",
            "password": "TestPassword123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/admin-check",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_inactive_user_cannot_login(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Inactive Citizen",
            "email": "inactive@example.com",
            "password": "TestPassword123"
        }
    )

    db["users"].update_one(
        {"email": "inactive@example.com"},
        {"$set": {"is_active": False}}
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "inactive@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 403


def test_invalid_jwt_is_rejected(client):
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401


def test_expired_jwt_is_rejected(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Expired Token User",
            "email": "expired@example.com",
            "password": "TestPassword123"
        }
    )

    user = db["users"].find_one(
        {"email": "expired@example.com"}
    )

    expired_token = jwt.encode(
        {
            "sub": str(user["_id"]),
            "exp": datetime.now(timezone.utc) - timedelta(seconds=10)
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401

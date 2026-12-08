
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

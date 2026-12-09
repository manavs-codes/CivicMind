from app.database.mongodb import db
from app.models.user import UserInDB
from app.services.security import hash_password

def register_and_login(client, email):
    user_data = {
        "full_name": "Test Citizen",
        "email": email,
        "password": "TestPassword123"
    }

    register_response = client.post(
        "/auth/register",
        json=user_data
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "TestPassword123"
        }
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def create_admin_and_login(client):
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

    return {
        "Authorization": f"Bearer {token}"
    }


def sample_complaint():
    return {
        "title": "Large pothole near college",
        "description": "There is a large pothole near the main college gate.",
        "category": "Pothole / Road Damage",
        "location": {
            "address": "Near main college gate",
            "latitude": 28.6139,
            "longitude": 77.2090
        }
    }


def test_create_complaint(client):
    headers = register_and_login(
        client, "complaint1@example.com"
    )

    response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=headers
    )

    assert response.status_code == 201

    data = response.json()

    assert data["complaint"]["title"] == "Large pothole near college"
    assert data["complaint"]["status"] == "Pending"
    assert data["complaint"]["user_id"]


def test_get_complaints(client):
    headers = register_and_login(
        client, "complaint2@example.com"
    )

    client.post(
        "/complaints",
        json=sample_complaint(),
        headers=headers
    )

    response = client.get(
        "/complaints",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["total_complaints"] == 1


def test_get_single_complaint(client):
    headers = register_and_login(
        client, "complaint3@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=headers
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.get(
        f"/complaints/{complaint_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["_id"] == complaint_id


def test_update_complaint(client):
    headers = register_and_login(
        client, "complaint4@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=headers
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.patch(
        f"/complaints/{complaint_id}",
        json={"title": "Updated pothole near college"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["complaint"]["title"] == "Updated pothole near college"


def test_soft_delete_complaint(client):
    headers = register_and_login(
        client, "complaint5@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=headers
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.delete(
        f"/complaints/{complaint_id}",
        headers=headers
    )

    assert response.status_code == 200

    get_response = client.get(
        f"/complaints/{complaint_id}",
        headers=headers
    )

    assert get_response.status_code == 404


def test_complaint_requires_authentication(client):
    response = client.get("/complaints")

    assert response.status_code == 401


def test_invalid_complaint_id(client):
    headers = register_and_login(
        client, "complaint6@example.com"
    )

    response = client.get(
        "/complaints/invalid-id",
        headers=headers
    )

    assert response.status_code == 400


def test_other_citizen_cannot_view_complaint(client):
    citizen_a = register_and_login(
        client, "owner@example.com"
    )

    citizen_b = register_and_login(
        client, "other@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen_a
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.get(
        f"/complaints/{complaint_id}",
        headers=citizen_b
    )

    assert response.status_code == 404


def test_other_citizen_cannot_update_complaint(client):
    citizen_a = register_and_login(
        client, "owner2@example.com"
    )

    citizen_b = register_and_login(
        client, "other2@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen_a
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.patch(
        f"/complaints/{complaint_id}",
        json={"title": "Unauthorized modification"},
        headers=citizen_b
    )

    assert response.status_code == 404


def test_other_citizen_cannot_delete_complaint(client):
    citizen_a = register_and_login(
        client, "owner3@example.com"
    )

    citizen_b = register_and_login(
        client, "other3@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen_a
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.delete(
        f"/complaints/{complaint_id}",
        headers=citizen_b
    )

    assert response.status_code == 404


def test_admin_can_view_all_citizens_complaints(client):
    citizen_a = register_and_login(
        client, "admin_test_a@example.com"
    )
    citizen_b = register_and_login(
        client, "admin_test_b@example.com"
    )

    client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen_a
    )

    client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen_b
    )

    admin = create_admin_and_login(client)

    response = client.get(
        "/complaints",
        headers=admin
    )

    assert response.status_code == 200
    assert response.json()["total_complaints"] == 2


def test_admin_can_view_any_citizen_complaint(client):
    citizen = register_and_login(
        client, "admin_view_test@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen
    )

    complaint_id = create_response.json()["complaint_id"]

    admin = create_admin_and_login(client)

    response = client.get(
        f"/complaints/{complaint_id}",
        headers=admin
    )

    assert response.status_code == 200
    assert response.json()["_id"] == complaint_id


def test_admin_can_update_any_citizen_complaint(client):
    citizen = register_and_login(
        client, "admin_update_test@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen
    )

    complaint_id = create_response.json()["complaint_id"]

    admin = create_admin_and_login(client)

    response = client.patch(
        f"/complaints/{complaint_id}",
        json={"title": "Admin updated complaint"},
        headers=admin
    )

    assert response.status_code == 200
    assert response.json()["complaint"]["title"] == (
        "Admin updated complaint"
    )


def test_admin_can_delete_any_citizen_complaint(client):
    citizen = register_and_login(
        client, "admin_delete_test@example.com"
    )

    create_response = client.post(
        "/complaints",
        json=sample_complaint(),
        headers=citizen
    )

    complaint_id = create_response.json()["complaint_id"]

    admin = create_admin_and_login(client)

    response = client.delete(
        f"/complaints/{complaint_id}",
        headers=admin
    )

    assert response.status_code == 200

    deleted_complaint = db["complaints"].find_one(
        {"_id": __import__("bson").ObjectId(complaint_id)}
    )

    assert deleted_complaint["is_deleted"] is True

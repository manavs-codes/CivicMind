
def get_authenticated_token(client):
    """Register a citizen and return their JWT token."""

    register_response = client.post(
        "/auth/register",
        json={
            "full_name": "AI Test Citizen",
            "email": "ai-test@example.com",
            "password": "TestPassword123"
        }
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": "ai-test@example.com",
            "password": "TestPassword123"
        }
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def test_ai_prediction_success(client, monkeypatch):
    """Authenticated citizen can predict complaint category."""

    def mock_predict_category(text):
        return {
            "predicted_category": "Pothole / Road Damage",
            "confidence": 0.85
        }

    monkeypatch.setattr(
        "app.ai.routes.predict_category",
        mock_predict_category
    )

    token = get_authenticated_token(client)

    response = client.post(
        "/ai/predict-category",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "text": "There is a large pothole on the main road."
        }
    )

    assert response.status_code == 200
    assert response.json()["predicted_category"] == "Pothole / Road Damage"
    assert response.json()["confidence"] == 0.85
    assert response.json()["requires_confirmation"] is False

def test_ai_prediction_requires_confirmation(client, monkeypatch):
    """Low-confidence predictions require citizen confirmation."""

    def mock_predict_category(text):
        return {
            "predicted_category": "Pothole / Road Damage",
            "confidence": 0.21
        }

    monkeypatch.setattr(
        "app.ai.routes.predict_category",
        mock_predict_category
    )

    token = get_authenticated_token(client)

    response = client.post(
        "/ai/predict-category",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "text": "Nali jam hone ki wajah se sadak par pani bhar gaya hai."
        }
    )

    assert response.status_code == 200
    assert response.json()["confidence"] == 0.21
    assert response.json()["requires_confirmation"] is True
    
def test_ai_prediction_requires_authentication(client):
    """Unauthenticated users cannot access AI prediction."""

    response = client.post(
        "/ai/predict-category",
        json={
            "text": "There is a large pothole on the main road."
        }
    )

    assert response.status_code == 401


def test_ai_prediction_rejects_short_text(client):
    """AI prediction rejects text shorter than 10 characters."""

    token = get_authenticated_token(client)

    response = client.post(
        "/ai/predict-category",
        headers={"Authorization": f"Bearer {token}"},
        json={"text": "Bad road"}
    )

    assert response.status_code == 422


def test_ai_prediction_rejects_extra_fields(client):
    """AI prediction rejects unexpected request fields."""

    token = get_authenticated_token(client)

    response = client.post(
        "/ai/predict-category",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "text": "There is a large pothole on the main road.",
            "category": "Streetlight"
        }
    )

    assert response.status_code == 422

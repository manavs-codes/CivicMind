
def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to CivicMind!",
        "status": "Backend is running successfully"
    }

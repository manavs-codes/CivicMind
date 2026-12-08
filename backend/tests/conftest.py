
import os
import pytest

from app.database.mongodb import db
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def verify_test_database():
    database_name = os.getenv("MONGODB_DATABASE")

    if database_name != "CivicMind_Test" or db.name != "CivicMind_Test":
        pytest.exit(
            "Safety check failed! Tests must use CivicMind_Test database.",
            returncode=1
        )

    db["users"].create_index("email", unique=True)


@pytest.fixture(autouse=True)
def clean_test_database():
    db["users"].delete_many({})
    db["complaints"].delete_many({})

    yield

    db["users"].delete_many({})
    db["complaints"].delete_many({})


@pytest.fixture
def client():
    return TestClient(app)

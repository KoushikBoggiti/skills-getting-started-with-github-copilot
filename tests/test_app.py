import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def reset_activity_state():
    """Reset shared in-memory activity data before each test."""
    for activity in activities.values():
        activity["participants"] = []
    yield
    for activity in activities.values():
        activity["participants"] = []


@pytest.fixture
def client():
    return TestClient(app)


def test_get_activities_returns_the_activity_catalog(client):
    # Arrange
    # No setup needed beyond the default app state.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    body = response.json()
    assert "Chess Club" in body
    assert body["Chess Club"]["description"]


def test_signup_adds_participant_and_prevents_duplicates(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    first_response = client.post(f"/activities/Chess Club/signup?email={email}")
    duplicate_response = client.post(f"/activities/Chess Club/signup?email={email}")

    # Assert
    assert first_response.status_code == 200
    assert first_response.json()["message"] == f"Signed up {email} for Chess Club"
    assert duplicate_response.status_code == 400
    assert "already signed up" in duplicate_response.json()["detail"].lower()


def test_unregister_removes_participant(client):
    # Arrange
    email = "student@mergington.edu"
    client.post(f"/activities/Chess Club/signup?email={email}")

    # Act
    response = client.delete(f"/activities/Chess Club/signup?email={email}")

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {email} from Chess Club"
    assert email not in activities["Chess Club"]["participants"]

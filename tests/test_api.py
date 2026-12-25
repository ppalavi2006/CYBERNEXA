from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["provider"] == "mock"


def test_upi_fraud_response():
    response = client.post(
        "/chat",
        json={
            "message": "I experienced UPI fraud. What should I do?",
            "history": []
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "1930" in data["reply"]
    assert data["model_id"] == "mock-model"
    assert len(data["sources"]) > 0


def test_consumer_complaint_response():
    response = client.post(
        "/chat",
        json={
            "message": "I purchased a defective product and need a refund.",
            "history": []
        }
    )

    assert response.status_code == 200
    assert "1915" in response.json()["reply"]


def test_sensitive_information_blocked():
    response = client.post(
        "/chat",
        json={
            "message": "My OTP is 123456",
            "history": []
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "sensitive numerical information" in data["reply"]
    assert data["sources"] == []


def test_invalid_request():
    response = client.post(
        "/chat",
        json={
            "message": "",
            "history": []
        }
    )

    assert response.status_code == 422
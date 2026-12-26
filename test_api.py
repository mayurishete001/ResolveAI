from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_short_query():
    response = client.post(
        "/query",
        json={"query": "Hi"}
    )
    assert response.status_code == 422


def test_empty_query():
    response = client.post(
        "/query",
        json={"query": ""}
    )
    assert response.status_code == 422

def test_long_query():
    response = client.post(
        "/query",
        json={"query": "A" * 501}
    )
    assert response.status_code == 422
def test_query_response_structure():
    response = client.post(
        "/query",
        json={"query": "I need help getting a refund"}
    )

    assert response.status_code == 200

    data = response.json()

    assert "customer_query" in data
    assert "resolveai_response" in data
    assert "status" in data

    assert data["status"] == "success"
    assert isinstance(data["resolveai_response"], str)    
print("API tests completed!")
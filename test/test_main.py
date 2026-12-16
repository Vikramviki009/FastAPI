from fastapi import status
from main import app
from fastapi.testclient import TestClient
client = TestClient(app)

def test_main_app():
    response = client.get("/healthy")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == { "status": "Healthy"}
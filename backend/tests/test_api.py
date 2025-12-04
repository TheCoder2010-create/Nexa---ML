
from fastapi.testclient import TestClient
from ceval.api.main import app

client = TestClient(app)

def test_read_main():
    """
    Tests that the root endpoint returns a 200 OK status code.
    """
    response = client.get("/")
    assert response.status_code == 200

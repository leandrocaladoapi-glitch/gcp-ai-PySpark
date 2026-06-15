from fastapi.testclient import TestClient
import sys
import os

# Adjust path to import main app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../apps/api')))
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_sql_suggestion_mock():
    # Because OPENAI_API_KEY isn't set, it will return the mocked response
    response = client.post("/sql-suggestion", json={"intent": "get recent users", "table_name": "users"})
    assert response.status_code == 200
    assert "SELECT" in response.json()["sql"]

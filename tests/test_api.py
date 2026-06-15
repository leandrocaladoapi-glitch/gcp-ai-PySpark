import sys
import os
from fastapi.testclient import TestClient
from unittest.mock import patch

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../apps/api"))
)
from main import app  # noqa: E402

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness_check():
    response = client.get("/ready")
    assert response.status_code == 200


@patch("app.services.llm.LLMService.ask_openai")
@patch("app.services.mcp_client.MCPClient.get_table_schema")
def test_sql_guardrails_failure(mock_schema, mock_llm):
    mock_schema.return_value = "id (STRING), name (STRING)"
    # Mocking the LLM to return a query that violates guardrails (e.g., SELECT *)
    mock_llm.return_value = "SELECT * FROM users"

    response = client.post(
        "/api/v1/sql-suggestion",
        json={"intent": "get recent users", "table_name": "users"},
    )
    assert response.status_code == 200
    res_json = response.json()
    assert "sql" in res_json
    assert res_json["guardrails_passed"] is False

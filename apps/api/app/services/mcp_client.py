import os
import httpx
import structlog

logger = structlog.get_logger(__name__)


class MCPClient:
    def __init__(self):
        # In a real environment, the MCP server URL would be injected.
        self.mcp_url = os.getenv("MCP_SERVER_URL", "http://localhost:8081/api/v1")

    def get_table_schema(self, dataset_id: str, table_id: str) -> str:
        """Fetches table schema from the MCP-compatible server."""
        try:
            url = f"{self.mcp_url}/schema/{dataset_id}/{table_id}"
            response = httpx.get(url, timeout=10.0)
            if response.status_code == 200:
                data = response.json()
                schema_str = ", ".join(
                    [f"{col['name']} ({col['type']})" for col in data.get("schema", [])]
                )
                return schema_str
            else:
                logger.warning(
                    "mcp_schema_fetch_failed",
                    status_code=response.status_code,
                    dataset=dataset_id,
                    table=table_id,
                )
                return "Schema unavailable"
        except Exception as e:
            logger.error("mcp_schema_fetch_error", error=str(e))
            return "Schema unavailable"

from fastapi import APIRouter, HTTPException
from app.schemas.requests import (
    QueryRequest,
    SQLSuggestionRequest,
    SQLSuggestionResponse,
)
from app.services.llm import LLMService
from app.services.mcp_client import MCPClient
from app.services.sql_guardrails import validate_sql
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter()
llm_service = LLMService()
mcp_client = MCPClient()


@router.post("/ask")
def ask_question(req: QueryRequest):
    """Answers general questions using OpenAI."""
    try:
        answer = llm_service.ask_openai(req.question)
        return {"answer": answer}
    except Exception as e:
        logger.error("ask_question_failed", error=str(e))
        raise HTTPException(status_code=500, detail="LLM request failed")


@router.post("/sql-suggestion", response_model=SQLSuggestionResponse)
def sql_suggestion(req: SQLSuggestionRequest):
    """Generates read-only, cost-optimized BigQuery SQL."""
    try:
        # Fetch real schema context from the MCP server
        # Assumes table_name is in "dataset.table" format
        parts = req.table_name.split(".")
        if len(parts) == 2:
            dataset_id, table_id = parts
        else:
            dataset_id, table_id = "default_dataset", req.table_name

        schema_context = mcp_client.get_table_schema(dataset_id, table_id)

        prompt = (
            f"Write a cost-optimized, read-only BigQuery SQL query for the intent: '{req.intent}' "
            f"on table `{req.table_name}`. Schema: {schema_context}. "
            f"Do NOT use SELECT *. Use partitioned columns where appropriate. Only return the raw SQL string."
        )

        sql = llm_service.ask_openai(prompt)
        # Strip markdown SQL blocks if present
        sql = sql.replace("```sql", "").replace("```", "").strip()

        is_safe = validate_sql(sql)

        if not is_safe:
            return SQLSuggestionResponse(
                sql="-- SQL rejected by guardrails (no SELECT *, no DML allowed).",
                explanation="The generated query violated safety or cost guardrails.",
                guardrails_passed=False,
            )

        return SQLSuggestionResponse(
            sql=sql, explanation="SQL generated successfully.", guardrails_passed=True
        )
    except Exception as e:
        logger.error("sql_suggestion_failed", error=str(e))
        raise HTTPException(status_code=500, detail="SQL Generation failed")

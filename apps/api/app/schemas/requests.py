from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(
        ..., description="Natural language question about the platform."
    )


class SQLSuggestionRequest(BaseModel):
    intent: str = Field(..., description="The user's intent to query.")
    table_name: str = Field(
        ..., description="Target BigQuery table (e.g., dataset.table)"
    )


class SQLSuggestionResponse(BaseModel):
    sql: str
    explanation: str
    guardrails_passed: bool

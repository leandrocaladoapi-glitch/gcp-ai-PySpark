import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import openai
from google.cloud import bigquery
from google.cloud import aiplatform

app = FastAPI(title="GCP AI Data Engineering Assistant", version="1.0.0")

# Setup Clients
project_id = os.getenv("GCP_PROJECT", "demo-project-id")
openai.api_key = os.getenv("OPENAI_API_KEY", "dummy-key")
bq_client = bigquery.Client(project=project_id) if os.getenv("GCP_PROJECT") else None

class QueryRequest(BaseModel):
    question: str

class SQLSuggestionRequest(BaseModel):
    intent: str
    table_name: str

@app.get("/health")
def health_check():
    return {"status": "healthy", "project": project_id}

@app.post("/ask")
def ask_question(req: QueryRequest):
    """Answers general questions about the data platform architecture."""
    prompt = f"You are a Senior Data Engineer assistant. The user asks: {req.question}"
    try:
        # Mocking or using actual OpenAI call
        if openai.api_key == "dummy-key":
            return {"answer": f"[Mocked response] You asked: {req.question}. (Set OPENAI_API_KEY for real response)"}

        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "system", "content": prompt}]
        )
        return {"answer": response.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/sql-suggestion")
def sql_suggestion(req: SQLSuggestionRequest):
    """Generates read-only, cost-optimized BigQuery SQL."""
    try:
        # In a real implementation, we would call the MCP server here to fetch schema metadata.
        schema_metadata = "Columns: id (STRING), event_name (STRING), created_at (TIMESTAMP)"

        prompt = (
            f"Write a cost-optimized, read-only BigQuery SQL query for the intent: '{req.intent}' "
            f"on table `{req.table_name}`. Schema: {schema_metadata}. "
            f"Do NOT use SELECT *. Use partitioned column `created_at` where appropriate."
        )

        if openai.api_key == "dummy-key":
             return {"sql": f"SELECT id, event_name FROM `{project_id}.{req.table_name}` WHERE DATE(created_at) = CURRENT_DATE() LIMIT 10;"}

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}]
        )
        return {"sql": response.choices[0].message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metadata/lineage")
def get_lineage(table_id: str):
    """Mock MCP-compatible endpoint to return lineage and metadata."""
    return {
        "table_id": table_id,
        "description": "Gold layer table populated daily by Dataform.",
        "pii_tags": ["None"],
        "upstream_dependencies": ["silver.orders", "silver.customers"]
    }

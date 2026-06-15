# AI Assistant & MCP

## Overview
The platform includes an AI Assistant built with FastAPI and the OpenAI/Vertex AI SDKs. Its purpose is to help data engineers, analysts, and business users understand the data platform.

## Endpoints
- `GET /health`: Standard health check.
- `POST /ask`: Ask a natural language question about the platform.
- `POST /sql-suggestion`: Generate BigQuery SQL based on user intent and table metadata.
- `GET /metadata/lineage`: Explains the lineage of a given table (powered by MCP).

## Model Context Protocol (MCP) Integration
The platform implements an MCP-compatible layer. Instead of the LLM hallucinating schemas, the MCP server provides the AI Assistant with up-to-date:
- BigQuery Dataset Metadata (Tables, Schemas, Descriptions).
- Dataform compiled documentation and assertion statuses.
- PII and Governance constraints.

## Safety Guardrails
- **Read-Only Context:** The AI only generates SQL. It *does not* execute SQL.
- **Governance Aware:** The AI is informed via MCP about Policy Tags, warning users if a query touches PII.

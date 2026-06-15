# Architecture Overview

This document outlines the architecture of the GCP AI Data Engineering Platform.

## Business Scenario
A fictional enterprise receives varied data: operational, sales, customer, product, support, and clickstream/web events. The platform ingests, processes, governs, and exposes this data for analytics and AI-powered querying.

## System Components

### 1. Source Layer
- **Batch Data:** CSV/JSON files (customers, products, orders) landing in GCS.
- **Streaming Data:** Web events (clicks, page views) and inventory events pushed to Pub/Sub.
- **Operational Data:** Relational data (support tickets, payments) in Cloud SQL (PostgreSQL).

### 2. Ingestion Layer
- **Cloud Storage:** Landing bucket for batch files.
- **Pub/Sub:** Topics and subscriptions for real-time events.
- **Dataflow:** Streaming pipeline consuming Pub/Sub events and writing to BigQuery (append-only).
- **Cloud Run Jobs:** Python jobs triggered by Cloud Scheduler to extract data from Cloud SQL and land it in GCS/BigQuery.

### 3. Processing Layer (Data Transformation)
- **PySpark (Dataproc Serverless):** Used for complex, heavy batch processing (e.g., matching complex customer journeys from clickstream and orders, which is hard to express in SQL and requires stateful transformation).
- **BigQuery (Dataform):** Multi-layered architecture:
  - **Bronze:** Raw data views and ingestion tables.
  - **Silver:** Cleaned, deduplicated, and typed data. Late-arriving records are handled here.
  - **Gold:** Curated, aggregated business-level tables (e.g., revenue by day, customer lifetime value).
  - **Assertions:** Built-in data quality checks (uniqueness, not null, referential integrity).

### 4. AI & Analytics Layer
- **FastAPI (Cloud Run):** Exposes an AI assistant integrating OpenAI / Vertex AI to answer business questions.
- **MCP Server:** Provides metadata (BigQuery schema, lineage, assertions) to the AI assistant.
- **Looker Studio:** Connects to BigQuery Gold tables for executive dashboards.

## Architecture Diagram (Mermaid)

```mermaid
graph TD
    %% Sources
    subgraph Sources
        S1[Batch CSV/JSON]
        S2[Streaming Web/Inventory Events]
        S3[Cloud SQL - Operational Data]
    end

    %% Ingestion
    subgraph Ingestion
        I1[Cloud Storage Landing]
        I2[Pub/Sub Topics]
        I3[Cloud Run Job / Pandas]
        I4[Dataflow Streaming]
    end

    %% Processing
    subgraph Processing
        P1[PySpark / Dataproc Serverless]
        P2[(BigQuery Bronze)]
        P3[(BigQuery Silver)]
        P4[(BigQuery Gold)]
        DF[Dataform Orchestration]
    end

    %% Analytics & AI
    subgraph Analytics_AI
        A1[FastAPI AI Assistant]
        A2[MCP Server]
        A3[Vertex AI / OpenAI]
        A4[Looker Studio]
    end

    %% Connections
    S1 --> I1
    S2 --> I2
    S3 --> I3
    I3 --> I1

    I2 --> I4
    I4 --> P2
    I1 --> P2
    I1 --> P1
    P1 --> P3

    DF -.-> P2
    DF -.-> P3
    DF -.-> P4

    P2 --> P3
    P3 --> P4

    P4 --> A4
    P4 -. metadata .-> A2
    A2 <--> A1
    A1 <--> A3
```

## Technology Stack Justification
- **Dataflow:** Ideal for exact-once, streaming ingestion from Pub/Sub to BigQuery.
- **PySpark:** Necessary for highly complex transformations and ML feature engineering that go beyond declarative SQL. Run via Dataproc Serverless for zero-ops scaling.
- **Dataform:** GCP native, integrates seamlessly with BQ for modeling layers and assertions.
- **Cloud Run:** Perfect for serverless hosting of APIs (AI Assistant) and batch jobs (Cloud SQL extraction).

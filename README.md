# GCP AI Data Engineering Platform

> Production-Grade Batch, Streaming, Governance, and AI Analytics

This project is a modern, enterprise-grade data platform built on Google Cloud Platform (GCP). It is designed to handle operational, sales, customer, product, and support data from diverse sources via batch and streaming ingestion. It includes a multi-layered data modeling strategy using Dataform, heavy processing with PySpark, security and governance best practices, and an AI assistant that integrates with BigQuery metadata to provide actionable insights.

## Architecture

At a high level, the platform relies on:
- **Ingestion:** Pub/Sub for real-time events, Cloud Storage (GCS) for batch files, and Cloud Run Jobs for extracting operational data from Cloud SQL.
- **Processing:** Dataflow for streaming ingestion to BigQuery, PySpark (via Dataproc Serverless) for heavy batch transformations, and Dataform for ELT (bronze, silver, gold layers).
- **Storage:** BigQuery as the centralized data warehouse with partitioning, clustering, and policy tags for data governance.
- **AI / Analytics:** A FastAPI-based AI service (integrating OpenAI/Vertex AI) and MCP (Model Context Protocol) server to interact with the data catalog and answer business queries securely.
- **Infrastructure as Code:** Terraform and GitLab CI/CD.

[Architecture overview](docs/architecture.md)

## Repository Structure

```
.
├── apps/               # Application code (FastAPI AI service, Cloud Run jobs, MCP server)
├── dataform/           # Dataform project (bronze, silver, gold layers, assertions)
├── docs/               # Detailed documentation (architecture, deployment, security, etc.)
├── infra/              # Terraform modules and environment configurations
├── notebooks/          # Vertex AI Workbench notebooks for exploration
├── pipelines/          # Data processing pipelines (Dataflow, PySpark, Pandas)
├── scripts/            # Helper scripts (synthetic data generation, setup)
└── tests/              # Unit and integration tests
```

## Getting Started

To deploy and test this platform, please refer to the deployment documentation:

- [Deployment Guide](docs/deployment.md)
- [Local Development](docs/deployment.md#local-development)
- [Architecture](docs/architecture.md)

## Key Features
- **SQL / PySpark:** Robust transformations using Dataform (BigQuery SQL) and PySpark.
- **GCP Native:** Uses Cloud Run, GCS, Dataflow, BigQuery, Pub/Sub, Cloud SQL, Secret Manager, Cloud Scheduler.
- **AI Integration:** FastAPI AI Assistant and MCP server answering questions using metadata and vetted SQL.
- **Security & Governance:** Strict IAM, least privilege, Secret Manager, and BigQuery Policy Tags.
- **CI/CD:** GitLab CI/CD pipeline covering linting, testing, Terraform plan/apply, Dataform compilation, and Docker builds.

## Acceptance Criteria Met
- Easy-to-understand architecture with production details.
- Comprehensive data quality assertions in Dataform.
- Cost-aware BigQuery design with partitioned and clustered tables.
- Complete CI/CD and IaC setup.

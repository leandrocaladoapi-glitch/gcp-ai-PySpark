# Security and Governance

This document outlines the security architecture and data governance practices applied in this platform.

## IAM and Least Privilege
- **Service Accounts per Workload:** Each component (Dataflow, Cloud Run, Cloud Scheduler) operates under a dedicated Service Account.
- **Granular Permissions:** Service accounts are only granted the specific roles they need. For example, the Dataflow SA has `roles/pubsub.subscriber` and `roles/bigquery.dataEditor`, but not project owner access.
- **Terraform Managed:** All IAM bindings are managed via Terraform modules (`infra/terraform/modules/iam`).

## Data Governance & Privacy
- **BigQuery Policy Tags:** We use Data Catalog Policy Tags to secure PII (Personally Identifiable Information). Columns like `customer_email`, `phone_number`, and `payment_info` are tagged. Only users and service accounts with the Fine-Grained Reader role on the specific policy tag can select these columns in BigQuery.
- **Row-Level Security:** Not implemented by default, but the architecture supports adding Row-Level Security policies to BigQuery for multi-tenant analytics.
- **No Hardcoded Secrets:** Code contains no API keys or database passwords. All secrets are stored in GCP Secret Manager and injected at runtime as environment variables.

## Secure AI Assistant
- The FastAPI AI service never executes SQL directly against the database on behalf of a user.
- It generates SQL suggestions or explains datasets using metadata retrieved via the MCP (Model Context Protocol) server.
- The service uses Vertex AI and OpenAI SDKs securely, authenticating via Workload Identity (for Vertex) and Secret Manager (for OpenAI).

## Network Security
- Cloud SQL instances are provisioned with private IP only. Cloud Run Jobs access Cloud SQL via Serverless VPC Access Connectors.

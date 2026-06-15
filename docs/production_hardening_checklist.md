# Production Hardening Checklist

This checklist outlines the steps taken or required to ensure the GCP AI Data Engineering Platform is secure, resilient, and production-ready.

## Security & Access Control
- [x] **Least Privilege IAM:** Custom Service Accounts assigned to workloads instead of using the Default Compute Engine SA.
- [x] **Secret Management:** Hardcoded credentials removed. DB passwords and API keys fetched at runtime via Secret Manager.
- [x] **BigQuery Policy Tags:** PII (Personally Identifiable Information) columns tagged and restricted using Data Catalog Policy Tags.
- [ ] **VPC Service Controls:** (Recommended) Implement VPC-SC perimeters around BQ, GCS, and Secret Manager to prevent data exfiltration.
- [ ] **Private IP Cloud SQL:** Cloud SQL configured to use Private IP only, accessed via Serverless VPC Access Connector from Cloud Run.

## Code Quality & CI/CD
- [x] **Linting & Formatting:** Python code linted via `flake8`. Terraform formatted via `terraform fmt`.
- [x] **Type Hints & Schemas:** Pydantic models used in FastAPI. Python type hints applied.
- [x] **Automated Tests:** Unit tests run in CI/CD before any deployment or Terraform plan.
- [x] **Branching Strategy:** `dev` branch deploys to dev environment automatically. `main` branch requires manual approval for prod deployment.

## Observability & Reliability
- [x] **Structured Logging:** `structlog` implemented for easily queryable JSON logs in Cloud Logging.
- [x] **Dead Letter Queues (DLQ):** Dataflow pipeline routes unparseable or invalid messages to a DLQ BigQuery table instead of stalling.
- [x] **Cloud Monitoring Alerts:** Alerts configured for Dataflow pipeline lag and Pub/Sub unacked messages.
- [x] **Idempotency:** Cloud Run extraction job and PySpark job use partition overwrites/watermarks to allow safe retries.
- [x] **Retries:** Exponential backoff added to DB connection attempts using the `tenacity` library.

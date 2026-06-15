# Runbook & Troubleshooting

## Issue: Dataflow Pipeline High Watermark Lag
- **Diagnosis:** Check `Data freshness` metric in Cloud Monitoring. If increasing, the pipeline is falling behind.
- **Action:** If using autoscaling, check if max workers is hit. Increase max workers or check for hot keys in processing.

## Issue: Dataform Pipeline Failure
- **Diagnosis:** Check Dataform execution logs. Note if it's a compilation error, SQL error, or an Assertion failure.
- **Action:** If an assertion fails (e.g., duplicate order_id), investigate the source data for duplicates. Do not force the pipeline until the root cause is resolved or late-arriving handling is adjusted.

## Issue: Cloud SQL Extraction Job Fails
- **Diagnosis:** Check Cloud Run Job logs. Look for DB connection timeouts or OOM (Out of Memory) errors.
- **Action:** If OOM, increase memory limit in Terraform and re-deploy. If timeout, verify VPC Serverless Connector health.

# Monitoring and Observability

## Cloud Monitoring
We use Google Cloud Monitoring to track the health of all platform components.

### Key Metrics Tracked
- **Dataflow:** System latency, Data freshness, Elements processed per second.
- **Pub/Sub:** Unacked message count, Oldest unacked message age.
- **Cloud Run (AI API):** Request latency, 4xx/5xx error rates.
- **BigQuery:** Slots allocated, Bytes billed (for cost tracking).

## Logging
- **Structured Logging:** All Python apps (FastAPI, Cloud Run Jobs) output JSON-formatted logs using the `logging` standard library combined with GCP structured logging.
- **Data Quality Logging:** Dataform assertions that fail are logged into a dedicated metadata table in BigQuery for alerting.

## Error Handling & Dead-Letter Queues (DLQ)
- **Dataflow:** Events that fail schema validation in Dataflow are routed to a GCS bucket or a Pub/Sub DLQ topic, ensuring the pipeline does not stall on poison pill messages.
- **Cloud Run Jobs:** Failed job executions emit logs with severity `ERROR`, triggering Cloud Monitoring alerts.

## Alerting Examples
- Alert when `pubsub.googleapis.com/subscription/oldest_unacked_message_age` > 10 minutes.
- Alert when `run.googleapis.com/request_latencies` (99th percentile) > 2 seconds.
- Alert when Dataform scheduled pipeline fails.

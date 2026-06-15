# Cost Optimization Strategies

## BigQuery
- **Partitioning & Clustering:** All Silver and Gold tables are partitioned by date. This severely limits the bytes scanned for time-series queries. Tables are clustered by frequently filtered columns.
- **Avoiding SELECT *:** Documentation and AI SQL suggestions actively discourage `SELECT *`.
- **Incremental Models:** Dataform uses incremental models where possible, preventing full table scans on historical data every day.
- **Expiration:** Temporary bronze tables have a table expiration set to 30 days.

## Dataflow
- **Streaming Costs:** Dataflow streaming pipelines use Streaming Engine to offload state and lower worker counts.

## Compute
- **Serverless First:** We use Cloud Run and Dataproc Serverless. We only pay when code is executing, avoiding idle VM costs.

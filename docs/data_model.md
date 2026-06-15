# Data Model

The data model is structured into three layers in BigQuery, managed by Dataform.

## Bronze Layer (Raw)
- **Purpose:** 1:1 reflection of source systems. History is maintained.
- **Tables:** `bronze.customers_raw`, `bronze.orders_raw`, `bronze.web_events_raw`.
- **Strategy:** Append-only or full overwrite depending on source.

## Silver Layer (Cleaned & Conformed)
- **Purpose:** Deduplicated, type-casted, and standardized data.
- **Tables:** `silver.customers`, `silver.orders`, `silver.web_events`.
- **Strategy:** Incremental models using `MERGE`. Late-arriving events are upserted.
- **Optimization:** Partitioned by ingest/event date.

## Gold Layer (Analytics)
- **Purpose:** Business-level aggregations and ready-to-query metrics.
- **Tables:** `gold.daily_revenue`, `gold.customer_lifetime_value`, `gold.conversion_funnel`.
- **Strategy:** Scheduled full refresh or incremental based on performance needs. Clustered by high-cardinality filtering dimensions (e.g., `product_category`, `customer_id`).

## Data Quality Assertions
Dataform runs assertions after every pipeline run:
- Uniqueness of `order_id` in `silver.orders`.
- `customer_id` in `silver.orders` must exist in `silver.customers` (Referential Integrity).
- Non-null checks on critical fields.

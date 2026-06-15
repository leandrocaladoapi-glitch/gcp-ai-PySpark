# Analytics and Looker Studio Integration

This document outlines how the Gold layer of the data platform connects to Looker Studio for executive and operational analytics.

## Pre-requisites
1. The user creating the Looker Studio report must have the `BigQuery Data Viewer` and `BigQuery Job User` roles.
2. If querying PII data, the user must have the appropriate `Fine-Grained Reader` role on the Policy Tags.

## Connecting Looker Studio to BigQuery

1. Open Looker Studio (lookerstudio.google.com).
2. Click **Create** -> **Data Source**.
3. Select the **BigQuery** connector.
4. Authorize Looker Studio to access your GCP Project.
5. Under "My Projects", navigate to your project `YOUR_GCP_PROJECT_ID`.
6. Select the `gold` dataset.
7. Select the desired table, for example, `daily_revenue` or `customer_lifetime_value`.
8. Click **Connect**.

## Recommended Dashboard Setup

### 1. Daily Revenue Dashboard
- **Data Source:** `gold.daily_revenue`
- **Time Series Chart:** Metric = `total_revenue`, Dimension = `order_date`.
- **Scorecards:** `total_revenue`, `total_orders`, `unique_customers` (Aggregated by sum).

### 2. Customer Lifetime Value Dashboard
- **Data Source:** `gold.customer_lifetime_value`
- **Table:** Dimensions = `first_name`, `last_name`. Metrics = `total_orders_lifetime`, `lifetime_value`. Sort by `lifetime_value` descending.

## Performance Considerations
Because the `gold` tables are heavily aggregated, partitioned, and clustered by Dataform, queries from Looker Studio will be extremely fast and low-cost. We explicitly discourage connecting Looker Studio directly to the `bronze` or `silver` layers to maintain cost control.

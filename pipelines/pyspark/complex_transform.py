"""
PySpark Batch Job
Designed to run on Dataproc Serverless.
Scenario: Heavy batch processing to build a complex 'customer_journey' table
by joining massive web_events with historical orders and applying stateful/windowed
logic that is too complex or costly for declarative SQL in BigQuery.
"""
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lag, lead, sum as _sum, when, window, expr
from pyspark.sql.window import Window

def main(project_id, bq_dataset, temp_bucket):
    spark = SparkSession.builder \
        .appName("CustomerJourneyTransformation") \
        .getOrCreate()

    spark.conf.set("viewsEnabled", "true")
    spark.conf.set("temporaryGcsBucket", temp_bucket)

    print("Reading Web Events from BigQuery...")
    events_df = spark.read.format("bigquery") \
        .option("table", f"{project_id}.{bq_dataset}.silver_web_events") \
        .load()

    print("Reading Orders from BigQuery...")
    orders_df = spark.read.format("bigquery") \
        .option("table", f"{project_id}.{bq_dataset}.silver_orders") \
        .load()

    # Complex Transformation: Sessionization and Attribution
    # (Simulated complex logic hard to do in SQL)

    # 1. Sessionize events (30 min inactivity)
    window_spec = Window.partitionBy("customer_id").orderBy("event_timestamp")

    events_with_lag = events_df.withColumn("prev_timestamp", lag("event_timestamp").over(window_spec))

    # Identify new sessions (if diff > 30 mins)
    session_logic = events_with_lag.withColumn(
        "is_new_session",
        when(col("prev_timestamp").isNull(), 1)
        .when((col("event_timestamp").cast("long") - col("prev_timestamp").cast("long")) > 1800, 1)
        .otherwise(0)
    )

    window_session = Window.partitionBy("customer_id").orderBy("event_timestamp").rowsBetween(Window.unboundedPreceding, Window.currentRow)

    sessionized = session_logic.withColumn("session_id", _sum("is_new_session").over(window_session))

    # 2. Join with Orders to flag sessions that resulted in a purchase
    journey_df = sessionized.join(
        orders_df,
        (sessionized.customer_id == orders_df.customer_id) &
        (sessionized.event_timestamp <= orders_df.order_timestamp) &
        (sessionized.event_timestamp >= expr("orders_df.order_timestamp - INTERVAL 1 DAY")), # within 24h before order
        "left_outer"
    ).select(
        sessionized.customer_id,
        sessionized.session_id,
        sessionized.event_name,
        orders_df.order_id,
        orders_df.total_amount
    ).fillna({"order_id": "none", "total_amount": 0.0})

    # Write results back to BigQuery Gold layer
    print("Writing results to BigQuery...")
    journey_df.write.format("bigquery") \
        .option("table", f"{project_id}.gold.customer_journey_attribution") \
        .mode("append") \
        .save()

    print("PySpark Job Completed Successfully.")
    spark.stop()

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: complex_transform.py <project_id> <dataset> <temp_bucket>")
        sys.exit(1)

    proj_id = sys.argv[1]
    dataset = sys.argv[2]
    tmp_bkt = sys.argv[3]

    main(proj_id, dataset, tmp_bkt)

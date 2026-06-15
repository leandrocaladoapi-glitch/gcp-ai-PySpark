"""
PySpark Batch Job designed for Dataproc Serverless.
Scenario: Building a complex 'customer_journey_attribution' table.
"""

import argparse
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lag, sum as _sum, when, expr, to_date, lit
from pyspark.sql.window import Window


def main(project_id, bq_dataset, temp_bucket, run_date, write_mode):
    spark = SparkSession.builder.appName("CustomerJourneyTransformation").getOrCreate()

    spark.conf.set("viewsEnabled", "true")
    spark.conf.set("temporaryGcsBucket", temp_bucket)
    spark.conf.set("spark.sql.session.timeZone", "UTC")

    print(f"Executing for run_date: {run_date}")

    # Read events, filtering for the specific run_date and previous day to handle boundary sessions
    events_df = (
        spark.read.format("bigquery")
        .option("table", f"{project_id}.{bq_dataset}.web_events")
        .option(
            "filter",
            f"DATE(event_timestamp) BETWEEN DATE_SUB('{run_date}', INTERVAL 1 DAY) AND '{run_date}'",
        )
        .load()
    )

    # Read orders
    orders_df = (
        spark.read.format("bigquery")
        .option("table", f"{project_id}.{bq_dataset}.orders")
        .option("filter", f"DATE(order_timestamp) = '{run_date}'")
        .load()
    )

    if events_df.isEmpty() or orders_df.isEmpty():
        print("No events or orders for the given date. Exiting cleanly.")
        spark.stop()
        return

    # Sessionize events (30 min inactivity)
    window_spec = Window.partitionBy("customer_id").orderBy("event_timestamp")

    events_with_lag = events_df.withColumn(
        "prev_timestamp", lag("event_timestamp").over(window_spec)
    )

    # Identify new sessions
    session_logic = events_with_lag.withColumn(
        "is_new_session",
        when(col("prev_timestamp").isNull(), 1)
        .when(
            (col("event_timestamp").cast("long") - col("prev_timestamp").cast("long"))
            > 1800,
            1,
        )
        .otherwise(0),
    )

    window_session = (
        Window.partitionBy("customer_id")
        .orderBy("event_timestamp")
        .rowsBetween(Window.unboundedPreceding, Window.currentRow)
    )

    sessionized = session_logic.withColumn(
        "session_id_num", _sum("is_new_session").over(window_session)
    )

    # Make session ID globally unique deterministically
    sessionized = sessionized.withColumn(
        "session_id", expr("concat(customer_id, '_', cast(session_id_num as string))")
    )

    # Join with Orders to flag sessions that resulted in a purchase within 24h
    # Note: Alias dataframes to avoid ambiguous columns
    events_alias = sessionized.alias("e")
    orders_alias = orders_df.alias("o")

    journey_df = (
        events_alias.join(
            orders_alias,
            (col("e.customer_id") == col("o.customer_id"))
            & (col("e.event_timestamp") <= col("o.order_timestamp"))
            & (col("e.event_timestamp") >= expr("o.order_timestamp - INTERVAL 1 DAY")),
            "left_outer",
        )
        .select(
            col("e.customer_id"),
            col("e.session_id"),
            col("e.event_name"),
            col("e.event_timestamp"),
            col("o.order_id"),
            col("o.total_amount"),
        )
        .fillna({"order_id": "none", "total_amount": 0.0})
    )

    # Add partition column explicitly
    journey_df = journey_df.withColumn("partition_date", to_date(lit(run_date)))

    # Idempotent write: overwrite specific partition
    print(f"Writing results idempotently to partition {run_date}...")
    journey_df.write.format("bigquery").option(
        "table", f"{project_id}.gold.customer_journey_attribution"
    ).option("partitionField", "partition_date").option("partitionType", "DAY").mode(
        "overwrite"
    ).save()

    print("PySpark Job Completed Successfully.")
    spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project_id", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--temp_bucket", required=True)
    parser.add_argument("--run_date", required=True, help="Format YYYY-MM-DD")
    parser.add_argument(
        "--write_mode", default="overwrite", help="Write mode for saving results"
    )

    args = parser.parse_args()
    main(
        args.project_id, args.dataset, args.temp_bucket, args.run_date, args.write_mode
    )

"""
Utility script to load CSV files from GCS to BigQuery using Pandas.
Typically run as a Cloud Run Job triggered by a Cloud Storage notification or Scheduler.
"""
import os
import pandas as pd
from google.cloud import bigquery
from google.cloud import storage
import logging

logging.basicConfig(level=logging.INFO)

def load_csv_to_bq(bucket_name, file_name, dataset_table, project_id):
    client = bigquery.Client(project=project_id)

    uri = f"gs://{bucket_name}/{file_name}"
    logging.info(f"Reading data from {uri}")

    # Read using pandas (suitable for moderate sized data. For huge data, use BQ Load Jobs natively)
    df = pd.read_csv(uri)

    # Basic cleansing before load
    df.columns = [c.lower().replace(' ', '_') for c in df.columns]

    # Ensure datatypes
    # df['created_at'] = pd.to_datetime(df['created_at'])

    logging.info(f"Loading {len(df)} rows to {dataset_table}")

    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_APPEND",
        # Auto-detect schema or specify if strict
        autodetect=True,
    )

    job = client.load_table_from_dataframe(
        df, dataset_table, job_config=job_config
    )
    job.result()  # Wait for the job to complete

    logging.info(f"Loaded successfully to {dataset_table}.")

if __name__ == "__main__":
    proj_id = os.getenv("GCP_PROJECT", "demo-project-id")
    bucket = os.getenv("BUCKET_NAME")
    file = os.getenv("FILE_NAME")
    table = os.getenv("BQ_TABLE")

    if bucket and file and table:
        load_csv_to_bq(bucket, file, table, proj_id)
    else:
        logging.error("Missing required environment variables (BUCKET_NAME, FILE_NAME, BQ_TABLE).")

import os
import pandas as pd
from sqlalchemy import create_engine
from google.cloud import storage
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)

def main():
    project_id = os.getenv("GCP_PROJECT", "demo-project-id")
    bucket_name = f"{project_id}-landing-zone"

    # Cloud SQL Connection details
    db_user = os.getenv("DB_USER", "op_user")
    # Using Secret Manager injected as env var by Cloud Run Jobs
    db_pass = os.getenv("DB_PASS")
    db_host = os.getenv("DB_HOST", "127.0.0.1")
    db_name = os.getenv("DB_NAME", "operational")

    if not db_pass:
        logging.error("DB_PASS environment variable is missing!")
        return

    logging.info("Connecting to Cloud SQL...")
    try:
        engine = create_engine(f"postgresql://{db_user}:{db_pass}@{db_host}:5432/{db_name}")

        # We assume there is a 'payments' table
        query = "SELECT * FROM payments WHERE date >= CURRENT_DATE - INTERVAL '1 day'"
        df = pd.read_sql(query, engine)

        logging.info(f"Extracted {len(df)} rows from payments table.")

        # Save locally as CSV
        filename = f"payments_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
        df.to_csv(filename, index=False)

        # Upload to GCS
        logging.info(f"Uploading to gs://{bucket_name}/payments/{filename}")
        client = storage.Client(project=project_id)
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(f"payments/{filename}")
        blob.upload_from_filename(filename)

        logging.info("Extraction complete.")

    except Exception as e:
        logging.error(f"Failed to extract and upload data: {e}")
        # In a real environment, raise or alert via Cloud Monitoring
        # raise e

if __name__ == "__main__":
    main()

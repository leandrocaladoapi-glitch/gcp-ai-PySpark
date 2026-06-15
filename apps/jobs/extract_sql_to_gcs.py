import os
import urllib.parse
import pandas as pd
from sqlalchemy import create_engine, text
from google.cloud import bigquery
from datetime import datetime, timedelta
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger(__name__)


class IncrementalExtractor:
    def __init__(self):
        self.project_id = os.getenv("GCP_PROJECT", "demo-project-id")
        self.bucket_name = f"{self.project_id}-landing-zone"
        self.db_user = os.getenv("DB_USER", "op_user")
        self.db_pass = os.getenv("DB_PASS")
        self.db_host = os.getenv("DB_HOST", "127.0.0.1")
        self.db_name = os.getenv("DB_NAME", "operational")

        if not self.db_pass:
            raise ValueError(
                "DB_PASS environment variable is missing (Should be injected via Secret Manager)."
            )

        encoded_pass = urllib.parse.quote_plus(self.db_pass)
        self.engine = create_engine(
            f"postgresql://{self.db_user}:{encoded_pass}@{self.db_host}:5432/{self.db_name}"
        )
        # Load Storage
        from google.cloud import storage

        self.storage_client = storage.Client(project=self.project_id)
        self.bq_client = bigquery.Client(project=self.project_id)

    def get_last_extraction_watermark(self, table_name: str) -> datetime:
        """
        Fetches the max extraction date from a metadata table in BigQuery to make the job idempotent and incremental.
        """
        query = f"""
            SELECT MAX(watermark) as last_watermark
            FROM `{self.project_id}.metadata.pipeline_runs`
            WHERE source_table = '{table_name}' AND status = 'SUCCESS'
        """
        try:
            results = self.bq_client.query(query).result()
            for row in results:
                if row.last_watermark:
                    return row.last_watermark
        except Exception as e:
            logger.warning(
                "Could not fetch watermark, defaulting to 1 day ago.", error=str(e)
            )

        return datetime.utcnow() - timedelta(days=1)

    def record_pipeline_run(
        self, table_name: str, watermark: datetime, rows_extracted: int, status: str
    ):
        """Records pipeline execution in BQ metadata table."""
        try:
            table_id = f"{self.project_id}.metadata.pipeline_runs"
            rows_to_insert = [
                {
                    "source_table": table_name,
                    "watermark": watermark.isoformat(),
                    "rows_extracted": rows_extracted,
                    "status": status,
                    "execution_timestamp": datetime.utcnow().isoformat(),
                }
            ]
            errors = self.bq_client.insert_rows_json(table_id, rows_to_insert)
            if errors:
                logger.error("bq_metadata_insert_failed", errors=errors)
            else:
                logger.info(
                    "recorded_pipeline_run",
                    table=table_name,
                    watermark=watermark.isoformat(),
                    rows=rows_extracted,
                    status=status,
                )
        except Exception as e:
            logger.error("bq_metadata_insert_error", error=str(e))

    @retry(
        stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    def extract_and_upload(self, table_name: str):
        watermark = self.get_last_extraction_watermark(table_name)
        logger.info(
            "starting_extraction", table=table_name, watermark=watermark.isoformat()
        )

        # Explicit columns, avoiding SELECT *
        # Assuming payments table schema: id, customer_id, amount, status, created_at, updated_at
        query = text(f"""
            SELECT id, customer_id, amount, status, created_at, updated_at
            FROM {table_name}
            WHERE updated_at >= :watermark
        """)

        try:
            with self.engine.connect() as conn:
                df = pd.read_sql(query, conn, params={"watermark": watermark})

            rows_extracted = len(df)
            logger.info("extraction_complete", rows=rows_extracted)

            if rows_extracted == 0:
                self.record_pipeline_run(table_name, watermark, 0, "SUCCESS")
                return

            # Predictable partitioned path
            partition_date = datetime.utcnow().strftime("%Y-%m-%d")
            filename = f"{table_name}_extract.parquet"
            gcs_path = f"{table_name}/dt={partition_date}/{filename}"

            # Save locally as Parquet for better compression and schema preservation
            local_file = f"/tmp/{filename}"
            df.to_parquet(local_file, index=False)

            # Upload to GCS
            bucket = self.storage_client.bucket(self.bucket_name)
            blob = bucket.blob(gcs_path)
            blob.upload_from_filename(local_file)

            logger.info(
                "upload_to_gcs_complete", gcs_path=f"gs://{self.bucket_name}/{gcs_path}"
            )

            new_watermark = df["updated_at"].max()
            self.record_pipeline_run(
                table_name, new_watermark, rows_extracted, "SUCCESS"
            )

        except Exception as e:
            logger.error("extraction_failed", error=str(e))
            self.record_pipeline_run(table_name, watermark, 0, "FAILED")
            raise


if __name__ == "__main__":
    try:
        extractor = IncrementalExtractor()
        extractor.extract_and_upload("payments")
    except Exception as e:
        logger.critical("job_fatal_error", error=str(e))
        exit(1)

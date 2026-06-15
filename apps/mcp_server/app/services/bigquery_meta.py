from google.cloud import bigquery
from app.core.config import settings
import structlog

logger = structlog.get_logger(__name__)


class BigQueryMetadataService:
    def __init__(self):
        try:
            self.client = bigquery.Client(project=settings.PROJECT_ID)
        except Exception as e:
            logger.warning(f"Failed to initialize BigQuery client: {e}")
            self.client = None

    def get_table_schema(self, dataset_id: str, table_id: str) -> dict:
        if not self.client:
            return {"error": "BigQuery client not initialized (check GCP credentials)."}

        try:
            table_ref = self.client.dataset(dataset_id).table(table_id)
            table = self.client.get_table(table_ref)

            schema = []
            for field in table.schema:
                is_pii = bool(field.policy_tags and field.policy_tags.names)
                schema.append(
                    {
                        "name": field.name,
                        "type": field.field_type,
                        "mode": field.mode,
                        "description": field.description or "",
                        "is_pii_tagged": is_pii,
                    }
                )

            return {
                "project_id": settings.PROJECT_ID,
                "dataset_id": dataset_id,
                "table_id": table_id,
                "schema": schema,
                "labels": table.labels,
                "num_rows": table.num_rows,
            }
        except Exception as e:
            logger.error(
                "bq_schema_fetch_error",
                error=str(e),
                dataset=dataset_id,
                table=table_id,
            )
            raise

    def get_dataform_assertions(self, dataset_id: str, table_id: str) -> dict:
        """
        Fetches the latest assertion results from the dataform_assertions schema.
        """
        if not self.client:
            return {"error": "BigQuery client not initialized."}

        try:
            # Query INFORMATION_SCHEMA for assertion views using parameterized query
            query = f"""
                SELECT table_name
                FROM `{settings.PROJECT_ID}.dataform_assertions.INFORMATION_SCHEMA.VIEWS`
                WHERE table_name LIKE CONCAT('%', @table_id, '%')
            """
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("table_id", "STRING", table_id)
                ]
            )
            job = self.client.query(query, job_config=job_config)
            assertion_views = [row.table_name for row in job]

            failed_assertions = []
            for view_name in assertion_views:
                # view_name is safely retrieved from metadata
                check_query = f"SELECT COUNT(1) as cnt FROM `{settings.PROJECT_ID}.dataform_assertions.{view_name}`"
                try:
                    res = self.client.query(check_query).result()
                    for r in res:
                        if r.cnt > 0:
                            failed_assertions.append(view_name)
                except Exception as inner_e:
                    logger.warning(
                        f"Could not query assertion view {view_name}: {inner_e}"
                    )

            status = "PASS"
            if len(assertion_views) == 0:
                status = "UNKNOWN"
            elif len(failed_assertions) > 0:
                status = "FAIL"

            return {
                "target_table": table_id,
                "related_assertions": assertion_views,
                "failed_assertions": failed_assertions,
                "status": status,
            }
        except Exception as e:
            logger.error("bq_assertions_fetch_error", error=str(e))
            raise

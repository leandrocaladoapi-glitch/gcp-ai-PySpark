from fastapi import APIRouter, HTTPException
from app.services.bigquery_meta import BigQueryMetadataService
import structlog

logger = structlog.get_logger(__name__)
router = APIRouter()
bq_service = BigQueryMetadataService()


@router.get("/schema/{dataset_id}/{table_id}")
def get_schema(dataset_id: str, table_id: str):
    try:
        return bq_service.get_table_schema(dataset_id, table_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Table schema not found: {e}")


@router.get("/dataform/assertions/{dataset_id}/{table_id}")
def get_assertions(dataset_id: str, table_id: str):
    try:
        return bq_service.get_dataform_assertions(dataset_id, table_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch assertions: {e}")

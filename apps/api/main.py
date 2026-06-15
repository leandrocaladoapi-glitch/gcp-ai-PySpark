from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging
from app.routers import health, assistant

setup_logging()

app = FastAPI(
    title="GCP AI Data Engineering Assistant",
    version=settings.APP_VERSION,
    description="API for querying data catalog and generating BQ SQL",
)

app.include_router(health.router, tags=["System"])
app.include_router(assistant.router, prefix="/api/v1", tags=["AI Assistant"])

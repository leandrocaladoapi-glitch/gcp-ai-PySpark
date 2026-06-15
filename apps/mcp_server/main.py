from fastapi import FastAPI
from app.routers import metadata
from app.core.config import settings

app = FastAPI(
    title="BQ MCP Server",
    version=settings.APP_VERSION,
    description="Model Context Protocol server for exposing BQ metadata to LLMs securely.",
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(metadata.router, prefix="/api/v1")

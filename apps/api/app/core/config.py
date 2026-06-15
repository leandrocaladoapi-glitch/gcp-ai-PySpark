import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_ID: str = os.getenv("GCP_PROJECT", "demo-project-id")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    VERTEX_REGION: str = os.getenv("VERTEX_REGION", "us-central1")
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "dev")

    class Config:
        env_file = ".env"


settings = Settings()

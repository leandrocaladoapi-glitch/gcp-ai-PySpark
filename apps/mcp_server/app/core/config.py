import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_ID: str = os.getenv("GCP_PROJECT", "demo-project-id")
    REGION: str = os.getenv("GCP_REGION", "us-central1")
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"


settings = Settings()

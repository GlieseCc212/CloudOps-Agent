"""Stage 1 FastAPI entry point for the demo-grade architecture."""

from fastapi import FastAPI
from pydantic import BaseModel

from cloudops.config import Settings
from cloudops.logging_config import configure_logging

settings = Settings()
configure_logging(settings.log_level)
app = FastAPI(title=settings.app_name, version="0.2.0-stage1")


class HealthResponse(BaseModel):
    status: str
    environment: str
    deployment_mode: str


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", environment=settings.environment, deployment_mode="plan-only")

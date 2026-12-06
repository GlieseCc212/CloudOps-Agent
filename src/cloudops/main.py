"""FastAPI entry point for the CloudOps-Agent workflow API."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from cloudops.logging_config import configure_logging
from cloudops.router import (
    ApiHealthResponse,
    build_health_response,
    create_run,
    router as workflow_router,
    settings,
)
from cloudops.schemas.workflow import CreateRunRequest, RunResponse

configure_logging(settings.log_level)
app = FastAPI(title=settings.app_name, version="0.3.0")
app.include_router(workflow_router)


@app.get("/health", response_model=ApiHealthResponse, tags=["system"])
def health() -> ApiHealthResponse:
    return build_health_response()


@app.post("/api/analyze", response_model=RunResponse, tags=["runs"])
def analyze_alias(payload: CreateRunRequest) -> RunResponse:
    return create_run(payload)


_ui_dist = Path(__file__).resolve().parents[2] / "ui" / "dist"
if _ui_dist.is_dir():
    _assets = _ui_dist / "assets"
    if _assets.is_dir():
        app.mount("/assets", StaticFiles(directory=_assets), name="ui-assets")

    @app.get("/", include_in_schema=False)
    def serve_ui() -> FileResponse:
        return FileResponse(_ui_dist / "index.html")

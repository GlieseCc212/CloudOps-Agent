"""FastAPI application entry point."""

import logging
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Ensure src/ is importable even when uvicorn app.main:app is launched without PYTHONPATH=src.
_src_dir = str(Path(__file__).resolve().parents[1] / "src")
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.agents.terraform_agent import TerraformAgent
from app.models.infrastructure import AnalysisResult, TerraformArtifact
from app.orchestrator.workflow import PlanningWorkflow
from app.schemas.analysis import AnalyzeRequest
from app.schemas.health import HealthResponse
from app.services.analysis_store import AnalysisStore
from cloudops.router import router as cloudops_workflow_router


settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="Safe, intent-based cloud infrastructure planning platform.",
)
static_dir = Path(__file__).parent / "static"
generated_dir = Path("generated_terraform")
workflow = PlanningWorkflow()
analysis_store = AnalysisStore()
terraform_agent = TerraformAgent(generated_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")
app.mount("/generated", StaticFiles(directory=generated_dir, check_dir=False), name="generated")
app.include_router(cloudops_workflow_router)


@app.get("/", include_in_schema=False)
def frontend() -> FileResponse:
    """Serve the self-contained V1 demonstration interface."""

    return FileResponse(static_dir / "index.html")


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health_check() -> HealthResponse:
    """Report whether this API process is accepting requests.

    This endpoint deliberately does not assert cloud, LLM, database, or Terraform
    availability; those integrations do not exist in Phase 0.
    """

    logger.info("Health check requested")
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        environment=settings.app_env,
    )


@app.post("/api/analyze", response_model=AnalysisResult, tags=["planning"])
def analyze_infrastructure(payload: AnalyzeRequest) -> AnalysisResult:
    """Run the non-destructive V1 planning workflow."""

    try:
        result = workflow.run(payload.request)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    analysis_store.save(result)
    logger.info("Completed prototype analysis %s", result.analysis_id)
    return result


@app.post("/api/analyses/{analysis_id}/approve", response_model=TerraformArtifact, tags=["approval"])
def approve_architecture(analysis_id: str) -> TerraformArtifact:
    """Approve a recommendation and generate review-only Terraform artifacts."""

    result = analysis_store.get(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found. Run a new analysis first.")
    try:
        artifact = terraform_agent.generate(result)
    except OSError as error:
        logger.exception("Terraform artifact generation failed for %s", analysis_id)
        raise HTTPException(status_code=500, detail="Terraform generation failed. Try again.") from error
    logger.info("Generated review-only Terraform for analysis %s", analysis_id)
    return artifact

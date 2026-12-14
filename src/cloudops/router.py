"""Shared FastAPI router for the CloudOps-Agent multi-stage workflow API."""

from __future__ import annotations

import json
import queue
import shutil
import threading
from typing import Any, Callable

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse, Response, StreamingResponse
from pydantic import BaseModel

from cloudops.config import Settings
from cloudops.orchestrator.engine import WorkflowEngine
from cloudops.schemas.workflow import (
    AbortRequest,
    ChatRequest,
    ClarifyRequest,
    CreateRunRequest,
    LiveHealthModel,
    ModifyAppRequest,
    ModifyRequest,
    PreferencesModel,
    RunResponse,
    RunSummary,
    ScenarioInfo,
    SelectStackRequest,
)

settings = Settings()
engine = WorkflowEngine(settings)

router = APIRouter(prefix="/api")


def set_engine(new_engine: WorkflowEngine, new_settings: Settings | None = None) -> None:
    """Replace the active workflow engine (used by automated tests)."""
    global engine, settings
    engine = new_engine
    if new_settings is not None:
        settings = new_settings


class ApiHealthResponse(BaseModel):
    status: str
    environment: str
    deployment_mode: str
    allow_real_deploy: bool
    terraform_available: bool
    gemini_configured: bool


def build_health_response() -> ApiHealthResponse:
    key = (settings.gemini_api_key or "").strip()
    return ApiHealthResponse(
        status="ok",
        environment=settings.environment,
        deployment_mode="live-enabled" if settings.allow_real_deploy else "plan-only",
        allow_real_deploy=settings.allow_real_deploy,
        terraform_available=shutil.which("terraform") is not None,
        gemini_configured=bool(key and key != "replace-with-a-local-key"),
    )


@router.get("/health", response_model=ApiHealthResponse, tags=["system"])
def api_health() -> ApiHealthResponse:
    return build_health_response()


@router.get("/scenarios", response_model=list[ScenarioInfo], tags=["scenarios"])
def list_scenarios() -> list[ScenarioInfo]:
    return engine.list_scenarios()


@router.get("/preferences", response_model=PreferencesModel, tags=["preferences"])
def get_preferences() -> PreferencesModel:
    return engine.get_preferences()


@router.put("/preferences", response_model=PreferencesModel, tags=["preferences"])
def update_preferences(payload: PreferencesModel) -> PreferencesModel:
    return engine.update_preferences(payload)


@router.get("/runs", response_model=list[RunSummary], tags=["runs"])
def list_runs() -> list[RunSummary]:
    return engine.list_runs()


@router.post("/runs", response_model=RunResponse, tags=["runs"])
def create_run(payload: CreateRunRequest) -> RunResponse:
    try:
        return engine.create_run(
            request=payload.request,
            scenario_id=payload.scenario_id,
            environment=payload.environment,
            budget_override=payload.budget_override,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/runs/{run_id}", response_model=RunResponse, tags=["runs"])
def get_run(run_id: str) -> RunResponse:
    try:
        return engine.get_run(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc


@router.post("/runs/{run_id}/clarify", response_model=RunResponse, tags=["runs"])
def clarify_run(run_id: str, payload: ClarifyRequest) -> RunResponse:
    try:
        return engine.clarify_run(run_id, payload.answers, payload.reply)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/runs/{run_id}/modify", response_model=RunResponse, tags=["runs"])
def modify_run(run_id: str, payload: ModifyRequest) -> RunResponse:
    try:
        return engine.modify_run(run_id, payload.instruction)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/runs/{run_id}/chat", response_model=RunResponse, tags=["runs"])
def chat_run(run_id: str, payload: ChatRequest) -> RunResponse:
    try:
        return engine.chat_run(run_id, payload.message)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/runs/{run_id}/select-stack", response_model=RunResponse, tags=["runs"])
def select_stack(run_id: str, payload: SelectStackRequest) -> RunResponse:
    try:
        return engine.select_stack(
            run_id,
            application=payload.application,
            database=payload.database,
            containerized=payload.containerized,
            preferred_provider=payload.preferred_provider,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/runs/{run_id}/approve-architecture", response_model=RunResponse, tags=["approvals"])
def approve_architecture(run_id: str) -> RunResponse:
    try:
        return engine.approve_architecture(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/runs/{run_id}/approve-deployment", response_model=RunResponse, tags=["approvals"])
def approve_deployment(run_id: str) -> RunResponse:
    try:
        return engine.approve_deployment(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/runs/{run_id}/abort", response_model=RunResponse, tags=["approvals"])
def abort_run(run_id: str, payload: AbortRequest | None = None) -> RunResponse:
    try:
        return engine.abort_run(run_id, payload.reason if payload else None)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc


@router.post("/runs/{run_id}/reset", response_model=RunResponse, tags=["approvals"])
def reset_run(run_id: str) -> RunResponse:
    try:
        return engine.reset_run(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc


@router.post("/runs/{run_id}/apply-optimization", response_model=RunResponse, tags=["monitoring"])
def apply_optimization(run_id: str) -> RunResponse:
    try:
        return engine.apply_optimization(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


def _sse_stream(work: Callable[[Callable[[dict[str, Any]], None]], RunResponse]) -> StreamingResponse:
    """Run blocking sandbox build/modify work on a background thread and stream SSE events."""
    events: queue.Queue[dict[str, Any] | None] = queue.Queue()

    def emit(event: dict[str, Any]) -> None:
        events.put(event)

    def runner() -> None:
        try:
            run = work(emit)
            events.put({"type": "done", "run": run.model_dump(mode="json")})
        except Exception as exc:
            events.put({"type": "error", "message": str(exc)})
        finally:
            events.put(None)

    threading.Thread(target=runner, daemon=True).start()

    def iterator():
        while True:
            item = events.get()
            if item is None:
                break
            yield f"data: {json.dumps(item)}\n\n"

    return StreamingResponse(
        iterator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/runs/{run_id}/sandbox/build", response_model=RunResponse, tags=["sandbox"])
def build_sandbox(run_id: str) -> RunResponse:
    try:
        return engine.build_sandbox_app(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/runs/{run_id}/sandbox/build-stream", tags=["sandbox"])
def build_sandbox_stream(run_id: str) -> StreamingResponse:
    try:
        current = engine.get_run(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    if not current.approvals.architecture_approved:
        raise HTTPException(status_code=409, detail="Approve architecture before building the sandbox application.")

    def work(emit: Callable[[dict[str, Any]], None]) -> RunResponse:
        if current.status == "AWAITING_DEPLOYMENT_APPROVAL":
            return engine.approve_deployment(run_id, on_event=emit)
        return engine.build_sandbox_app(run_id, on_event=emit)

    return _sse_stream(work)


@router.post("/runs/{run_id}/sandbox/modify", response_model=RunResponse, tags=["sandbox"])
def modify_sandbox(run_id: str, payload: ModifyAppRequest) -> RunResponse:
    try:
        return engine.modify_sandbox_app(run_id, payload.instruction)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/runs/{run_id}/sandbox/modify-stream", tags=["sandbox"])
def modify_sandbox_stream(run_id: str, payload: ModifyAppRequest) -> StreamingResponse:
    try:
        engine.get_run(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc

    return _sse_stream(lambda emit: engine.modify_sandbox_app(run_id, payload.instruction, on_event=emit))


@router.post("/runs/{run_id}/sandbox/start", response_model=RunResponse, tags=["sandbox"])
def start_sandbox(run_id: str) -> RunResponse:
    try:
        return engine.start_sandbox_app(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/runs/{run_id}/sandbox/stop", response_model=RunResponse, tags=["sandbox"])
def stop_sandbox(run_id: str) -> RunResponse:
    try:
        return engine.stop_sandbox_app(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc


@router.get("/runs/{run_id}/live-health", response_model=LiveHealthModel, tags=["monitoring"])
def live_health(run_id: str) -> LiveHealthModel:
    try:
        return engine.probe_live_health(run_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc


@router.get("/runs/{run_id}/terraform.zip", tags=["terraform"])
def download_terraform_zip(run_id: str) -> Response:
    try:
        payload = engine.export_terraform_zip(run_id)
        return Response(
            content=payload,
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="cloudops-{run_id[:8]}-terraform.zip"'},
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/runs/{run_id}/terraform/{filename}", response_class=PlainTextResponse, tags=["terraform"])
def get_terraform_file(run_id: str, filename: str) -> str:
    try:
        return engine.get_terraform_file(run_id, filename)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Workflow run not found.") from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Terraform file not found.") from exc

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from cloudops.config import Settings
from cloudops.main import app
from cloudops.orchestrator.engine import WorkflowEngine
from cloudops.router import set_engine


def _isolated_client(tmp_path: Path) -> TestClient:
    isolated_settings = Settings(
        history_db_path=str(tmp_path / "test_history.db"),
        terraform_dir=str(tmp_path / "terraform"),
        gemini_api_key="",
        allow_real_deploy=False,
    )
    fresh_engine = WorkflowEngine(isolated_settings)
    set_engine(fresh_engine, isolated_settings)
    return TestClient(app)


def test_full_workflow_from_prompt_to_plan_only_deploy(tmp_path: Path) -> None:
    client = _isolated_client(tmp_path)

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["deployment_mode"] == "plan-only"

    scenarios = client.get("/api/scenarios")
    assert scenarios.status_code == 200
    assert {s["id"] for s in scenarios.json()} == {"aws-repair", "clarifying", "multi-cloud"}

    # Step 1: Submit prompt -> AWAITING_ARCHITECTURE_APPROVAL, Terraform locked
    run_res = client.post(
        "/api/runs",
        json={
            "request": "Deploy a Dockerized FastAPI service with PostgreSQL for 5000 users/day under $100/month with strict HTTPS.",
            "environment": "stg-env-west",
        },
    )
    assert run_res.status_code == 200
    run = run_res.json()
    run_id = run["run_id"]
    assert run["status"] == "AWAITING_ARCHITECTURE_APPROVAL"
    assert run["spec"]["application"] == "FastAPI"
    assert run["spec"]["database"] == "PostgreSQL"
    assert len(run["provider_comparison"]) == 3
    assert run["recommendation"]["provider"] in {"AWS", "Azure", "GCP"}
    assert run["terraform"]["unlocked"] is False
    assert len(run["topology"]["nodes"]) >= 4

    # Terraform and deployment must be blocked before architecture approval
    assert client.get(f"/api/runs/{run_id}/terraform/main.tf").status_code == 403
    assert client.post(f"/api/runs/{run_id}/approve-deployment").status_code == 409

    # Step 2: Approve architecture -> unlocks Terraform & validation
    arch_res = client.post(f"/api/runs/{run_id}/approve-architecture")
    assert arch_res.status_code == 200
    arch = arch_res.json()
    assert arch["status"] == "AWAITING_DEPLOYMENT_APPROVAL"
    assert arch["approvals"]["architecture_approved"] is True
    assert arch["terraform"]["unlocked"] is True
    assert arch["validation"]["simulated"] is True
    assert any(f["filename"] == "main.tf" for f in arch["terraform"]["files"])

    tf_file = client.get(f"/api/runs/{run_id}/terraform/main.tf")
    assert tf_file.status_code == 200
    assert "terraform" in tf_file.text

    # Step 3: Approve deployment -> PLAN_ONLY + simulated monitoring
    dep_res = client.post(f"/api/runs/{run_id}/approve-deployment")
    assert dep_res.status_code == 200
    dep = dep_res.json()
    assert dep["status"] == "DEPLOYED_PLAN_ONLY"
    assert dep["deployment"]["status"] == "PLAN_ONLY"
    assert dep["deployment"]["simulated"] is True
    assert dep["monitoring"]["simulated"] is True

    # Persisted in SQLite history
    history = client.get("/api/runs")
    assert history.status_code == 200
    assert any(item["run_id"] == run_id and item["status"] == "DEPLOYED_PLAN_ONLY" for item in history.json())


def test_clarifying_questions_pause_and_resume(tmp_path: Path) -> None:
    client = _isolated_client(tmp_path)

    res = client.post("/api/runs", json={"request": "Deploy our backend API in cloud.", "scenario_id": "clarifying"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "CLARIFICATION_REQUIRED"
    assert {q["field"] for q in data["missing_questions"]} == {
        "application",
        "expected_users_per_day",
        "budget_monthly_usd",
    }

    # Short natural-language reply should not fail 10-char intent extraction limit
    partial = client.post(f"/api/runs/{data['run_id']}/clarify", json={"answers": {}, "reply": "FastAPI"})
    assert partial.status_code == 200
    assert partial.json()["spec"]["application"] == "FastAPI"
    assert partial.json()["status"] == "CLARIFICATION_REQUIRED"

    resumed = client.post(
        f"/api/runs/{data['run_id']}/clarify",
        json={"answers": {"expected_users_per_day": 5000, "budget_monthly_usd": 120}},
    )
    assert resumed.status_code == 200
    resumed_data = resumed.json()
    assert resumed_data["status"] == "AWAITING_ARCHITECTURE_APPROVAL"
    assert resumed_data["missing_questions"] == []
    assert len(resumed_data["provider_comparison"]) == 3


def test_repair_loop_modify_abort_and_reset(tmp_path: Path) -> None:
    client = _isolated_client(tmp_path)
    scenarios = {s["id"]: s for s in client.get("/api/scenarios").json()}

    repair_run = client.post(
        "/api/runs",
        json={"request": scenarios["aws-repair"]["prompt"], "scenario_id": "aws-repair"},
    ).json()
    run_id = repair_run["run_id"]
    assert len(repair_run["repair_attempts"]) >= 1
    assert len(repair_run["repair_diff_lines"]) >= 1
    assert any(f["repaired"] for f in repair_run["security_findings"])

    # Modify resets approvals & updates budget without polluting global preferences
    modified = client.post(
        f"/api/runs/{run_id}/modify",
        json={"instruction": "Update budget to $200/month and prefer GCP"},
    ).json()
    assert modified["spec"]["budget_monthly_usd"] == 200.0
    assert modified["preferred_provider"] == "GCP"
    assert modified["approvals"]["architecture_approved"] is False
    assert client.get("/api/preferences").json()["preferred_provider"] is None

    # Abort quarantines the plan
    aborted = client.post(f"/api/runs/{run_id}/abort", json={"reason": "Stop for review"}).json()
    assert aborted["status"] == "ABORTED"
    assert client.post(f"/api/runs/{run_id}/approve-architecture").status_code == 409

    # Reset brings it back to AWAITING_ARCHITECTURE_APPROVAL
    reset = client.post(f"/api/runs/{run_id}/reset").json()
    assert reset["status"] == "AWAITING_ARCHITECTURE_APPROVAL"


def test_app_main_also_mounts_workflow_router(tmp_path: Path) -> None:
    from app.main import app as v1_app

    isolated_settings = Settings(
        history_db_path=str(tmp_path / "v1_mount.db"),
        terraform_dir=str(tmp_path / "v1_tf"),
        gemini_api_key="",
        allow_real_deploy=False,
    )
    set_engine(WorkflowEngine(isolated_settings), isolated_settings)
    client = TestClient(v1_app)
    assert client.get("/api/health").json()["deployment_mode"] == "plan-only"
    assert len(client.get("/api/scenarios").json()) == 3
    run = client.post(
        "/api/runs",
        json={"request": "Deploy FastAPI with PostgreSQL for 5000 users/day under $100/month."},
    )
    assert run.status_code == 200
    assert run.json()["status"] == "AWAITING_ARCHITECTURE_APPROVAL"

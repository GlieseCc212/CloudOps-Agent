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
        sandbox_dir=str(tmp_path / "sandbox"),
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
    client.post(f"/api/runs/{run_id}/sandbox/stop")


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


def test_custom_prompts_diverse_stacks_and_providers(tmp_path: Path) -> None:
    client = _isolated_client(tmp_path)

    # 1. Static frontend with no database should incur $0 database cost and stay under $30 budget
    static_res = client.post(
        "/api/runs",
        json={"request": "Deploy a static React frontend with no database for 2000 users/day and budget $30/month"},
    )
    assert static_res.status_code == 200
    static_data = static_res.json()
    assert static_data["spec"]["application"] == "React Web App"
    assert static_data["spec"]["database"] is None
    assert static_data["recommendation"]["monthly_cost_usd"] < 30.0
    assert all(item["cost"]["database"] == 0.0 for item in static_data["provider_comparison"])

    # 2. Explicit provider + MySQL maps to Azure MySQL and generates Azure MySQL HCL
    azure_res = client.post(
        "/api/runs",
        json={"request": "I need a Django app with MySQL on Azure for 15k users a day, budget 200 dollars, high availability"},
    )
    assert azure_res.status_code == 200
    azure_data = azure_res.json()
    assert azure_data["recommendation"]["provider"] == "Azure"
    assert "Azure Database for MySQL" in azure_data["recommendation"]["services"]
    arch = client.post(f"/api/runs/{azure_data['run_id']}/approve-architecture").json()
    main_tf = client.get(f"/api/runs/{azure_data['run_id']}/terraform/main.tf").text
    assert "azurerm_mysql_flexible_server" in main_tf

    # 3. Go microservice without $ sign in budget
    go_res = client.post(
        "/api/runs",
        json={"request": "Run a Go microservice with PostgreSQL for 8000 users per day under 120 dollars monthly"},
    )
    assert go_res.status_code == 200
    go_data = go_res.json()
    assert go_data["spec"]["application"] == "Go"
    assert go_data["spec"]["budget_monthly_usd"] == 120.0
    assert go_data["status"] == "AWAITING_ARCHITECTURE_APPROVAL"


def test_grounded_chat_endpoint_uses_llm_and_deterministic_fallback(tmp_path: Path) -> None:
    from cloudops.llm.fake import FakeLLMClient

    client = _isolated_client(tmp_path)
    run = client.post(
        "/api/runs",
        json={"request": "Deploy Dockerized FastAPI with PostgreSQL for 5000 users/day under $100/month."},
    ).json()
    run_id = run["run_id"]

    # Deterministic fallback responder (HeuristicLLMClient has no generate_text)
    chat_fallback = client.post(f"/api/runs/{run_id}/chat", json={"message": "What is the estimated cost?"})
    assert chat_fallback.status_code == 200
    last_msg = chat_fallback.json()["chat_messages"][-1]["message"]
    assert "$64.00/mo" in last_msg
    assert chat_fallback.json()["approvals"]["architecture_approved"] is False

    # FakeLLMClient grounded text response
    import cloudops.router as router_mod

    fake_client = FakeLLMClient(text_response="AWS was selected at $64.00/mo (score 86/100) from the snapshot.")
    router_mod.engine.intent_agent.client = fake_client
    chat_llm = client.post(f"/api/runs/{run_id}/chat", json={"message": "Why was AWS chosen?"})
    assert chat_llm.status_code == 200
    assert "AWS was selected at $64.00/mo" in chat_llm.json()["chat_messages"][-1]["message"]
    assert "VERIFIED_RUN_STATE" in fake_client.prompts[-1]


def test_stack_advisor_and_select_stack_reevaluates_providers(tmp_path: Path) -> None:
    client = _isolated_client(tmp_path)

    # Real-time game backend without explicit language pauses for clarification
    # while still recommending suitable stacks (Go, Rust, Node.js)
    vague_game = client.post(
        "/api/runs",
        json={"request": "Build a real-time multiplayer game backend for 20000 users/day under $150/month."},
    )
    assert vague_game.status_code == 200
    vg = vague_game.json()
    assert vg["status"] == "CLARIFICATION_REQUIRED"
    assert vg["stack_recommendation"]["workload_type"] == "Real-Time / Low-Latency Backend"
    frameworks = [o["framework"] for o in vg["stack_recommendation"]["options"]]
    assert "Go" in frameworks

    # Selecting Go + Redis + GCP resumes and selects GCP
    chosen = client.post(
        f"/api/runs/{vg['run_id']}/select-stack",
        json={"application": "Go", "database": "Redis", "preferred_provider": "GCP"},
    )
    assert chosen.status_code == 200
    ch = chosen.json()
    assert ch["status"] == "AWAITING_ARCHITECTURE_APPROVAL"
    assert ch["spec"]["application"] == "Go"
    assert ch["spec"]["database"] == "Redis"
    assert ch["recommendation"]["provider"] == "GCP"

    # Switching to .NET on Azure shifts recommendation to Azure
    switched = client.post(
        f"/api/runs/{vg['run_id']}/select-stack",
        json={"application": ".NET", "database": "PostgreSQL", "preferred_provider": "Azure"},
    )
    assert switched.status_code == 200
    assert switched.json()["recommendation"]["provider"] == "Azure"


def test_build_verification_zip_export_and_optimization_approval(tmp_path: Path) -> None:
    import io
    import zipfile

    client = _isolated_client(tmp_path)
    run = client.post(
        "/api/runs",
        json={"request": "Deploy FastAPI with PostgreSQL for 3000 users/day under $100/month."},
    ).json()
    run_id = run["run_id"]

    # Zip download must be locked before architecture approval
    assert client.get(f"/api/runs/{run_id}/terraform.zip").status_code == 403

    arch = client.post(f"/api/runs/{run_id}/approve-architecture").json()
    bv = arch["build_verification"]
    assert bv["simulated"] is True
    assert "Plan:" in bv["plan_summary"]
    assert len(bv["checks"]) == 4
    assert all(c["status"] == "PASS" for c in bv["checks"])
    assert len(bv["resources"]) >= 4

    zip_res = client.get(f"/api/runs/{run_id}/terraform.zip")
    assert zip_res.status_code == 200
    assert zip_res.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(zip_res.content)) as zf:
        names = set(zf.namelist())
        assert {"main.tf", "security_group.tf", "variables.tf", "outputs.tf", "README.md", "plan_verification.json"} <= names

    dep = client.post(f"/api/runs/{run_id}/approve-deployment").json()
    assert dep["build_verification"]["resources"][0]["status"] == "VERIFIED (SIMULATED)"
    assert len(dep["build_verification"]["build_steps"]) == 5
    assert dep["monitoring"]["recommendation"] == "Downsize compute"
    pre_cost = dep["impact"]["estimated_monthly_usd"]

    opt = client.post(f"/api/runs/{run_id}/apply-optimization").json()
    assert opt["monitoring"]["optimization_applied"] is True
    assert opt["impact"]["estimated_monthly_usd"] < pre_cost

    # Clean up spawned sandbox server after test
    client.post(f"/api/runs/{run_id}/sandbox/stop")


def test_sandbox_free_tier_college_excuse_app_and_live_health(tmp_path: Path) -> None:
    import httpx

    client = _isolated_client(tmp_path)

    run = client.post(
        "/api/runs",
        json={"request": "Build a daily late-to-college excuse generator FastAPI app for 100 users/day on GCP free tier under $0/month"},
    ).json()
    run_id = run["run_id"]
    assert run["recommendation"]["provider"] == "GCP"
    assert run["recommendation"]["monthly_cost_usd"] == 0.0
    assert "FREE TIER" in run["impact"]["source"]

    client.post(f"/api/runs/{run_id}/approve-architecture")
    dep = client.post(f"/api/runs/{run_id}/approve-deployment").json()
    sb = dep["sandbox_app"]
    assert sb is not None
    assert sb["status"] == "RUNNING"
    assert sb["tests_passed"] is True
    assert sb["preview_url"].startswith("http://127.0.0.1:")
    assert any("pytest" in line["command"] and line["exit_code"] == 0 for line in sb["terminal"])

    # Live app actually serves excuses and /health
    excuse_resp = httpx.get(f"{sb['preview_url']}api/excuse", timeout=3.0)
    assert excuse_resp.status_code == 200
    assert "excuse" in excuse_resp.json()

    # Live continuous health probe reports 200 OK
    health = client.get(f"/api/runs/{run_id}/live-health").json()
    assert health["alive"] is True
    assert health["http_status"] == 200

    # Modify app and verify restart keeps it healthy
    mod = client.post(
        f"/api/runs/{run_id}/sandbox/modify",
        json={"instruction": "Add a Dean meeting excuse tag"},
    ).json()
    assert mod["sandbox_app"]["status"] == "RUNNING"
    assert mod["sandbox_app"]["tests_passed"] is True

    # Stop app -> live-health detects DOWN, then restart brings it back
    client.post(f"/api/runs/{run_id}/sandbox/stop")
    down = client.get(f"/api/runs/{run_id}/live-health").json()
    assert down["alive"] is False

    restarted = client.post(f"/api/runs/{run_id}/sandbox/start").json()
    assert restarted["sandbox_app"]["status"] == "RUNNING"
    client.post(f"/api/runs/{run_id}/sandbox/stop")


def test_sandbox_streaming_build_and_modify_sse(tmp_path: Path) -> None:
    import json as _json

    client = _isolated_client(tmp_path)
    run = client.post(
        "/api/runs",
        json={"request": "Build a daily late-to-college excuse generator FastAPI app for 100 users/day on GCP free tier under $0/month"},
    ).json()
    run_id = run["run_id"]
    client.post(f"/api/runs/{run_id}/approve-architecture")

    events: list[dict] = []
    with client.stream("POST", f"/api/runs/{run_id}/sandbox/build-stream") as resp:
        assert resp.status_code == 200
        for line in resp.iter_lines():
            if line.startswith("data: "):
                events.append(_json.loads(line[6:]))

    event_types = [e["type"] for e in events]
    assert "step" in event_types
    assert "files" in event_types
    assert "terminal" in event_types
    assert event_types[-1] == "done"
    assert events[-1]["run"]["status"] == "DEPLOYED_PLAN_ONLY"
    assert events[-1]["run"]["sandbox_app"]["status"] == "RUNNING"

    mod_events: list[dict] = []
    with client.stream(
        "POST",
        f"/api/runs/{run_id}/sandbox/modify-stream",
        json={"instruction": "Add a morning lecture reminder tag"},
    ) as resp:
        assert resp.status_code == 200
        for line in resp.iter_lines():
            if line.startswith("data: "):
                mod_events.append(_json.loads(line[6:]))

    mod_types = [e["type"] for e in mod_events]
    assert "step" in mod_types
    assert "files" in mod_types
    assert "terminal" in mod_types
    assert mod_types[-1] == "done"
    client.post(f"/api/runs/{run_id}/sandbox/stop")

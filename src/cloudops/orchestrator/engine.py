"""End-to-end CloudOps-Agent workflow orchestrator."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from cloudops.agents.intent import IntentAgent
from cloudops.approvals.state import ApprovalState
from cloudops.config import Settings
from cloudops.deploy.deployer import deploy
from cloudops.iac.generator import generate_terraform
from cloudops.iac.repair_loop import run_repair
from cloudops.iac.validator import validate
from cloudops.llm.gemini import GeminiLLMClient
from cloudops.llm.heuristic import HeuristicLLMClient, extract_security_config
from cloudops.memory.store import HistoryStore
from cloudops.monitoring.simulated import optimization_recommendation
from cloudops.orchestrator.workflow import build_topology, map_providers
from cloudops.schemas.infrastructure import InfraSpec
from cloudops.schemas.topology import TopologyEdge, TopologyGraph, TopologyNode
from cloudops.schemas.workflow import (
    ApprovalStateModel,
    ArchitectureRecommendationModel,
    ChatMessageModel,
    CostEstimateModel,
    DeploymentResultModel,
    ImpactSummaryModel,
    LogEntryModel,
    MonitoringSummaryModel,
    PipelineStepModel,
    PreferencesModel,
    ProviderComparisonItem,
    RepairAttemptModel,
    RunResponse,
    RunSummary,
    ScenarioInfo,
    SecurityFindingModel,
    TerraformStateModel,
    TimelineEventModel,
    ValidationResultModel,
)
from cloudops.services.cost import estimate as estimate_cost
from cloudops.services.scoring import score as score_provider
from cloudops.services.security import analyze as analyze_security

logger = logging.getLogger(__name__)


PREDEFINED_SCENARIOS: list[ScenarioInfo] = [
    ScenarioInfo(
        id="aws-repair",
        title="AWS Web App with Bug Injection & Auto-Repair",
        short_title="AWS Web App · Auto-Repair",
        prompt=(
            "Deploy a containerized FastAPI web app with PostgreSQL on AWS for 5000 users per day "
            "under $100/month budget with strict TLS 443 and private database; simulate initial "
            "port 80 ingress bug injection for auto-repair."
        ),
        summary="Detects port 80 and unencrypted storage in the initial proposal, executes bounded auto-repair to TLS 443 + AES256, and gates Terraform on approval.",
        accent="amber",
    ),
    ScenarioInfo(
        id="clarifying",
        title="Vague Prompt: Clarifying Questions",
        short_title="Vague Prompt · Clarify",
        prompt="Deploy our backend API in cloud.",
        summary="Pauses at intent extraction and prompts for runtime, daily traffic, and monthly budget before recommending an architecture.",
        accent="blue",
    ),
    ScenarioInfo(
        id="multi-cloud",
        title="Multi-Cloud Scoring: AWS vs GCP vs Azure",
        short_title="Multi-Cloud · Scoring",
        prompt=(
            "Deploy a regulated containerized FastAPI service with PostgreSQL for 25000 users per day "
            "with budget $450/month, SOC2 compliance, FedRAMP security, and 99.99% high availability."
        ),
        summary="Evaluates AWS, Azure, and GCP with deterministic cost, security, and fit scoring where AWS wins on governance despite higher cost.",
        accent="purple",
    ),
]


def _utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%H:%M:%S")


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class WorkflowEngine:
    """Manages CloudOps-Agent workflow runs, approvals, IaC artifacts, and SQLite history."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.store = HistoryStore(settings.history_db_path)
        self.terraform_root = Path(settings.terraform_dir)
        self.repair_staging_root = self.terraform_root / "_staging"
        self.repair_staging_root.mkdir(parents=True, exist_ok=True)
        self.heuristic_llm = HeuristicLLMClient()
        self.intent_agent = IntentAgent(self._select_llm_client())

    def _select_llm_client(self):
        key = (self.settings.gemini_api_key or "").strip()
        if key and key != "replace-with-a-local-key":
            try:
                return GeminiLLMClient(api_key=key, model=self.settings.gemini_model)
            except Exception as exc:  # pragma: no cover - defensive fallback
                logger.warning("Falling back to heuristic intent extractor: %s", exc)
        return self.heuristic_llm

    def _extract_spec(self, request: str) -> tuple[InfraSpec, str]:
        try:
            spec = self.intent_agent.extract(request)
            source = "gemini_structured_output" if isinstance(self.intent_agent.client, GeminiLLMClient) else "heuristic_intent_extractor"
            return spec, source
        except ValueError:
            raise
        except Exception as exc:
            logger.warning("Primary LLM extraction failed (%s); using heuristic fallback.", exc)
            spec = IntentAgent(self.heuristic_llm).extract(request)
            return spec, "heuristic_fallback"

    def list_scenarios(self) -> list[ScenarioInfo]:
        return PREDEFINED_SCENARIOS

    def get_preferences(self) -> PreferencesModel:
        pref_provider = self.store.get_preference("preferred_provider")
        default_env = self.store.get_preference("default_environment") or "stg-env-west"
        budget_raw = self.store.get_preference("default_budget_usd")
        default_budget = float(budget_raw) if budget_raw not in (None, "") else 100.0
        return PreferencesModel(
            preferred_provider=pref_provider,
            default_environment=default_env,
            default_budget_usd=default_budget,
        )

    def update_preferences(self, prefs: PreferencesModel) -> PreferencesModel:
        if prefs.preferred_provider:
            self.store.set_preference("preferred_provider", prefs.preferred_provider)
        else:
            self.store.delete_preference("preferred_provider")
        self.store.set_preference("default_environment", prefs.default_environment)
        self.store.set_preference(
            "default_budget_usd",
            "" if prefs.default_budget_usd is None else str(prefs.default_budget_usd),
        )
        return self.get_preferences()

    def create_run(
        self,
        request: str,
        scenario_id: str | None = None,
        environment: str | None = None,
        budget_override: float | None = None,
    ) -> RunResponse:
        prefs = self.get_preferences()
        env = environment or prefs.default_environment or "stg-env-west"
        spec, intent_source = self._extract_spec(request)
        if budget_override is not None:
            spec.budget_monthly_usd = budget_override

        run_id = str(uuid4())
        now_iso = _iso_now()
        ts = _utc_stamp()

        chat_messages = [
            ChatMessageModel(
                id=str(uuid4()),
                author="You",
                role="user",
                message=request.strip(),
                timestamp=ts,
            )
        ]
        timeline: list[TimelineEventModel] = []
        logs = [
            LogEntryModel(
                id=str(uuid4()),
                timestamp=ts,
                level="INFO",
                message=f"Received infrastructure request ({len(request.strip())} chars) in {env}.",
            ),
            LogEntryModel(
                id=str(uuid4()),
                timestamp=ts,
                level="INFO",
                message=f"Intent extraction completed via {intent_source}.",
            ),
        ]

        missing = spec.missing_questions()
        if missing:
            chat_messages.append(
                ChatMessageModel(
                    id=str(uuid4()),
                    author="CloudOps Agent",
                    role="agent",
                    message=(
                        f"I extracted partial intent, but {len(missing)} required specification "
                        "inputs are missing. Answer the clarifying questions to continue planning."
                    ),
                    timestamp=ts,
                )
            )
            timeline.append(
                TimelineEventModel(
                    id=str(uuid4()),
                    category="policy",
                    label=f"Paused: {len(missing)} clarifying inputs required",
                    tone="warning",
                    timestamp=ts,
                )
            )
            logs.append(
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="WARN",
                    message=f"Clarification required for fields: {', '.join(q.field for q in missing)}.",
                )
            )
            run = RunResponse(
                run_id=run_id,
                scenario_id=scenario_id,
                environment=env,
                request=request.strip(),
                status="CLARIFICATION_REQUIRED",
                intent_source=intent_source,
                created_at=now_iso,
                updated_at=now_iso,
                spec=spec,
                missing_questions=missing,
                pipeline_steps=self._build_pipeline_steps("CLARIFICATION_REQUIRED", ApprovalStateModel(), missing_count=len(missing)),
                topology=self._build_enriched_topology(spec, provider=None, node_status="Pending"),
                impact=ImpactSummaryModel(
                    resources_count=0,
                    estimated_monthly_usd=None,
                    risk_level="Open",
                    simulated=True,
                    source="AWAITING SPECIFICATION",
                ),
                approvals=ApprovalStateModel(),
                terraform=TerraformStateModel(),
                chat_messages=chat_messages,
                timeline=timeline,
                logs=logs,
            )
            self._persist(run)
            return run

        run = RunResponse(
            run_id=run_id,
            scenario_id=scenario_id,
            environment=env,
            request=request.strip(),
            status="AWAITING_ARCHITECTURE_APPROVAL",
            intent_source=intent_source,
            created_at=now_iso,
            updated_at=now_iso,
            spec=spec,
            missing_questions=[],
            pipeline_steps=[],
            topology=TopologyGraph(nodes=[], edges=[]),
            impact=ImpactSummaryModel(resources_count=0, risk_level="Low"),
            approvals=ApprovalStateModel(),
            terraform=TerraformStateModel(),
            chat_messages=chat_messages,
            timeline=timeline,
            logs=logs,
        )
        self._evaluate_planning(run)
        self._persist(run)
        return run

    def clarify_run(self, run_id: str, answers: dict[str, str | int | float | bool], reply: str | None = None) -> RunResponse:
        run = self.get_run(run_id)
        ts = _utc_stamp()
        if reply and reply.strip():
            clean_reply = reply.strip()
            run.chat_messages.append(
                ChatMessageModel(
                    id=str(uuid4()),
                    author="You",
                    role="user",
                    message=clean_reply,
                    timestamp=ts,
                )
            )
            extract_input = clean_reply if len(clean_reply) >= 10 else f"Clarification detail: {clean_reply}"
            extracted, _ = self._extract_spec(extract_input)
            for field in ("application", "database", "containerized", "expected_users_per_day", "budget_monthly_usd", "security_level", "availability"):
                val = getattr(extracted, field)
                if val is not None and getattr(run.spec, field) is None:
                    setattr(run.spec, field, val)
            run.request = f"{run.request} {clean_reply}".strip()

        for key, raw_val in answers.items():
            if raw_val in ("", None):
                continue
            if key == "application":
                run.spec.application = str(raw_val).strip()
            elif key == "database":
                run.spec.database = str(raw_val).strip()
            elif key == "containerized":
                run.spec.containerized = bool(raw_val) if isinstance(raw_val, bool) else str(raw_val).lower() in ("true", "yes", "1", "container")
            elif key == "expected_users_per_day":
                run.spec.expected_users_per_day = max(1, int(float(str(raw_val).replace(",", ""))))
            elif key == "budget_monthly_usd":
                run.spec.budget_monthly_usd = max(0.0, float(str(raw_val).replace("$", "").strip()))
            elif key == "security_level":
                run.spec.security_level = str(raw_val).strip()
            elif key == "availability":
                run.spec.availability = str(raw_val).strip()

        if answers:
            summary_pairs = ", ".join(f"{k}={v}" for k, v in answers.items() if v not in ("", None))
            if summary_pairs:
                run.chat_messages.append(
                    ChatMessageModel(
                        id=str(uuid4()),
                        author="You",
                        role="user",
                        message=f"Clarification provided: {summary_pairs}",
                        timestamp=ts,
                    )
                )

        run.spec.security_level = run.spec.security_level or "standard"
        run.spec.availability = run.spec.availability or "standard"
        run.missing_questions = run.spec.missing_questions()
        run.updated_at = _iso_now()

        if run.missing_questions:
            run.status = "CLARIFICATION_REQUIRED"
            run.pipeline_steps = self._build_pipeline_steps("CLARIFICATION_REQUIRED", run.approvals, missing_count=len(run.missing_questions))
            run.logs.append(
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="WARN",
                    message=f"Still awaiting {len(run.missing_questions)} field(s): {', '.join(q.field for q in run.missing_questions)}.",
                )
            )
            self._persist(run)
            return run

        run.logs.append(
            LogEntryModel(
                id=str(uuid4()),
                timestamp=ts,
                level="SUCCESS",
                message="Specification complete. Resuming provider comparison and deterministic analysis.",
            )
        )
        run.approvals = ApprovalStateModel()
        run.terraform = TerraformStateModel()
        run.validation = None
        run.deployment = None
        run.monitoring = None
        run.status = "AWAITING_ARCHITECTURE_APPROVAL"
        self._evaluate_planning(run)
        self._persist(run)
        return run

    def modify_run(self, run_id: str, instruction: str) -> RunResponse:
        run = self.get_run(run_id)
        ts = _utc_stamp()
        clean = instruction.strip()
        run.chat_messages.append(
            ChatMessageModel(
                id=str(uuid4()),
                author="You",
                role="user",
                message=clean,
                timestamp=ts,
            )
        )

        # Parse incremental changes from the modification instruction.
        lower = clean.lower()
        mod_spec = IntentAgent(self.heuristic_llm).extract(clean if len(clean) >= 10 else f"Update plan: {clean}")
        if mod_spec.application is not None:
            run.spec.application = mod_spec.application
        if mod_spec.database is not None:
            run.spec.database = mod_spec.database
        if mod_spec.containerized is not None:
            run.spec.containerized = mod_spec.containerized
        if mod_spec.expected_users_per_day is not None:
            run.spec.expected_users_per_day = mod_spec.expected_users_per_day
        if mod_spec.budget_monthly_usd is not None:
            run.spec.budget_monthly_usd = mod_spec.budget_monthly_usd
        if "high security" in lower or "strict" in lower or "hipaa" in lower or "soc2" in lower or "fedramp" in lower:
            run.spec.security_level = "high"
        if "no database" in lower or "remove database" in lower:
            run.spec.database = None

        # Check explicit provider preference in instruction (scoped to this run)
        for provider_name in ("AWS", "Azure", "GCP"):
            if provider_name.lower() in lower:
                run.preferred_provider = provider_name

        run.request = f"{run.request} | Modification: {clean}"
        run.approvals = ApprovalStateModel()
        run.terraform = TerraformStateModel()
        run.validation = None
        run.deployment = None
        run.monitoring = None
        run.repair_attempts = []
        run.repair_diff_lines = []
        run.updated_at = _iso_now()

        run.logs.append(
            LogEntryModel(
                id=str(uuid4()),
                timestamp=ts,
                level="INFO",
                message=f"Plan modified ('{clean}'); approval gates reset for fresh review.",
            )
        )

        run.missing_questions = run.spec.missing_questions()
        if run.missing_questions:
            run.status = "CLARIFICATION_REQUIRED"
            run.pipeline_steps = self._build_pipeline_steps("CLARIFICATION_REQUIRED", run.approvals, missing_count=len(run.missing_questions))
        else:
            run.status = "AWAITING_ARCHITECTURE_APPROVAL"
            self._evaluate_planning(run)
        self._persist(run)
        return run

    def approve_architecture(self, run_id: str) -> RunResponse:
        run = self.get_run(run_id)
        if run.status == "CLARIFICATION_REQUIRED":
            raise ValueError("Cannot approve architecture while clarifying questions remain unanswered.")
        if run.status == "ABORTED":
            raise ValueError("Cannot approve an aborted plan. Reset or start a new run first.")
        if run.recommendation is None:
            raise ValueError("No architecture recommendation is available to approve.")

        gate = ApprovalState(
            architecture_approved=run.approvals.architecture_approved,
            deployment_approved=run.approvals.deployment_approved,
        )
        gate.approve_architecture()
        run.approvals.architecture_approved = gate.architecture_approved

        ts = _utc_stamp()
        repaired = any(attempt.result == "REQUIRES_REVALIDATION" for attempt in run.repair_attempts)
        workspace, files = generate_terraform(
            output_root=self.terraform_root,
            run_id=run.run_id,
            provider=run.recommendation.provider,
            spec=run.spec,
            environment=run.environment,
            repaired=repaired,
        )
        run.terraform = TerraformStateModel(
            unlocked=True,
            status="GENERATED",
            workspace=str(workspace),
            files=files,
        )

        val_res = validate(str(workspace))
        run.validation = ValidationResultModel(
            status=val_res.status,
            simulated=val_res.simulated,
            message=val_res.message,
        )

        run.status = "AWAITING_DEPLOYMENT_APPROVAL"
        run.updated_at = _iso_now()
        run.topology = self._build_enriched_topology(
            run.spec,
            provider=run.recommendation.provider,
            node_status="Validated",
        )
        run.pipeline_steps = self._build_pipeline_steps(
            run.status,
            run.approvals,
            repaired=repaired,
            validation_status=val_res.status,
        )
        run.timeline.insert(
            0,
            TimelineEventModel(
                id=str(uuid4()),
                category="approval",
                label="Architecture approved · Terraform unlocked",
                tone="success",
                timestamp=ts,
            ),
        )
        run.timeline.insert(
            0,
            TimelineEventModel(
                id=str(uuid4()),
                category="plan",
                label=f"Terraform validation: {val_res.status} ({'SIMULATED' if val_res.simulated else 'LIVE'})",
                tone="active",
                timestamp=ts,
            ),
        )
        run.logs.extend(
            [
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="SUCCESS",
                    message=f"Architecture approval recorded for {run.recommendation.provider}.",
                ),
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="INFO",
                    message=f"Generated {len(files)} Terraform files in {workspace}.",
                ),
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="INFO",
                    message=val_res.message,
                ),
            ]
        )
        run.chat_messages.append(
            ChatMessageModel(
                id=str(uuid4()),
                author="CloudOps Agent",
                role="agent",
                message=(
                    f"Architecture approved. Generated {len(files)} reviewable Terraform artifacts for "
                    f"{run.recommendation.provider} and ran validation ({val_res.status}). "
                    "Explicit deployment approval is still required before execution."
                ),
                timestamp=ts,
            )
        )
        self._persist(run)
        return run

    def approve_deployment(self, run_id: str) -> RunResponse:
        run = self.get_run(run_id)
        if run.status == "ABORTED":
            raise ValueError("Cannot deploy an aborted plan.")
        gate = ApprovalState(
            architecture_approved=run.approvals.architecture_approved,
            deployment_approved=run.approvals.deployment_approved,
        )
        gate.approve_deployment()
        run.approvals.deployment_approved = gate.deployment_approved

        ts = _utc_stamp()
        deploy_res = deploy(
            approved=gate.deployment_approved,
            allow_real_deploy=self.settings.allow_real_deploy,
        )
        run.deployment = DeploymentResultModel(
            status=deploy_res.status,
            simulated=deploy_res.simulated,
            message=deploy_res.message,
        )

        # Simulated post-deployment monitoring & optimization signal
        cpu_sample = 12.0 if (run.spec.expected_users_per_day or 5000) <= 5000 else 44.0
        opt = optimization_recommendation(cpu_sample)
        healthy_count = len(run.topology.nodes)
        run.monitoring = MonitoringSummaryModel(
            simulated=bool(opt["simulated"]),
            cpu_percent=cpu_sample,
            recommendation=str(opt["recommendation"]),
            approval_required=bool(opt["approval_required"]),
            healthy_resources=healthy_count,
        )

        run.status = "DEPLOYED_PLAN_ONLY"
        run.updated_at = _iso_now()
        provider = run.recommendation.provider if run.recommendation else "AWS"
        run.topology = self._build_enriched_topology(
            run.spec,
            provider=provider,
            node_status="Plan-Only",
        )
        repaired = any(attempt.result == "REQUIRES_REVALIDATION" for attempt in run.repair_attempts)
        run.pipeline_steps = self._build_pipeline_steps(
            run.status,
            run.approvals,
            repaired=repaired,
            validation_status=run.validation.status if run.validation else "READY",
            deploy_status=deploy_res.status,
        )
        run.timeline.insert(
            0,
            TimelineEventModel(
                id=str(uuid4()),
                category="deploy",
                label=f"Deployment gate: {deploy_res.status} (SIMULATED)",
                tone="success",
                timestamp=ts,
            ),
        )
        run.logs.extend(
            [
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="SUCCESS",
                    message=f"Deployment approval recorded. {deploy_res.message}",
                ),
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="INFO",
                    message=(
                        f"SIMULATED verification: {healthy_count} topology resources checked; "
                        f"monitoring optimization hint = '{opt['recommendation']}' (CPU {cpu_sample}%)."
                    ),
                ),
            ]
        )
        run.chat_messages.append(
            ChatMessageModel(
                id=str(uuid4()),
                author="CloudOps Agent",
                role="agent",
                message=(
                    f"Deployment gate completed in {deploy_res.status} mode ({deploy_res.message}). "
                    f"Simulated monitoring notes: {opt['recommendation']} (approval required)."
                ),
                timestamp=ts,
            )
        )
        self._persist(run)
        return run

    def abort_run(self, run_id: str, reason: str | None = None) -> RunResponse:
        run = self.get_run(run_id)
        ts = _utc_stamp()
        run.approvals = ApprovalStateModel(
            architecture_approved=False,
            deployment_approved=False,
            aborted=True,
        )
        run.status = "ABORTED"
        if run.terraform.status != "GENERATED":
            run.terraform.status = "ABORTED"
        run.updated_at = _iso_now()
        provider = run.recommendation.provider if run.recommendation else None
        run.topology = self._build_enriched_topology(run.spec, provider=provider, node_status="Quarantined")
        run.pipeline_steps = self._build_pipeline_steps("ABORTED", run.approvals)
        msg = reason.strip() if reason and reason.strip() else "Operator aborted the proposed plan before execution."
        run.timeline.insert(
            0,
            TimelineEventModel(
                id=str(uuid4()),
                category="approval",
                label="Plan aborted & quarantined",
                tone="danger",
                timestamp=ts,
            ),
        )
        run.logs.append(
            LogEntryModel(
                id=str(uuid4()),
                timestamp=ts,
                level="ERROR",
                message=f"ABORTED: {msg}",
            )
        )
        run.chat_messages.append(
            ChatMessageModel(
                id=str(uuid4()),
                author="CloudOps Agent",
                role="agent",
                message=f"Pipeline halted: {msg} Submit a modification or reset the plan to continue.",
                timestamp=ts,
            )
        )
        self._persist(run)
        return run

    def reset_run(self, run_id: str) -> RunResponse:
        run = self.get_run(run_id)
        ts = _utc_stamp()
        run.approvals = ApprovalStateModel()
        run.terraform = TerraformStateModel()
        run.validation = None
        run.deployment = None
        run.monitoring = None
        run.repair_attempts = []
        run.repair_diff_lines = []
        run.updated_at = _iso_now()
        run.logs.append(
            LogEntryModel(
                id=str(uuid4()),
                timestamp=ts,
                level="INFO",
                message="Plan state reset; re-running planning & security evaluation.",
            )
        )
        run.missing_questions = run.spec.missing_questions()
        if run.missing_questions:
            run.status = "CLARIFICATION_REQUIRED"
            run.pipeline_steps = self._build_pipeline_steps("CLARIFICATION_REQUIRED", run.approvals, missing_count=len(run.missing_questions))
        else:
            run.status = "AWAITING_ARCHITECTURE_APPROVAL"
            self._evaluate_planning(run)
        self._persist(run)
        return run

    def get_run(self, run_id: str) -> RunResponse:
        payload = self.store.get_run_payload(run_id)
        if payload is None:
            raise KeyError(run_id)
        return RunResponse.model_validate_json(payload)

    def list_runs(self, limit: int = 30) -> list[RunSummary]:
        summaries: list[RunSummary] = []
        for payload in self.store.list_run_payloads(limit=limit):
            run = RunResponse.model_validate_json(payload)
            summaries.append(
                RunSummary(
                    run_id=run.run_id,
                    scenario_id=run.scenario_id,
                    environment=run.environment,
                    request=run.request,
                    status=run.status,
                    selected_provider=run.recommendation.provider if run.recommendation else None,
                    estimated_cost_usd=run.recommendation.monthly_cost_usd if run.recommendation else None,
                    created_at=run.created_at,
                    updated_at=run.updated_at,
                )
            )
        return summaries

    def get_terraform_file(self, run_id: str, filename: str) -> str:
        run = self.get_run(run_id)
        if not run.terraform.unlocked:
            raise PermissionError("Terraform artifacts are locked until architecture approval is granted.")
        for file_item in run.terraform.files:
            if file_item.filename == filename:
                return file_item.content
        raise FileNotFoundError(filename)

    def _evaluate_planning(self, run: RunResponse) -> None:
        ts = _utc_stamp()
        spec = run.spec
        provider_services = map_providers(spec)
        preferred = run.preferred_provider or self.store.get_preference("preferred_provider")
        req_lower = run.request.lower()

        sec_config, repair_errors = extract_security_config(run.request, spec, run.scenario_id)
        raw_findings = analyze_security(sec_config)

        repair_attempts: list[RepairAttemptModel] = []
        repair_diff_lines: list[str] = []
        repaired_rules: set[str] = set()

        if repair_errors:
            run.logs.append(
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="WARN",
                    message=f"Deterministic security pre-check flagged {len(raw_findings)} finding(s); initiating bounded repair loop.",
                )
            )
            attempts = run_repair(self.repair_staging_root, repair_errors)
            for attempt in attempts:
                repair_attempts.append(
                    RepairAttemptModel(
                        number=attempt.number,
                        error=attempt.error,
                        proposed_diff=attempt.proposed_diff,
                        result=attempt.result,
                        timestamp=ts,
                    )
                )
                if attempt.result == "REQUIRES_REVALIDATION":
                    if "port 80" in attempt.error.lower():
                        repaired_rules.update({"NET-001", "TLS-001"})
                        repair_diff_lines.extend(
                            [
                                '  resource "aws_security_group_rule" "https_ingress" {',
                                "-   from_port = 80",
                                "-   to_port   = 80",
                                '-   protocol  = "http"  # INSECURE',
                                "+   from_port = 443",
                                "+   to_port   = 443",
                                '+   protocol  = "https"',
                                '+   ssl_policy = "ELBSecurityPolicy-TLS13"',
                                "  }",
                            ]
                        )
                    if "encryption" in attempt.error.lower():
                        repaired_rules.add("ENC-001")
                        if not repair_diff_lines:
                            repair_diff_lines.append("+ sse_algorithm = \"AES256\"")

        # Re-analyze post-repair config if repair succeeded safely
        repaired_any = any(a.result == "REQUIRES_REVALIDATION" for a in repair_attempts)
        rejected_any = any(a.result == "REJECTED_INSECURE_FIX" for a in repair_attempts)

        finding_models: list[SecurityFindingModel] = []
        for f in raw_findings:
            was_repaired = repaired_any and (f.rule_id in repaired_rules) and not rejected_any
            finding_models.append(
                SecurityFindingModel(
                    rule_id=f.rule_id,
                    severity=f.severity,
                    issue=f.issue,
                    remediation=f.remediation,
                    repaired=was_repaired,
                )
            )

        active_findings = [f for f in finding_models if not f.repaired]
        has_critical = any(f.severity == "CRITICAL" for f in active_findings)
        has_high = any(f.severity == "HIGH" for f in active_findings)

        if not active_findings:
            security_status = "Policy compliant" + (" (auto-repaired)" if repaired_any else "")
        elif has_critical:
            security_status = f"Critical risk ({len(active_findings)} open)"
        elif has_high:
            security_status = f"Remediation required ({len(active_findings)} open)"
        else:
            security_status = f"{len(active_findings)} advisory finding(s)"

        comparisons: list[ProviderComparisonItem] = []
        regulated = any(tok in req_lower for tok in ("regulated", "fedramp", "soc2", "hipaa", "pci"))
        base_meta = {
            "AWS": {
                "fit": 97 if (regulated or "aws" in req_lower or spec.security_level == "high") else 93,
                "security": 95 if not has_critical else 78,
                "sla": "99.99%",
                "rationale": "Strong FedRAMP/SOC2 IAM governance and managed Fargate/RDS isolation.",
            },
            "Azure": {
                "fit": 96 if "azure" in req_lower else 88,
                "security": 90 if not has_critical else 74,
                "sla": "99.99%",
                "rationale": "Enterprise RBAC integration with Container Apps and private PostgreSQL.",
            },
            "GCP": {
                "fit": 96 if "gcp" in req_lower else (76 if regulated else 86),
                "security": 81 if regulated else (89 if not has_critical else 72),
                "sla": "99.95%",
                "rationale": "Lowest baseline compute cost via Cloud Run, with narrower compliance fit for regulated workloads."
                if regulated
                else "Competitive serverless container pricing with Cloud Run and Cloud SQL.",
            },
        }

        for provider in ("AWS", "Azure", "GCP"):
            cost = estimate_cost(provider, spec)
            within_budget = cost.total <= spec.budget_monthly_usd if spec.budget_monthly_usd is not None else None
            meta = base_meta[provider]
            pref_bonus = 100 if preferred == provider else 0
            total_sc = score_provider(
                cost=cost,
                budget=spec.budget_monthly_usd,
                fit=meta["fit"],
                security_score=meta["security"],
                preference_bonus=pref_bonus,
            )
            comparisons.append(
                ProviderComparisonItem(
                    provider=provider,
                    services=provider_services[provider],
                    cost=CostEstimateModel(
                        provider=cost.provider,
                        compute=cost.compute,
                        database=cost.database,
                        storage=cost.storage,
                        network=cost.network,
                        total=cost.total,
                        source=cost.source,
                        within_budget=within_budget,
                    ),
                    fit_score=meta["fit"],
                    security_score=meta["security"],
                    sla=meta["sla"],
                    preference_bonus=pref_bonus,
                    total_score=total_sc,
                    rationale=meta["rationale"],
                )
            )

        # Deterministic selection: highest weighted score, tie-break on lower cost.
        winner = sorted(comparisons, key=lambda item: (-item.total_score, item.cost.total))[0]
        for item in comparisons:
            item.recommended = item.provider == winner.provider

        cheapest = min(comparisons, key=lambda item: item.cost.total)
        decision_factors = [
            f"{winner.provider} achieved the highest composite score ({winner.total_score}/100) across fit, budget, security, and cost.",
            f"Deterministic snapshot estimate is ${winner.cost.total:.2f}/month ({winner.cost.source}).",
            f"Mapped services: {', '.join(winner.services)}.",
        ]
        if winner.provider != cheapest.provider:
            diff = round(winner.cost.total - cheapest.cost.total, 2)
            decision_factors.append(
                f"Selected over {cheapest.provider} (+${diff:.2f}/mo) due to stronger service fit ({winner.fit_score} vs {cheapest.fit_score}) and security score ({winner.security_score} vs {cheapest.security_score})."
            )
        if repaired_any:
            decision_factors.append(
                f"Auto-repair resolved {len(repaired_rules)} policy violation(s) before human approval."
            )

        recommendation = ArchitectureRecommendationModel(
            provider=winner.provider,
            services=winner.services,
            total_score=winner.total_score,
            monthly_cost_usd=winner.cost.total,
            decision_factors=decision_factors,
            tradeoffs=[
                "Cost figures come from the deterministic snapshot pricing table, not live provider billing APIs.",
                "Managed services minimize operational overhead compared with self-managed VMs.",
            ],
            disclaimer="Recommendation is evidence-constrained from deterministic cost/security rules and requires explicit human approval.",
        )

        topology = self._build_enriched_topology(
            spec,
            provider=winner.provider,
            node_status="Unapproved" if not run.approvals.architecture_approved else "Validated",
        )

        risk_level: str
        if has_critical or has_high:
            risk_level = "High"
        elif active_findings or repaired_any:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        run.provider_comparison = comparisons
        run.security_findings = finding_models
        run.security_status = security_status
        run.recommendation = recommendation
        run.topology = topology
        run.repair_attempts = repair_attempts
        run.repair_diff_lines = repair_diff_lines
        run.impact = ImpactSummaryModel(
            resources_count=len(topology.nodes),
            estimated_monthly_usd=winner.cost.total,
            risk_level=risk_level,  # type: ignore[arg-type]
            simulated=True,
            source=winner.cost.source,
        )
        run.pipeline_steps = self._build_pipeline_steps(
            run.status,
            run.approvals,
            repaired=repaired_any,
        )

        run.timeline.insert(
            0,
            TimelineEventModel(
                id=str(uuid4()),
                category="approval",
                label=f"Awaiting human approval ({winner.provider} · ${winner.cost.total:.2f}/mo)",
                tone="warning",
                timestamp=ts,
            ),
        )
        if repaired_any:
            run.timeline.insert(
                0,
                TimelineEventModel(
                    id=str(uuid4()),
                    category="repair",
                    label=f"Auto-repair proposed safe fix ({len(repair_attempts)} attempt(s))",
                    tone="success",
                    timestamp=ts,
                ),
            )
        if raw_findings:
            run.timeline.insert(
                0,
                TimelineEventModel(
                    id=str(uuid4()),
                    category="policy",
                    label=f"Security engine evaluated {len(raw_findings)} rule(s)",
                    tone="danger" if (has_critical or has_high) else "warning",
                    timestamp=ts,
                ),
            )

        run.logs.extend(
            [
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="INFO",
                    message=(
                        "Multi-cloud snapshot estimates: "
                        + ", ".join(f"{c.provider} ${c.cost.total:.2f} (score {c.total_score})" for c in comparisons)
                    ),
                ),
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="SUCCESS" if repaired_any else ("WARN" if active_findings else "SUCCESS"),
                    message=f"Security analysis status: {security_status}.",
                ),
                LogEntryModel(
                    id=str(uuid4()),
                    timestamp=ts,
                    level="SUCCESS",
                    message=f"Recommended {winner.provider} (score {winner.total_score}/100). Ready for human architecture approval.",
                ),
            ]
        )
        run.chat_messages.append(
            ChatMessageModel(
                id=str(uuid4()),
                author="CloudOps Agent",
                role="agent",
                message=(
                    f"Analyzed AWS, Azure, and GCP for {spec.application or 'your workload'}. "
                    f"Recommended {winner.provider} (score {winner.total_score}/100, est. ${winner.cost.total:.2f}/mo). "
                    + (
                        f"Auto-repair resolved {len(repaired_rules)} policy violation(s) via bounded repair loop. "
                        if repaired_any
                        else ""
                    )
                    + "Review the topology, cost/security breakdown, and approve architecture to unlock Terraform generation."
                ),
                timestamp=ts,
            )
        )

    def _build_enriched_topology(
        self,
        spec: InfraSpec,
        provider: str | None,
        node_status: str,
    ) -> TopologyGraph:
        base = build_topology(spec)
        nodes = [
            TopologyNode(id=n.id, label=n.label, kind=n.kind, status=node_status)
            for n in base.nodes
        ]
        edges = list(base.edges)

        if provider:
            svc_map = map_providers(spec).get(provider, [])
            compute_name = svc_map[0] if len(svc_map) > 0 else "Compute"
            ingress_name = svc_map[1] if len(svc_map) > 1 else "HTTPS Load Balancer"
            db_name = svc_map[2] if len(svc_map) > 2 else None
            for node in nodes:
                if node.id == "alb":
                    node.label = ingress_name
                elif node.id == "app":
                    node.label = f"{compute_name} ({spec.application or 'App'})"
                elif node.id == "database" and db_name:
                    node.label = f"Private {db_name}"

        storage_label = (
            "Cloud Storage" if provider == "GCP" else "Blob Storage" if provider == "Azure" else "S3 Assets"
        )
        nodes.append(TopologyNode(id="storage", label=storage_label, kind="storage", status=node_status))
        edges.append(TopologyEdge(source="app", target="storage"))

        nodes.append(TopologyNode(id="iam", label="IAM Least-Privilege Role", kind="security", status=node_status))
        edges.append(TopologyEdge(source="app", target="iam"))

        return TopologyGraph(nodes=nodes, edges=edges)

    @staticmethod
    def _build_pipeline_steps(
        status: str,
        approvals: ApprovalStateModel,
        missing_count: int = 0,
        repaired: bool = False,
        validation_status: str | None = None,
        deploy_status: str | None = None,
    ) -> list[PipelineStepModel]:
        if status == "CLARIFICATION_REQUIRED":
            return [
                PipelineStepModel(id="intent", label="Intent & Spec", status="active", detail=f"{missing_count} inputs needed"),
                PipelineStepModel(id="comparison", label="Cloud & Cost/Sec", status="pending", detail="Waiting"),
                PipelineStepModel(id="recommendation", label="Architecture", status="pending", detail="Waiting"),
                PipelineStepModel(id="approval", label="Human Approval", status="pending", detail="Locked"),
                PipelineStepModel(id="terraform", label="IaC & Validation", status="pending", detail="Locked"),
                PipelineStepModel(id="deploy", label="Deploy & Verify", status="pending", detail="Locked"),
            ]

        if status == "ABORTED":
            return [
                PipelineStepModel(id="intent", label="Intent & Spec", status="complete", detail="Complete"),
                PipelineStepModel(id="comparison", label="Cloud & Cost/Sec", status="complete", detail="Complete"),
                PipelineStepModel(id="recommendation", label="Architecture", status="complete", detail="Complete"),
                PipelineStepModel(id="approval", label="Human Approval", status="blocked", detail="Aborted"),
                PipelineStepModel(id="terraform", label="IaC & Validation", status="blocked", detail="Quarantined"),
                PipelineStepModel(id="deploy", label="Deploy & Verify", status="pending", detail="Halted"),
            ]

        if status == "AWAITING_ARCHITECTURE_APPROVAL":
            return [
                PipelineStepModel(id="intent", label="Intent & Spec", status="complete", detail="Normalized"),
                PipelineStepModel(id="comparison", label="Cloud & Cost/Sec", status="complete", detail="Repaired" if repaired else "Evaluated"),
                PipelineStepModel(id="recommendation", label="Architecture", status="complete", detail="Ready"),
                PipelineStepModel(id="approval", label="Human Approval", status="active", detail="Awaiting review"),
                PipelineStepModel(id="terraform", label="IaC & Validation", status="pending", detail="Locked"),
                PipelineStepModel(id="deploy", label="Deploy & Verify", status="pending", detail="Locked"),
            ]

        if status == "AWAITING_DEPLOYMENT_APPROVAL":
            return [
                PipelineStepModel(id="intent", label="Intent & Spec", status="complete", detail="Normalized"),
                PipelineStepModel(id="comparison", label="Cloud & Cost/Sec", status="complete", detail="Verified"),
                PipelineStepModel(id="recommendation", label="Architecture", status="complete", detail="Approved"),
                PipelineStepModel(id="approval", label="Human Approval", status="complete", detail="Arch Approved"),
                PipelineStepModel(id="terraform", label="IaC & Validation", status="complete", detail=validation_status or "READY"),
                PipelineStepModel(id="deploy", label="Deploy & Verify", status="active", detail="Awaiting deploy"),
            ]

        return [
            PipelineStepModel(id="intent", label="Intent & Spec", status="complete", detail="Normalized"),
            PipelineStepModel(id="comparison", label="Cloud & Cost/Sec", status="complete", detail="Verified"),
            PipelineStepModel(id="recommendation", label="Architecture", status="complete", detail="Approved"),
            PipelineStepModel(id="approval", label="Human Approval", status="complete", detail="Dual Approved" if approvals.deployment_approved else "Complete"),
            PipelineStepModel(id="terraform", label="IaC & Validation", status="complete", detail=validation_status or "READY"),
            PipelineStepModel(id="deploy", label="Deploy & Verify", status="complete", detail=deploy_status or "PLAN_ONLY"),
        ]

    def _persist(self, run: RunResponse) -> None:
        self.store.save_run(
            run_id=run.run_id,
            created_at=run.created_at,
            updated_at=run.updated_at,
            status=run.status,
            request=run.request,
            selected_provider=run.recommendation.provider if run.recommendation else None,
            estimated_cost_usd=run.recommendation.monthly_cost_usd if run.recommendation else None,
            payload_json=run.model_dump_json(),
        )

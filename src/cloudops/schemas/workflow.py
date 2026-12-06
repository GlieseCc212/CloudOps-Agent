"""Canonical workflow API schemas for the CloudOps-Agent pipeline."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from cloudops.schemas.infrastructure import ClarifyingQuestion, InfraSpec
from cloudops.schemas.topology import TopologyGraph


WorkflowStatus = Literal[
    "CLARIFICATION_REQUIRED",
    "AWAITING_ARCHITECTURE_APPROVAL",
    "AWAITING_DEPLOYMENT_APPROVAL",
    "DEPLOYED_PLAN_ONLY",
    "ABORTED",
]


class PipelineStepModel(BaseModel):
    id: str
    label: str
    status: Literal["pending", "active", "complete", "blocked", "skipped"]
    detail: str


class CostEstimateModel(BaseModel):
    provider: str
    compute: float
    database: float
    storage: float
    network: float
    total: float
    source: str
    within_budget: bool | None = None


class SecurityFindingModel(BaseModel):
    rule_id: str
    severity: str
    issue: str
    remediation: str
    repaired: bool = False


class ProviderComparisonItem(BaseModel):
    provider: str
    services: list[str]
    cost: CostEstimateModel
    fit_score: int
    security_score: int
    sla: str
    preference_bonus: int = 0
    total_score: int
    rationale: str
    recommended: bool = False


class ArchitectureRecommendationModel(BaseModel):
    provider: str
    services: list[str]
    total_score: int
    monthly_cost_usd: float
    decision_factors: list[str]
    tradeoffs: list[str]
    disclaimer: str


class RepairAttemptModel(BaseModel):
    number: int
    error: str
    proposed_diff: str
    result: str
    timestamp: str


class ValidationResultModel(BaseModel):
    status: str
    simulated: bool
    message: str


class DeploymentResultModel(BaseModel):
    status: str
    simulated: bool
    message: str


class MonitoringSummaryModel(BaseModel):
    simulated: bool
    cpu_percent: float
    recommendation: str
    approval_required: bool
    healthy_resources: int


class ApprovalStateModel(BaseModel):
    architecture_approved: bool = False
    deployment_approved: bool = False
    aborted: bool = False


class TerraformFileModel(BaseModel):
    filename: str
    content: str
    url: str


class TerraformStateModel(BaseModel):
    unlocked: bool = False
    status: Literal["LOCKED_PENDING_APPROVAL", "GENERATED", "ABORTED"] = "LOCKED_PENDING_APPROVAL"
    workspace: str | None = None
    files: list[TerraformFileModel] = Field(default_factory=list)


class ChatMessageModel(BaseModel):
    id: str
    author: str
    role: Literal["user", "agent"]
    message: str
    timestamp: str


class TimelineEventModel(BaseModel):
    id: str
    category: Literal["policy", "repair", "plan", "approval", "deploy"]
    label: str
    tone: Literal["success", "warning", "danger", "active"]
    timestamp: str


class LogEntryModel(BaseModel):
    id: str
    timestamp: str
    level: Literal["INFO", "WARN", "ERROR", "SUCCESS"]
    message: str


class ImpactSummaryModel(BaseModel):
    resources_count: int
    estimated_monthly_usd: float | None = None
    risk_level: Literal["Low", "Medium", "High", "Open"]
    simulated: bool = True
    source: str = "ESTIMATED SNAPSHOT"


class ScenarioInfo(BaseModel):
    id: str
    title: str
    short_title: str
    prompt: str
    summary: str
    accent: Literal["amber", "blue", "purple"]


class RunResponse(BaseModel):
    run_id: str
    scenario_id: str | None = None
    preferred_provider: str | None = None
    environment: str
    request: str
    status: WorkflowStatus
    intent_source: str
    created_at: str
    updated_at: str
    spec: InfraSpec
    missing_questions: list[ClarifyingQuestion] = Field(default_factory=list)
    pipeline_steps: list[PipelineStepModel]
    provider_comparison: list[ProviderComparisonItem] = Field(default_factory=list)
    security_findings: list[SecurityFindingModel] = Field(default_factory=list)
    security_status: str = "Pending"
    recommendation: ArchitectureRecommendationModel | None = None
    topology: TopologyGraph
    impact: ImpactSummaryModel
    approvals: ApprovalStateModel
    terraform: TerraformStateModel
    validation: ValidationResultModel | None = None
    repair_attempts: list[RepairAttemptModel] = Field(default_factory=list)
    repair_diff_lines: list[str] = Field(default_factory=list)
    deployment: DeploymentResultModel | None = None
    monitoring: MonitoringSummaryModel | None = None
    chat_messages: list[ChatMessageModel] = Field(default_factory=list)
    timeline: list[TimelineEventModel] = Field(default_factory=list)
    logs: list[LogEntryModel] = Field(default_factory=list)
    simulated: bool = True


class RunSummary(BaseModel):
    run_id: str
    scenario_id: str | None = None
    environment: str
    request: str
    status: WorkflowStatus
    selected_provider: str | None = None
    estimated_cost_usd: float | None = None
    created_at: str
    updated_at: str


class PreferencesModel(BaseModel):
    preferred_provider: str | None = None
    default_environment: str = "stg-env-west"
    default_budget_usd: float | None = 100.0


class CreateRunRequest(BaseModel):
    request: str = Field(min_length=10, max_length=4000)
    scenario_id: str | None = None
    environment: str | None = None
    budget_override: float | None = Field(default=None, ge=0)


class ClarifyRequest(BaseModel):
    answers: dict[str, str | int | float | bool] = Field(default_factory=dict)
    reply: str | None = None


class ModifyRequest(BaseModel):
    instruction: str = Field(min_length=3, max_length=2000)


class AbortRequest(BaseModel):
    reason: str | None = None

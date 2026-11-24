"""Provider-neutral infrastructure requirements extracted from user intent."""

from typing import Literal

from pydantic import BaseModel, Field


class InfrastructureSpec(BaseModel):
    """The typed contract passed between V1 planning components."""

    source_request: str = Field(min_length=10, description="Original user requirement.")
    application: str | None = Field(default=None, description="Application framework or runtime.")
    containerized: bool = False
    database: str | None = None
    expected_users_per_day: int | None = Field(default=None, ge=1)
    budget_monthly_usd: float | None = Field(default=None, ge=0)
    security_level: Literal["standard", "high"] = "standard"
    preferred_region: str | None = None
    extraction_warnings: list[str] = Field(default_factory=list)
    provenance: Literal["heuristic_prototype", "llm_structured_output"] = "heuristic_prototype"


class CostBreakdown(BaseModel):
    compute: float
    database: float
    storage: float
    networking: float
    total: float
    currency: Literal["USD"] = "USD"
    source: str = "Prototype pricing dataset — demo estimate, not live billing data"


class ProviderOption(BaseModel):
    provider: Literal["aws", "azure", "gcp"]
    display_name: str
    suggested_services: list[str]
    fit_score: int = Field(ge=0, le=100)
    cost: CostBreakdown
    within_budget: bool | None = None
    rationale: str


class SecurityFinding(BaseModel):
    rule_id: str
    severity: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
    issue: str
    explanation: str
    recommendation: str
    finding_type: Literal["risk_detected", "required_control", "limitation"]


class ArchitectureRecommendation(BaseModel):
    provider: Literal["aws", "azure", "gcp"]
    provider_name: str
    components: list[str]
    diagram: str
    decision_factors: list[str]
    tradeoffs: list[str]
    disclaimer: str


class AnalysisResult(BaseModel):
    analysis_id: str
    requirements: InfrastructureSpec
    cloud_options: list[ProviderOption]
    security_findings: list[SecurityFinding]
    recommendation: ArchitectureRecommendation
    explanation: str
    terraform_status: Literal["PENDING_ARCHITECTURE_APPROVAL", "GENERATED"]
    deployment_status: Literal["DISABLED_IN_V1"] = "DISABLED_IN_V1"


class TerraformArtifact(BaseModel):
    analysis_id: str
    status: Literal["GENERATED"] = "GENERATED"
    message: str
    files: dict[str, str]

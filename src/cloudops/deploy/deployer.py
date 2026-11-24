"""Plan-only deployment guardrail."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DeploymentResult:
    status: str
    simulated: bool
    message: str


def deploy(approved: bool, allow_real_deploy: bool) -> DeploymentResult:
    if not approved:
        return DeploymentResult("BLOCKED", True, "Deployment approval is required.")
    if not allow_real_deploy:
        return DeploymentResult("PLAN_ONLY", True, "SIMULATED: real apply is disabled by ALLOW_REAL_DEPLOY.")
    return DeploymentResult("BLOCKED", True, "Real AWS deployment is intentionally not implemented in this demo.")

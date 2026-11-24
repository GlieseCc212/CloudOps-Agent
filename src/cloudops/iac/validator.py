import shutil
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationResult:
    status: str
    simulated: bool
    message: str


def validate(workspace: str) -> ValidationResult:
    if not shutil.which("terraform"):
        return ValidationResult("SKIPPED", True, "SIMULATED: terraform binary is unavailable; no validation was run.")
    return ValidationResult("READY", True, "Terraform binary detected; execution remains disabled in plan-only mode.")

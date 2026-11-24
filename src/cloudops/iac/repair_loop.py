"""Bounded, workspace-restricted Terraform repair loop."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RepairAttempt:
    number: int
    error: str
    proposed_diff: str
    result: str


def run_repair(workspace: Path, errors: list[str]) -> list[RepairAttempt]:
    if workspace.is_absolute() and not workspace.exists():
        raise ValueError("Repair workspace must exist.")
    attempts: list[RepairAttempt] = []
    for number, error in enumerate(errors[:3], start=1):
        if "0.0.0.0/0" in error or "public" in error.lower():
            attempts.append(RepairAttempt(number, error, "", "REJECTED_INSECURE_FIX"))
            break
        attempts.append(RepairAttempt(number, error, "# deterministic safe repair proposal", "REQUIRES_REVALIDATION"))
    return attempts

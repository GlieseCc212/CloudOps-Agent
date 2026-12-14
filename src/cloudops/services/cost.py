from dataclasses import dataclass

from cloudops.schemas.infrastructure import InfraSpec


SNAPSHOT = {"AWS": (24.0, 28.0, 4.0, 8.0), "Azure": (26.0, 31.0, 4.0, 8.0), "GCP": (22.0, 29.0, 4.0, 7.0)}


@dataclass(frozen=True)
class CostEstimate:
    provider: str
    compute: float
    database: float
    storage: float
    network: float
    total: float
    source: str = "ESTIMATED SNAPSHOT"


def estimate(provider: str, spec: InfraSpec) -> CostEstimate:
    base = SNAPSHOT[provider]
    multiplier = max((spec.expected_users_per_day or 1000) / 5000, 0.2)
    compute = round(base[0] * multiplier, 2)
    database = round(base[1] * (0.8 + 0.2 * multiplier), 2) if spec.database else 0.0
    storage = base[2]
    network = round(base[3] * multiplier, 2)
    values = (compute, database, storage, network)
    return CostEstimate(provider, *values, round(sum(values), 2))


def is_free_tier_eligible(spec: InfraSpec, request: str = "") -> bool:
    lower = request.lower()
    wants_free = spec.budget_monthly_usd == 0 or any(
        tok in lower for tok in ("free tier", "always free", "free service", "zero cost", "no cost", "$0", "free hosting")
    )
    free_db_ok = spec.database in (None, "Firestore", "DynamoDB", "SQLite", "JSON")
    return wants_free and free_db_ok and (spec.expected_users_per_day or 1000) <= 5000


def estimate_for_request(provider: str, spec: InfraSpec, request: str = "") -> CostEstimate:
    if is_free_tier_eligible(spec, request):
        labels = {
            "GCP": "GCP ALWAYS FREE TIER (Cloud Run + Firestore/JSON)",
            "Azure": "AZURE FREE GRANT (Container Apps)",
            "AWS": "AWS 12-MONTH FREE TIER (Lambda / Micro)",
        }
        return CostEstimate(provider, 0.0, 0.0, 0.0, 0.0, 0.0, source=labels.get(provider, "FREE TIER"))
    return estimate(provider, spec)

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
    values = (round(base[0] * multiplier, 2), round(base[1] * (0.8 + .2 * multiplier), 2), base[2], round(base[3] * multiplier, 2))
    return CostEstimate(provider, *values, round(sum(values), 2))

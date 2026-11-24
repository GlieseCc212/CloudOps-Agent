"""Deterministic monthly estimate calculation."""

from app.models.infrastructure import CostBreakdown, InfrastructureSpec
from app.pricing.pricing_data import DEMO_PRICING, DEMO_PRICING_SOURCE


class CostAgent:
    """Calculate repeatable demo estimates from a versioned local dataset."""

    def estimate(self, provider: str, spec: InfrastructureSpec) -> CostBreakdown:
        if provider not in DEMO_PRICING:
            raise ValueError(f"No prototype pricing is available for provider '{provider}'.")
        base = DEMO_PRICING[provider]
        traffic_multiplier = max((spec.expected_users_per_day or 1000) / 5000, 0.2)
        compute = round(base["compute"] * traffic_multiplier, 2)
        database = round(base["database"] * (0.8 + 0.2 * traffic_multiplier), 2)
        storage = base["storage"]
        networking = round(base["networking"] * traffic_multiplier, 2)
        return CostBreakdown(
            compute=compute,
            database=database,
            storage=storage,
            networking=networking,
            total=round(compute + database + storage + networking, 2),
            source=DEMO_PRICING_SOURCE,
        )

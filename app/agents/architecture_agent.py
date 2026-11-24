"""Evidence-constrained architecture selection for the V1 comparison."""

from app.models.infrastructure import ArchitectureRecommendation, InfrastructureSpec, ProviderOption


class ArchitectureAgent:
    """Select a feasible option using explicit prototype evaluation criteria."""

    def recommend(self, spec: InfrastructureSpec, options: list[ProviderOption]) -> ArchitectureRecommendation:
        feasible = [option for option in options if option.within_budget is not False] or options
        # Fit is the primary criterion. Cost is the deterministic tie-breaker, avoiding
        # an unsupported claim that the least expensive provider is universally best.
        selected = sorted(feasible, key=lambda item: (-item.fit_score, item.cost.total))[0]
        security_factor = "High-security controls are included for the private database and HTTPS ingress." if spec.security_level == "high" else "Baseline private-database and HTTPS controls are included."
        components = ["Internet", "HTTPS Load Balancer", "Managed Container Service", "Private PostgreSQL"]
        return ArchitectureRecommendation(
            provider=selected.provider,
            provider_name=selected.display_name,
            components=components,
            diagram="Internet\n  ↓\nHTTPS Load Balancer\n  ↓\nFastAPI Container Service\n  ↓\nPrivate PostgreSQL",
            decision_factors=[
                f"{selected.display_name} has the highest prototype service-fit score ({selected.fit_score}/100).",
                f"The deterministic demo estimate is ${selected.cost.total:.2f}/month.",
                security_factor,
                "The design uses managed services to reduce server-management overhead.",
            ],
            tradeoffs=[
                "Managed services simplify operations but can cost more than a single self-managed VM.",
                "The prototype dataset is illustrative; real provider pricing and regional limits must be checked before deployment.",
            ],
            disclaimer="Recommended based on the supplied requirements and the prototype's evaluation criteria; this is not an objectively best cloud provider.",
        )

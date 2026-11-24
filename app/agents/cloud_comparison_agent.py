"""Compare catalogued provider services against a typed specification."""

from app.agents.cost_agent import CostAgent
from app.models.infrastructure import InfrastructureSpec, ProviderOption
from app.providers.catalog import PROVIDERS, suggested_services


class CloudComparisonAgent:
    def __init__(self, cost_agent: CostAgent) -> None:
        self.cost_agent = cost_agent

    def compare(self, spec: InfrastructureSpec) -> list[ProviderOption]:
        options: list[ProviderOption] = []
        for provider in PROVIDERS:
            cost = self.cost_agent.estimate(provider.key, spec)
            within_budget = cost.total <= spec.budget_monthly_usd if spec.budget_monthly_usd is not None else None
            rationale = "Maps the requested container workload, managed PostgreSQL, and HTTPS entry point to managed services."
            options.append(ProviderOption(
                provider=provider.key,  # type: ignore[arg-type]
                display_name=provider.name,
                suggested_services=suggested_services(provider, spec),
                fit_score=provider.base_fit_score,
                cost=cost,
                within_budget=within_budget,
                rationale=rationale,
            ))
        return options

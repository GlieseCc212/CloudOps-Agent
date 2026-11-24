"""Create concise, evidence-based explanations without hidden reasoning traces."""

from app.models.infrastructure import ArchitectureRecommendation, InfrastructureSpec, ProviderOption


class ExplanationAgent:
    def explain(self, spec: InfrastructureSpec, recommendation: ArchitectureRecommendation, options: list[ProviderOption]) -> str:
        selected = next(option for option in options if option.provider == recommendation.provider)
        budget_sentence = (
            f"Its ${selected.cost.total:.2f}/month prototype estimate is within the stated ${spec.budget_monthly_usd:.2f} budget."
            if spec.budget_monthly_usd is not None and selected.within_budget
            else f"Its deterministic prototype estimate is ${selected.cost.total:.2f}/month."
        )
        app = spec.application or "application"
        database = spec.database or "data layer"
        return (
            f"The recommendation uses {recommendation.provider_name} managed services for the {app} workload and {database}. "
            f"A load balancer accepts HTTPS traffic, the container service runs the application, and the database remains private. "
            f"{budget_sentence} The selection prioritizes service fit first and uses cost as a tie-breaker, rather than claiming the cheapest option is always best."
        )

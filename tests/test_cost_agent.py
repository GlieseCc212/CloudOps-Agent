from app.agents.cost_agent import CostAgent
from app.models.infrastructure import InfrastructureSpec


def test_cost_agent_returns_repeatable_aws_breakdown() -> None:
    spec = InfrastructureSpec(source_request="Deploy FastAPI for 5000 users per day.", expected_users_per_day=5000)

    estimate = CostAgent().estimate("aws", spec)

    assert estimate.compute == 24.0
    assert estimate.database == 28.0
    assert estimate.storage == 4.0
    assert estimate.networking == 8.0
    assert estimate.total == 64.0
    assert "not live billing data" in estimate.source

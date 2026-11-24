from app.agents.cloud_comparison_agent import CloudComparisonAgent
from app.agents.cost_agent import CostAgent
from app.models.infrastructure import InfrastructureSpec


def test_cloud_comparison_returns_all_three_providers() -> None:
    spec = InfrastructureSpec(source_request="Dockerized FastAPI with PostgreSQL for 5000 users per day and $100/month.", containerized=True, database="PostgreSQL", expected_users_per_day=5000, budget_monthly_usd=100)

    options = CloudComparisonAgent(CostAgent()).compare(spec)

    assert [option.provider for option in options] == ["aws", "azure", "gcp"]
    assert all(option.within_budget is True for option in options)
    assert all(len(option.suggested_services) == 3 for option in options)

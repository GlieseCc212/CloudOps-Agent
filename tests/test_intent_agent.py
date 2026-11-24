from app.agents.intent_agent import IntentAgent


DEMO_REQUEST = "I want to deploy my Dockerized FastAPI application with PostgreSQL for 5000 users per day with a budget of $100/month and good security."


def test_intent_agent_extracts_demo_requirements() -> None:
    spec = IntentAgent().extract(DEMO_REQUEST)

    assert spec.application == "FastAPI"
    assert spec.containerized is True
    assert spec.database == "PostgreSQL"
    assert spec.expected_users_per_day == 5000
    assert spec.budget_monthly_usd == 100
    assert spec.security_level == "high"
    assert spec.provenance == "heuristic_prototype"

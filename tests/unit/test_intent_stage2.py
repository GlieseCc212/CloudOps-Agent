from cloudops.agents.intent import IntentAgent
from cloudops.llm.fake import FakeLLMClient


def test_intent_agent_returns_validated_spec() -> None:
    client = FakeLLMClient({"application": "FastAPI", "containerized": True, "database": "PostgreSQL", "expected_users_per_day": 5000, "budget_monthly_usd": 100})
    spec = IntentAgent(client).extract("Deploy Dockerized FastAPI and PostgreSQL for 5000 users/day at $100/month.")
    assert spec.application == "FastAPI"
    assert spec.missing_questions() == []


def test_missing_fields_create_questions_instead_of_guesses() -> None:
    spec = IntentAgent(FakeLLMClient({"application": "FastAPI"})).extract("Please deploy my FastAPI application.")
    assert {question.field for question in spec.missing_questions()} == {"expected_users_per_day", "budget_monthly_usd"}

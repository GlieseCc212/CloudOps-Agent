import json

from cloudops.llm.base import LLMClient
from cloudops.schemas.infrastructure import InfraSpec


class IntentAgent:
    def __init__(self, client: LLMClient) -> None:
        self.client = client

    def extract(self, request: str) -> InfraSpec:
        if len(request.strip()) < 10:
            raise ValueError("Please provide a little more detail about the application to deploy.")
        prompt = "Extract only JSON fields: application, containerized, database, expected_users_per_day, budget_monthly_usd, security_level, availability. If unknown use null. Request: " + request
        return InfraSpec.model_validate(self.client.generate_json(prompt))

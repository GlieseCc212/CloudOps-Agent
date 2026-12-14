"""Deterministic LLM fake for tests; it never accesses an external model."""

from typing import Any

from cloudops.llm.base import LLMClient


class FakeLLMClient(LLMClient):
    def __init__(self, response: dict[str, Any] | None = None, text_response: str = "Fake grounded response.") -> None:
        self.response = response or {"status": "fake"}
        self.text_response = text_response
        self.prompts: list[str] = []

    def generate_json(self, prompt: str) -> dict[str, Any]:
        self.prompts.append(prompt)
        return self.response.copy()

    def generate_text(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.text_response

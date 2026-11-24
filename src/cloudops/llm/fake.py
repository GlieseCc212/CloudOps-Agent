"""Deterministic LLM fake for tests; it never accesses an external model."""

from typing import Any

from cloudops.llm.base import LLMClient


class FakeLLMClient(LLMClient):
    def __init__(self, response: dict[str, Any] | None = None) -> None:
        self.response = response or {"status": "fake"}
        self.prompts: list[str] = []

    def generate_json(self, prompt: str) -> dict[str, Any]:
        self.prompts.append(prompt)
        return self.response.copy()

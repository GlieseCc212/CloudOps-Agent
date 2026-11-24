"""Interface that prevents LLM details leaking into deterministic services."""

from abc import ABC, abstractmethod
from typing import Any


class LLMClient(ABC):
    @abstractmethod
    def generate_json(self, prompt: str) -> dict[str, Any]:
        """Return validated structured candidate output; callers must validate it."""

"""Interface that prevents LLM details leaking into deterministic services."""

from abc import ABC, abstractmethod
from typing import Any


class LLMClient(ABC):
    @abstractmethod
    def generate_json(self, prompt: str) -> dict[str, Any]:
        """Return validated structured candidate output; callers must validate it."""

    def generate_text(self, prompt: str) -> str:
        """Return a grounded text response for chat collaboration."""
        raise NotImplementedError("Text generation is not supported by this LLM client.")

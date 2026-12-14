"""Google Gemini adapter. Tests use FakeLLMClient instead."""

import json
import re
from typing import Any

from cloudops.llm.base import LLMClient

_FALLBACK_MODEL = "gemini-3.5-flash-lite"


class GeminiLLMClient(LLMClient):
    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required to enable live Gemini extraction.")
        from google import genai

        self.client = genai.Client(api_key=api_key)
        self.model = model

    def _call_model(self, contents: str, config: dict[str, Any] | None = None):
        try:
            return self.client.models.generate_content(model=self.model, contents=contents, config=config)
        except Exception as exc:
            if "404" in str(exc) and self.model != _FALLBACK_MODEL:
                self.model = _FALLBACK_MODEL
                return self.client.models.generate_content(model=self.model, contents=contents, config=config)
            raise

    def generate_json(self, prompt: str) -> dict[str, Any]:
        instruction = (
            f"{prompt}\n\n"
            "Rules:\n"
            "- Return ONLY a single valid JSON object with keys: application, containerized, database, "
            "expected_users_per_day, budget_monthly_usd, security_level, availability.\n"
            "- If a generic phrase like 'backend API' or 'app' is used without naming a runtime/framework "
            "(e.g., FastAPI, Django, Node.js, React, Go), set application to null.\n"
            "- Never guess numbers: if traffic or budget is not explicitly stated, set expected_users_per_day "
            "or budget_monthly_usd to null.\n"
            "- expected_users_per_day must be an integer >= 1 or null; budget_monthly_usd must be a number >= 0 or null; "
            "containerized must be boolean or null."
        )
        response = self._call_model(
            contents=instruction,
            config={"response_mime_type": "application/json"},
        )
        raw = (response.text or "").strip()
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE | re.DOTALL).strip()
        return json.loads(raw)

    def generate_text(self, prompt: str) -> str:
        response = self._call_model(contents=prompt)
        return (response.text or "").strip()

"""Google Gemini adapter. Tests use FakeLLMClient instead."""

import json
from typing import Any

from cloudops.llm.base import LLMClient


class GeminiLLMClient(LLMClient):
    def __init__(self, api_key: str, model: str) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required to enable live Gemini extraction.")
        from google import genai
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate_json(self, prompt: str) -> dict[str, Any]:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt + " Return a JSON object only.",
            config={"response_mime_type": "application/json"},
        )
        return json.loads(response.text)

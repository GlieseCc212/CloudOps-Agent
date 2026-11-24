"""HTTP request models for V1 planning operations."""

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    request: str = Field(min_length=10, max_length=4000, description="Natural-language infrastructure request.")

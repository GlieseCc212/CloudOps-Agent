"""Health-check response schema."""

from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """The minimal, non-sensitive API health response."""

    status: Literal["ok"] = Field(description="Whether the API process is responding.")
    service: str = Field(description="Configured service name.")
    environment: str = Field(description="Configured runtime environment.")

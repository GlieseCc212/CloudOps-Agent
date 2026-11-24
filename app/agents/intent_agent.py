"""Requirement extraction with a deterministic V1 fallback.

The interface deliberately isolates extraction so an LLM structured-output adapter can
replace the heuristic implementation in a later milestone without changing consumers.
"""

import re

from app.models.infrastructure import InfrastructureSpec


class IntentAgent:
    """Extract a normalized infrastructure specification from a short request."""

    def extract(self, request: str) -> InfrastructureSpec:
        normalized = request.strip()
        if len(normalized) < 10:
            raise ValueError("Please describe the application and at least one infrastructure need.")

        lower = normalized.lower()
        application = "FastAPI" if "fastapi" in lower else None
        database = "PostgreSQL" if any(token in lower for token in ("postgresql", "postgres")) else None
        containerized = any(token in lower for token in ("docker", "container", "containerized"))
        users = self._extract_users(lower)
        budget = self._extract_budget(lower)
        security_level = "high" if any(token in lower for token in ("good security", "high security", "secure", "security")) else "standard"
        warnings: list[str] = []
        if application is None:
            warnings.append("Application framework was not recognized; it can be refined in the next iteration.")
        if database is None:
            warnings.append("No database was recognized; the recommendation omits a database-specific mapping.")
        if users is None:
            warnings.append("Traffic was not provided; prototype baseline sizing was used.")
        if budget is None:
            warnings.append("No monthly budget was provided; provider options are not budget-filtered.")

        return InfrastructureSpec(
            source_request=normalized,
            application=application,
            containerized=containerized,
            database=database,
            expected_users_per_day=users,
            budget_monthly_usd=budget,
            security_level=security_level,
            extraction_warnings=warnings,
        )

    @staticmethod
    def _extract_users(text: str) -> int | None:
        match = re.search(r"(?:around |about |approximately )?(\d[\d,]*)\s*(?:users?|user visits?)\s*(?:per|a|/)\s*day", text)
        return int(match.group(1).replace(",", "")) if match else None

    @staticmethod
    def _extract_budget(text: str) -> float | None:
        patterns = (r"\$\s*(\d+(?:\.\d+)?)\s*(?:/|per)?\s*(?:month|monthly|mo)", r"budget[^\d$]*\$?\s*(\d+(?:\.\d+)?)")
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return float(match.group(1))
        return None

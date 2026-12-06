"""Deterministic natural-language intent extractor used when live Gemini is disabled."""

from __future__ import annotations

import re
from typing import Any

from cloudops.llm.base import LLMClient
from cloudops.schemas.infrastructure import InfraSpec


_APP_PATTERNS: tuple[tuple[str, str], ...] = (
    ("fastapi", "FastAPI"),
    ("django", "Django"),
    ("flask", "Flask"),
    ("next.js", "Next.js"),
    ("nextjs", "Next.js"),
    ("node.js", "Node.js"),
    ("nodejs", "Node.js"),
    ("express", "Express"),
    ("spring boot", "Spring Boot"),
    ("spring", "Spring"),
    ("react", "React Web App"),
    ("golang", "Go"),
    ("python", "Python"),
    ("web-app", "Web App"),
    ("web app", "Web App"),
)

_DB_PATTERNS: tuple[tuple[str, str], ...] = (
    ("postgresql", "PostgreSQL"),
    ("postgres", "PostgreSQL"),
    ("mysql", "MySQL"),
    ("mariadb", "MariaDB"),
    ("mongodb", "MongoDB"),
    ("mongo", "MongoDB"),
    ("redis", "Redis"),
    ("dynamodb", "DynamoDB"),
)


class HeuristicLLMClient(LLMClient):
    """Extract normalized InfraSpec JSON deterministically without external API calls."""

    def generate_json(self, prompt: str) -> dict[str, Any]:
        marker = "Request:"
        raw_request = prompt.split(marker, 1)[1].strip() if marker in prompt else prompt.strip()
        lower = raw_request.lower()

        application = self._match_first(lower, _APP_PATTERNS)
        database = self._match_first(lower, _DB_PATTERNS)
        containerized: bool | None = None
        if any(tok in lower for tok in ("docker", "container", "containerized", "fargate", "ecs", "cloud run", "kubernetes", "k8s")):
            containerized = True
        elif any(tok in lower for tok in ("serverless", "lambda", "cloud functions")):
            containerized = False

        users = self._extract_users(lower)
        budget = self._extract_budget(lower)

        security_level: str | None = None
        if any(tok in lower for tok in ("fedramp", "hipaa", "soc2", "pci", "regulated", "high security", "good security", "strict", "tight ingress", "tls", "https", "secure")):
            security_level = "high"
        elif application or users or budget:
            security_level = "standard"

        availability: str | None = None
        if any(tok in lower for tok in ("99.99", "multi-az", "multiaz", "high availability", "failover", "ha ", "regulated")):
            availability = "high"
        elif application or users or budget:
            availability = "standard"

        return {
            "application": application,
            "containerized": containerized,
            "database": database,
            "expected_users_per_day": users,
            "budget_monthly_usd": budget,
            "security_level": security_level,
            "availability": availability,
        }

    @staticmethod
    def _match_first(text: str, patterns: tuple[tuple[str, str], ...]) -> str | None:
        for token, canonical in patterns:
            if token in text:
                return canonical
        return None

    @staticmethod
    def _extract_users(text: str) -> int | None:
        patterns = (
            r"(?:around |about |approximately )?(\d[\d,]*)\s*k\s*(?:users?|requests?|req)\s*(?:per|a|/)\s*day",
            r"(?:around |about |approximately )?(\d[\d,]*)\s*(?:users?|user visits?|requests?|req)\s*(?:per|a|/)\s*day",
            r"(\d[\d,]*)\s*daily\s*(?:users?|requests?)",
        )
        for idx, pattern in enumerate(patterns):
            match = re.search(pattern, text)
            if match:
                value = int(match.group(1).replace(",", ""))
                return value * 1000 if idx == 0 else value
        return None

    @staticmethod
    def _extract_budget(text: str) -> float | None:
        patterns = (
            r"\$\s*(\d+(?:\.\d+)?)\s*(?:/|per)?\s*(?:month|monthly|mo)?",
            r"budget[^\d$]*\$?\s*(\d+(?:\.\d+)?)",
            r"under\s*\$?\s*(\d+(?:\.\d+)?)\s*(?:usd|dollars|/mo|/month)?",
        )
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return float(match.group(1))
        return None


def extract_security_config(request: str, spec: InfraSpec, scenario_id: str | None = None) -> tuple[dict[str, object], list[str]]:
    """Derive deterministic security engine inputs and any initial IaC policy errors from the request."""
    lower = request.lower()
    database_public = bool(re.search(r"public\s+(?:database|postgres|postgresql|mysql|rds|db)", lower))
    open_world = bool(re.search(r"0\.0\.0\.0/0|open firewall|all ports", lower))
    port_80_bug = scenario_id == "aws-repair" or "bug injection" in lower or "port 80" in lower or "http only" in lower
    unencrypted_bug = scenario_id == "aws-repair" or "unencrypted" in lower or "no encryption" in lower

    public_ports: list[int] = [443]
    if open_world:
        public_ports = [22, 80, 443, 5432]
    elif port_80_bug:
        public_ports = [80, 443]

    https_enabled = not port_80_bug and ("http only" not in lower)
    encryption_enabled = not unencrypted_bug
    backups_enabled = bool(spec.database) and ("no backup" not in lower)

    config: dict[str, object] = {
        "database_public": database_public,
        "public_ports": public_ports,
        "encryption": encryption_enabled,
        "https": https_enabled,
        "backups": backups_enabled,
    }

    repair_errors: list[str] = []
    if open_world:
        repair_errors.append("Security group opens 0.0.0.0/0 on non-HTTPS ports")
    if database_public:
        repair_errors.append("Database subnet is marked public")
    if port_80_bug:
        repair_errors.append("ALB ingress listener exposes port 80 without TLS 443 redirect")
    if unencrypted_bug:
        repair_errors.append("S3 asset bucket server-side encryption is missing")

    return config, repair_errors

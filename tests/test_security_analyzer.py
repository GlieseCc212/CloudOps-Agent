from app.models.infrastructure import InfrastructureSpec
from app.security.rules import SecurityAnalyzer


def test_security_rules_detect_open_firewall_language() -> None:
    spec = InfrastructureSpec(source_request="Deploy FastAPI with PostgreSQL and open firewall 0.0.0.0/0.")

    findings = SecurityAnalyzer().analyze(spec)

    assert any(finding.rule_id == "NET-OPEN-001" and finding.severity == "CRITICAL" for finding in findings)
    assert any(finding.rule_id == "DB-PRIVATE-001" for finding in findings)

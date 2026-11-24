from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    issue: str
    remediation: str


def analyze(config: dict[str, object]) -> list[Finding]:
    findings: list[Finding] = []
    if config.get("database_public"):
        findings.append(Finding("DB-001", "CRITICAL", "Database is publicly accessible", "Place the database in private subnets."))
    if config.get("public_ports") and any(port not in (80, 443) for port in config["public_ports"]):
        findings.append(Finding("NET-001", "HIGH", "Non-HTTP(S) port open to the world", "Restrict ingress to required HTTPS traffic."))
    if not config.get("encryption", False):
        findings.append(Finding("ENC-001", "HIGH", "Storage encryption is missing", "Enable encryption at rest."))
    if not config.get("https", False):
        findings.append(Finding("TLS-001", "HIGH", "HTTPS is missing", "Terminate TLS and redirect HTTP."))
    if not config.get("backups", False):
        findings.append(Finding("BAK-001", "MEDIUM", "Backups are disabled", "Enable managed database backups."))
    return findings

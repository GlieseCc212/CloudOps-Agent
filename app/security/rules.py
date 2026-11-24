"""Deterministic V1 security rules.

These recommendations assess the proposed plan, not a deployed cloud account.
"""

import re

from app.models.infrastructure import InfrastructureSpec, SecurityFinding


class SecurityAnalyzer:
    def analyze(self, spec: InfrastructureSpec) -> list[SecurityFinding]:
        findings: list[SecurityFinding] = [
            SecurityFinding(
                rule_id="DB-PRIVATE-001", severity="HIGH", finding_type="required_control",
                issue="Managed PostgreSQL must not be publicly accessible.",
                explanation="A public database increases the attack surface and is unnecessary for an application-tier connection.",
                recommendation="Place PostgreSQL in private subnets and permit access only from the application security group.",
            ),
            SecurityFinding(
                rule_id="NET-HTTPS-001", severity="MEDIUM", finding_type="required_control",
                issue="Public application traffic must use HTTPS.",
                explanation="Unencrypted HTTP can expose credentials and application data in transit.",
                recommendation="Terminate TLS at the load balancer and redirect HTTP to HTTPS.",
            ),
            SecurityFinding(
                rule_id="DATA-ENC-001", severity="MEDIUM", finding_type="required_control",
                issue="Database storage and backups require encryption.",
                explanation="Encryption at rest reduces exposure if storage media or backups are accessed improperly.",
                recommendation="Enable provider-managed encryption for the database and backups.",
            ),
        ]
        request = spec.source_request.lower()
        if re.search(r"0\.0\.0\.0/0|open firewall|all ports", request):
            findings.append(SecurityFinding(
                rule_id="NET-OPEN-001", severity="CRITICAL", finding_type="risk_detected",
                issue="The request indicates unrestricted network access.",
                explanation="An unrestricted firewall rule can expose services to the entire internet.",
                recommendation="Allow only port 443 to the load balancer and narrowly scope all other rules.",
            ))
        if re.search(r"public (database|postgres|storage|bucket)", request):
            findings.append(SecurityFinding(
                rule_id="PUBLIC-RESOURCE-001", severity="CRITICAL", finding_type="risk_detected",
                issue="The request indicates a public data resource.",
                explanation="Public data services can expose sensitive application data.",
                recommendation="Keep data resources private and use authenticated application access.",
            ))
        findings.append(SecurityFinding(
            rule_id="V1-LIMIT-001", severity="INFO", finding_type="limitation",
            issue="No deployed cloud configuration was inspected.",
            explanation="V1 evaluates the proposed plan using local rules; it does not query cloud APIs.",
            recommendation="Run IaC and cloud-configuration checks before real deployment in the next milestone.",
        ))
        return findings

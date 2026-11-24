from cloudops.services.security import analyze


def test_security_detects_bad_configuration() -> None:
    findings = analyze({"database_public": True, "public_ports": [5432], "encryption": False, "https": False, "backups": False})
    assert {item.severity for item in findings} == {"CRITICAL", "HIGH", "MEDIUM"}

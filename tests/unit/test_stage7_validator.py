from cloudops.iac.validator import validate


def test_validator_never_claims_real_success_without_execution() -> None:
    result = validate(".")
    assert result.status in {"SKIPPED", "READY"}
    assert result.simulated is True

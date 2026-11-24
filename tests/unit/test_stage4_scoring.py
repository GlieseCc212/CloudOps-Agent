from cloudops.schemas.infrastructure import InfraSpec
from cloudops.services.cost import estimate
from cloudops.services.scoring import score


def test_cost_snapshot_and_non_cheapest_winner() -> None:
    spec = InfraSpec(expected_users_per_day=5000)
    gcp, aws = estimate("GCP", spec), estimate("AWS", spec)
    assert gcp.total < aws.total
    assert score(aws, 100, fit=99) > score(gcp, 100, fit=70)

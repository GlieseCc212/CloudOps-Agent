from cloudops.deploy.deployer import deploy


def test_deployment_defaults_to_plan_only() -> None:
    assert deploy(True, False).status == "PLAN_ONLY"
    assert deploy(False, True).status == "BLOCKED"

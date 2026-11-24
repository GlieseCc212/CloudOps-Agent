import pytest

from cloudops.approvals.state import ApprovalState


def test_approval_gates_are_ordered() -> None:
    state = ApprovalState()
    with pytest.raises(ValueError):
        state.approve_deployment()
    state.approve_architecture()
    state.approve_deployment()
    assert state.deployment_approved

from cloudops.memory.store import HistoryStore
from cloudops.monitoring.simulated import optimization_recommendation


def test_memory_and_simulated_optimization() -> None:
    store = HistoryStore(); store.set_preference("provider", "AWS")
    assert store.get_preference("provider") == "AWS"
    assert optimization_recommendation(8)["approval_required"] is True

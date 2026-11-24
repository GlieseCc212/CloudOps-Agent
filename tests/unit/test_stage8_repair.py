from pathlib import Path

from cloudops.iac.repair_loop import run_repair


def test_repair_loop_is_capped_at_three_attempts(tmp_path: Path) -> None:
    assert len(run_repair(tmp_path, ["syntax error"] * 4)) == 3


def test_repair_loop_rejects_insecure_fix(tmp_path: Path) -> None:
    assert run_repair(tmp_path, ["open 0.0.0.0/0"])[0].result == "REJECTED_INSECURE_FIX"

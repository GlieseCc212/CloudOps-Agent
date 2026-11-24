from pathlib import Path


def test_react_entry_mounts_the_dashboard() -> None:
    entry = Path("ui/src/main.tsx").read_text()
    app = Path("ui/src/pages/Home.tsx").read_text()
    assert "createRoot" in entry
    assert "CloudOps" in app

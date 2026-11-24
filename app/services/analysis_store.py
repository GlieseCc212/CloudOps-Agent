"""In-memory V1 analysis storage; replace with audited persistence later."""

from app.models.infrastructure import AnalysisResult


class AnalysisStore:
    def __init__(self) -> None:
        self._items: dict[str, AnalysisResult] = {}

    def save(self, result: AnalysisResult) -> AnalysisResult:
        self._items[result.analysis_id] = result
        return result

    def get(self, analysis_id: str) -> AnalysisResult | None:
        return self._items.get(analysis_id)

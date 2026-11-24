"""The V1 planning workflow connects typed component outputs."""

from uuid import uuid4

from app.agents.architecture_agent import ArchitectureAgent
from app.agents.cloud_comparison_agent import CloudComparisonAgent
from app.agents.cost_agent import CostAgent
from app.agents.explanation_agent import ExplanationAgent
from app.agents.intent_agent import IntentAgent
from app.models.infrastructure import AnalysisResult
from app.security.rules import SecurityAnalyzer


class PlanningWorkflow:
    """Orchestrate the non-destructive request-to-recommendation path."""

    def __init__(self) -> None:
        self.intent_agent = IntentAgent()
        self.cloud_agent = CloudComparisonAgent(cost_agent=CostAgent())
        self.security_analyzer = SecurityAnalyzer()
        self.architecture_agent = ArchitectureAgent()
        self.explanation_agent = ExplanationAgent()

    def run(self, user_request: str) -> AnalysisResult:
        requirements = self.intent_agent.extract(user_request)
        cloud_options = self.cloud_agent.compare(requirements)
        security_findings = self.security_analyzer.analyze(requirements)
        recommendation = self.architecture_agent.recommend(requirements, cloud_options)
        explanation = self.explanation_agent.explain(requirements, recommendation, cloud_options)
        return AnalysisResult(
            analysis_id=str(uuid4()),
            requirements=requirements,
            cloud_options=cloud_options,
            security_findings=security_findings,
            recommendation=recommendation,
            explanation=explanation,
            terraform_status="PENDING_ARCHITECTURE_APPROVAL",
        )

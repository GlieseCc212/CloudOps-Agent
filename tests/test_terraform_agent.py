from app.agents.terraform_agent import TerraformAgent
from app.orchestrator.workflow import PlanningWorkflow


def test_terraform_agent_generates_review_artifacts_after_workflow(tmp_path) -> None:
    result = PlanningWorkflow().run("Dockerized FastAPI with PostgreSQL for 5000 users per day and a $100/month budget.")

    artifact = TerraformAgent(tmp_path).generate(result)

    assert artifact.status == "GENERATED"
    assert set(artifact.files) == {"main.tf", "variables.tf", "outputs.tf", "README.md"}
    assert (tmp_path / result.analysis_id / "main.tf").exists()
    assert "aws_ecs_cluster" in (tmp_path / result.analysis_id / "main.tf").read_text()

from fastapi.testclient import TestClient

from app.main import app


DEMO_REQUEST = "I want to deploy my Dockerized FastAPI application with PostgreSQL for 5000 users per day with a budget of $100/month and good security."


def test_v1_request_to_approval_flow() -> None:
    client = TestClient(app)

    homepage = client.get("/")
    assert homepage.status_code == 200
    assert "CloudOps-Agent" in homepage.text

    analysis = client.post("/api/analyze", json={"request": DEMO_REQUEST})

    assert analysis.status_code == 200
    result = analysis.json()
    assert result["requirements"]["application"] == "FastAPI"
    assert len(result["cloud_options"]) == 3
    assert result["recommendation"]["provider"] == "aws"
    assert result["terraform_status"] == "PENDING_ARCHITECTURE_APPROVAL"

    approval = client.post(f"/api/analyses/{result['analysis_id']}/approve")

    assert approval.status_code == 200
    assert approval.json()["status"] == "GENERATED"
    assert set(approval.json()["files"]) == {"main.tf", "variables.tf", "outputs.tf", "README.md"}
    terraform_file = client.get(approval.json()["files"]["main.tf"])
    assert terraform_file.status_code == 200
    assert "aws_ecs_cluster" in terraform_file.text

from fastapi.testclient import TestClient

from cloudops.llm.fake import FakeLLMClient
from cloudops.main import app


def test_stage1_health_is_plan_only() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json()["deployment_mode"] == "plan-only"


def test_fake_llm_records_prompt_without_network_access() -> None:
    client = FakeLLMClient({"application": "FastAPI"})
    assert client.generate_json("extract requirements") == {"application": "FastAPI"}
    assert client.prompts == ["extract requirements"]

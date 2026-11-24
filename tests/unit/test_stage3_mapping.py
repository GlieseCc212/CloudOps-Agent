from cloudops.orchestrator.workflow import build_topology, map_providers
from cloudops.schemas.infrastructure import InfraSpec


def test_provider_mapping_and_topology() -> None:
    spec = InfraSpec(application="FastAPI", containerized=True, database="PostgreSQL")
    assert map_providers(spec)["AWS"] == ["ECS Fargate", "Application Load Balancer", "RDS PostgreSQL"]
    assert [node.id for node in build_topology(spec).nodes] == ["internet", "alb", "app", "database"]

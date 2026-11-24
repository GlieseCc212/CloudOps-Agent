"""Stable V1 provider capability catalog; replace with provider APIs later."""

from dataclasses import dataclass

from app.models.infrastructure import InfrastructureSpec


@dataclass(frozen=True)
class ProviderDefinition:
    key: str
    name: str
    container_service: str
    database_service: str
    load_balancer: str
    base_fit_score: int


PROVIDERS: tuple[ProviderDefinition, ...] = (
    ProviderDefinition("aws", "AWS", "ECS on Fargate", "Amazon RDS for PostgreSQL", "Application Load Balancer", 93),
    ProviderDefinition("azure", "Azure", "Azure Container Apps", "Azure Database for PostgreSQL", "Application Gateway", 90),
    ProviderDefinition("gcp", "Google Cloud", "Cloud Run", "Cloud SQL for PostgreSQL", "Cloud Load Balancing", 92),
)


def suggested_services(provider: ProviderDefinition, spec: InfrastructureSpec) -> list[str]:
    services = [provider.container_service]
    if spec.database:
        services.append(provider.database_service)
    services.append(provider.load_balancer)
    return services

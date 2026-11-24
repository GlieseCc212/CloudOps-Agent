from cloudops.providers.base import ProviderAdapter
from cloudops.schemas.infrastructure import InfraSpec


class StaticProvider(ProviderAdapter):
    def __init__(self, name: str, compute: str, database: str, ingress: str) -> None:
        self.name, self.compute, self.database, self.ingress = name, compute, database, ingress

    def map_services(self, spec: InfraSpec) -> list[str]:
        items = [self.compute, self.ingress]
        if spec.database:
            items.append(self.database)
        return items


AWS = StaticProvider("AWS", "ECS Fargate", "RDS PostgreSQL", "Application Load Balancer")
AZURE = StaticProvider("Azure", "Azure Container Apps", "Azure Database for PostgreSQL", "Application Gateway")
GCP = StaticProvider("GCP", "Cloud Run", "Cloud SQL for PostgreSQL", "Cloud Load Balancer")

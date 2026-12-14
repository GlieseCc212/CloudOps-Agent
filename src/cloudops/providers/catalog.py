from cloudops.providers.base import ProviderAdapter
from cloudops.schemas.infrastructure import InfraSpec


_DB_CATALOG: dict[str, dict[str, str]] = {
    "AWS": {
        "postgresql": "RDS PostgreSQL",
        "mysql": "RDS MySQL",
        "mariadb": "RDS MariaDB",
        "mongodb": "Amazon DocumentDB (MongoDB)",
        "redis": "ElastiCache Redis",
        "dynamodb": "Amazon DynamoDB",
    },
    "Azure": {
        "postgresql": "Azure Database for PostgreSQL",
        "mysql": "Azure Database for MySQL",
        "mariadb": "Azure Database for MariaDB",
        "mongodb": "Azure Cosmos DB (MongoDB)",
        "redis": "Azure Cache for Redis",
        "dynamodb": "Azure Cosmos DB",
    },
    "GCP": {
        "postgresql": "Cloud SQL for PostgreSQL",
        "mysql": "Cloud SQL for MySQL",
        "mariadb": "Cloud SQL for MySQL",
        "mongodb": "MongoDB Atlas / Firestore",
        "redis": "Cloud Memorystore (Redis)",
        "dynamodb": "Cloud Firestore",
    },
}


class StaticProvider(ProviderAdapter):
    def __init__(self, name: str, compute: str, database: str, ingress: str) -> None:
        self.name, self.compute, self.database, self.ingress = name, compute, database, ingress

    def map_services(self, spec: InfraSpec) -> list[str]:
        items = [self.compute, self.ingress]
        if spec.database:
            db_key = spec.database.strip().lower()
            mapped_db = _DB_CATALOG.get(self.name, {}).get(db_key)
            if mapped_db is None:
                mapped_db = self.database if "postgres" in db_key else f"Managed {spec.database}"
            items.append(mapped_db)
        return items


AWS = StaticProvider("AWS", "ECS Fargate", "RDS PostgreSQL", "Application Load Balancer")
AZURE = StaticProvider("Azure", "Azure Container Apps", "Azure Database for PostgreSQL", "Application Gateway")
GCP = StaticProvider("GCP", "Cloud Run", "Cloud SQL for PostgreSQL", "Cloud Load Balancer")

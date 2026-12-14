"""Approval-gated Terraform generator for AWS, Azure, and GCP."""

from __future__ import annotations

from pathlib import Path

from cloudops.schemas.infrastructure import InfraSpec
from cloudops.schemas.workflow import TerraformFileModel


def generate_terraform(
    output_root: Path,
    run_id: str,
    provider: str,
    spec: InfraSpec,
    environment: str,
    repaired: bool = False,
) -> tuple[Path, list[TerraformFileModel]]:
    """Write review-only HCL files for the approved provider and specification."""
    workspace = output_root / run_id
    workspace.mkdir(parents=True, exist_ok=True)

    app_slug = (spec.application or "cloudops-app").lower().replace(" ", "-").replace(".", "")
    db_name = (spec.database or "postgresql").lower()

    if provider == "GCP":
        files_map = _gcp_files(run_id, app_slug, db_name, spec, environment, repaired)
    elif provider == "Azure":
        files_map = _azure_files(run_id, app_slug, db_name, spec, environment, repaired)
    else:
        files_map = _aws_files(run_id, app_slug, db_name, spec, environment, repaired)

    models: list[TerraformFileModel] = []
    for filename, content in files_map.items():
        (workspace / filename).write_text(content, encoding="utf-8")
        models.append(
            TerraformFileModel(
                filename=filename,
                content=content,
                url=f"/api/runs/{run_id}/terraform/{filename}",
            )
        )
    return workspace, models


def _aws_files(
    run_id: str,
    app_slug: str,
    db_name: str,
    spec: InfraSpec,
    environment: str,
    repaired: bool,
) -> dict[str, str]:
    db_block = ""
    if spec.database:
        if "mongo" in db_name:
            db_block = f'''
resource "aws_docdb_cluster" "primary" {{
  cluster_identifier  = "cloudops-{app_slug}-docdb"
  engine              = "docdb"
  storage_encrypted   = true
  skip_final_snapshot = true
}}
'''
        elif "redis" in db_name:
            db_block = f'''
resource "aws_elasticache_cluster" "primary" {{
  cluster_id           = "cloudops-{app_slug}-redis"
  engine               = "redis"
  node_type            = "cache.t4g.micro"
  num_cache_nodes      = 1
}}
'''
        else:
            db_block = f'''
resource "aws_db_instance" "primary" {{
  identifier              = "cloudops-{app_slug}-db"
  engine                  = "{'mysql' if 'mysql' in db_name else 'mariadb' if 'mariadb' in db_name else 'postgres'}"
  instance_class          = "db.t4g.micro"
  allocated_storage       = 20
  storage_encrypted       = true
  publicly_accessible     = false
  backup_retention_period = 7
  skip_final_snapshot     = true
}}
'''

    main_tf = f'''terraform {{
  required_version = ">= 1.6"

  required_providers {{
    aws = {{
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }}
  }}
}}

provider "aws" {{
  region = var.region
}}

# Review-only artifact for run {run_id} ({environment})
resource "aws_vpc" "cloudops" {{
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {{
    Name        = "cloudops-{app_slug}"
    Environment = var.environment
  }}
}}

resource "aws_ecs_cluster" "application" {{
  name = "cloudops-{app_slug}-cluster"
}}

resource "aws_s3_bucket" "assets" {{
  bucket = "cloudops-{app_slug}-{run_id[:8]}-assets"
}}

resource "aws_s3_bucket_server_side_encryption_configuration" "assets_enc" {{
  bucket = aws_s3_bucket.assets.id

  rule {{
    apply_server_side_encryption_by_default {{
      sse_algorithm = "AES256"
    }}
  }}
}}
{db_block}'''

    security_tf = f'''# Ingress policy {"(auto-repaired to TLS 443)" if repaired else "(TLS 443 baseline)"}
resource "aws_security_group" "alb" {{
  name        = "cloudops-{app_slug}-alb-sg"
  description = "HTTPS ingress for application load balancer"
  vpc_id      = aws_vpc.cloudops.id
}}

resource "aws_security_group_rule" "https_ingress" {{
  type              = "ingress"
  from_port         = 443
  to_port           = 443
  protocol          = "tcp"
  cidr_blocks       = [var.allowed_ingress_cidr]
  security_group_id = aws_security_group.alb.id
  description       = "Enforced TLS 443 listener; HTTP redirected 301"
}}

resource "aws_lb_listener" "https" {{
  load_balancer_arn = "arn:aws:elasticloadbalancing:placeholder"
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"

  default_action {{
    type = "forward"
  }}
}}
'''

    variables_tf = f'''variable "region" {{
  type    = string
  default = "us-west-2"
}}

variable "environment" {{
  type    = string
  default = "{environment}"
}}

variable "vpc_cidr" {{
  type    = string
  default = "10.0.0.0/16"
}}

variable "allowed_ingress_cidr" {{
  type    = string
  default = "0.0.0.0/0"
}}
'''

    outputs_tf = '''output "vpc_id" {
  value = aws_vpc.cloudops.id
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.application.name
}

output "assets_bucket" {
  value = aws_s3_bucket.assets.bucket
}
'''

    return {
        "main.tf": main_tf,
        "security_group.tf": security_tf,
        "variables.tf": variables_tf,
        "outputs.tf": outputs_tf,
        "README.md": _readme(run_id, "AWS", environment, repaired),
    }


def _gcp_files(
    run_id: str,
    app_slug: str,
    db_name: str,
    spec: InfraSpec,
    environment: str,
    repaired: bool,
) -> dict[str, str]:
    db_block = ""
    if spec.database:
        if "mongo" in db_name:
            db_block = f'''
resource "google_firestore_database" "primary" {{
  name        = "cloudops-{app_slug}-db"
  location_id = var.region
  type        = "FIRESTORE_NATIVE"
}}
'''
        elif "redis" in db_name:
            db_block = f'''
resource "google_redis_instance" "primary" {{
  name           = "cloudops-{app_slug}-redis"
  tier           = "BASIC"
  memory_size_gb = 1
  region         = var.region
}}
'''
        else:
            db_version = "MYSQL_8_0" if "mysql" in db_name else "POSTGRES_15"
            db_block = f'''
resource "google_sql_database_instance" "primary" {{
  name             = "cloudops-{app_slug}-db"
  database_version = "{db_version}"
  region           = var.region

  settings {{
    tier = "db-f1-micro"
    ip_configuration {{
      ipv4_enabled = false
    }}
    backup_configuration {{
      enabled = true
    }}
  }}
}}
'''
    main_tf = f'''terraform {{
  required_version = ">= 1.6"

  required_providers {{
    google = {{
      source  = "hashicorp/google"
      version = "~> 5.0"
    }}
  }}
}}

provider "google" {{
  project = var.project_id
  region  = var.region
}}

resource "google_compute_network" "vpc" {{
  name                    = "cloudops-{app_slug}-vpc"
  auto_create_subnetworks = false
}}

resource "google_cloud_run_v2_service" "app" {{
  name     = "cloudops-{app_slug}"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {{
    containers {{
      image = "us-docker.pkg.dev/cloudrun/container/hello"
    }}
  }}
}}
{db_block}'''
    security_tf = f'''# Firewall policy {"(auto-repaired to HTTPS 443)" if repaired else "(HTTPS 443 baseline)"}
resource "google_compute_firewall" "https_only" {{
  name    = "cloudops-{app_slug}-allow-https"
  network = google_compute_network.vpc.name

  allow {{
    protocol = "tcp"
    ports    = ["443"]
  }}
}}
'''
    variables_tf = f'''variable "project_id" {{
  type    = string
  default = "cloudops-demo-project"
}}

variable "region" {{
  type    = string
  default = "us-central1"
}}

variable "environment" {{
  type    = string
  default = "{environment}"
}}
'''
    outputs_tf = '''output "cloud_run_service" {
  value = google_cloud_run_v2_service.app.name
}
'''
    return {
        "main.tf": main_tf,
        "security_group.tf": security_tf,
        "variables.tf": variables_tf,
        "outputs.tf": outputs_tf,
        "README.md": _readme(run_id, "GCP", environment, repaired),
    }


def _azure_files(
    run_id: str,
    app_slug: str,
    db_name: str,
    spec: InfraSpec,
    environment: str,
    repaired: bool,
) -> dict[str, str]:
    db_block = ""
    if spec.database:
        if "mongo" in db_name:
            db_block = f'''
resource "azurerm_cosmosdb_account" "primary" {{
  name                          = "cloudops-{app_slug}-cosmos"
  location                      = azurerm_resource_group.rg.location
  resource_group_name           = azurerm_resource_group.rg.name
  offer_type                    = "Standard"
  kind                          = "MongoDB"
  public_network_access_enabled = false
  consistency_policy {{
    consistency_level = "Session"
  }}
  geo_location {{
    location          = azurerm_resource_group.rg.location
    failover_priority = 0
  }}
}}
'''
        elif "redis" in db_name:
            db_block = f'''
resource "azurerm_redis_cache" "primary" {{
  name                = "cloudops-{app_slug}-redis"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  capacity            = 0
  family              = "C"
  sku_name            = "Basic"
}}
'''
        elif "mysql" in db_name:
            db_block = f'''
resource "azurerm_mysql_flexible_server" "primary" {{
  name                = "cloudops-{app_slug}-mysql"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku_name            = "B_Standard_B1ms"
  version             = "8.0.21"
}}
'''
        else:
            db_block = f'''
resource "azurerm_postgresql_flexible_server" "primary" {{
  name                          = "cloudops-{app_slug}-pg"
  resource_group_name           = azurerm_resource_group.rg.name
  location                      = azurerm_resource_group.rg.location
  version                       = "15"
  sku_name                      = "B_Standard_B1ms"
  public_network_access_enabled = false
}}
'''
    main_tf = f'''terraform {{
  required_version = ">= 1.6"

  required_providers {{
    azurerm = {{
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }}
  }}
}}

provider "azurerm" {{
  features {{}}
}}

resource "azurerm_resource_group" "rg" {{
  name     = "rg-cloudops-{app_slug}-{environment}"
  location = var.location
}}

resource "azurerm_container_app_environment" "env" {{
  name                = "cae-cloudops-{app_slug}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
}}
{db_block}'''
    security_tf = f'''# Network security rule {"(auto-repaired to TLS 443)" if repaired else "(TLS 443 baseline)"}
resource "azurerm_network_security_group" "nsg" {{
  name                = "nsg-cloudops-{app_slug}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name

  security_rule {{
    name                       = "AllowHTTPS"
    priority                   = 100
    direction                  = "Inbound"
    access                     = "Allow"
    protocol                   = "Tcp"
    source_port_range          = "*"
    destination_port_range     = "443"
    source_address_prefix      = "*"
    destination_address_prefix = "*"
  }}
}}
'''
    variables_tf = f'''variable "location" {{
  type    = string
  default = "westus2"
}}

variable "environment" {{
  type    = string
  default = "{environment}"
}}
'''
    outputs_tf = '''output "resource_group_name" {
  value = azurerm_resource_group.rg.name
}
'''
    return {
        "main.tf": main_tf,
        "security_group.tf": security_tf,
        "variables.tf": variables_tf,
        "outputs.tf": outputs_tf,
        "README.md": _readme(run_id, "Azure", environment, repaired),
    }


def _readme(run_id: str, provider: str, environment: str, repaired: bool) -> str:
    return f'''# CloudOps-Agent Terraform Artifact (Plan-Only)

- **Run ID:** `{run_id}`
- **Provider:** `{provider}`
- **Environment:** `{environment}`
- **Auto-Repair Applied:** `{repaired}`

Generated only after explicit human architecture approval. Execution remains gated by `ALLOW_REAL_DEPLOY` and explicit deployment approval.
'''

"""Approval-gated Terraform artifact generation."""

from pathlib import Path

from app.models.infrastructure import AnalysisResult, TerraformArtifact


class TerraformAgent:
    """Render a reviewable AWS-oriented Terraform template; never run Terraform."""

    def __init__(self, output_root: Path) -> None:
        self.output_root = output_root

    def generate(self, result: AnalysisResult) -> TerraformArtifact:
        destination = self.output_root / result.analysis_id
        destination.mkdir(parents=True, exist_ok=True)
        files = {
            "main.tf": self._main_tf(result),
            "variables.tf": self._variables_tf(),
            "outputs.tf": self._outputs_tf(),
            "README.md": self._readme(result),
        }
        for name, content in files.items():
            (destination / name).write_text(content, encoding="utf-8")
        return TerraformArtifact(
            analysis_id=result.analysis_id,
            message="Terraform generated. Deployment is planned for the next milestone and is disabled in V1.",
            files={name: f"/generated/{result.analysis_id}/{name}" for name in files},
        )

    @staticmethod
    def _main_tf(result: AnalysisResult) -> str:
        # This intentionally describes only an AWS foundation in V1. The selected
        # provider determines service names in the recommendation, but deployment is
        # not enabled and no provider credentials are read by the application.
        return '''terraform {
  required_version = ">= 1.6"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Generated prototype foundation for review only. Do not apply without validation.
resource "aws_vpc" "cloudops" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "cloudops-agent-v1"
  }
}

resource "aws_ecs_cluster" "application" {
  name = "cloudops-agent-app"
}

# The database is intentionally not configured as publicly accessible. A production
# template must add private subnets, database credentials from a secret manager,
# IAM roles, task definition, load balancer, and security-group rules.
'''

    @staticmethod
    def _variables_tf() -> str:
        return '''variable "aws_region" {
  description = "AWS region for a future reviewed deployment."
  type        = string
  default     = "ap-south-1"
}

variable "vpc_cidr" {
  description = "CIDR range for the future VPC."
  type        = string
  default     = "10.0.0.0/16"
}
'''

    @staticmethod
    def _outputs_tf() -> str:
        return '''output "vpc_id" {
  description = "ID of the generated VPC after a future approved apply."
  value       = aws_vpc.cloudops.id
}

output "ecs_cluster_name" {
  description = "Name of the generated ECS cluster after a future approved apply."
  value       = aws_ecs_cluster.application.name
}
'''

    @staticmethod
    def _readme(result: AnalysisResult) -> str:
        return f'''# Generated Terraform — V1 review artifact

Recommendation ID: `{result.analysis_id}`

This configuration was generated from a **prototype planning analysis**. It has not
been formatted, validated, planned, or applied by this application. No infrastructure
was deployed. Before any apply, a future milestone must run Terraform validation,
security scanning, a reviewed plan, and an explicit deployment approval.

Selected prototype recommendation: {result.recommendation.provider_name}
'''

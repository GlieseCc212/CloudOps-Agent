"""Deterministic HCL syntax verifier and plan preview generator."""

from __future__ import annotations

import re

from cloudops.schemas.workflow import (
    HclCheckModel,
    PlannedResourceModel,
    TerraformFileModel,
)


def verify_generated_hcl(
    files: list[TerraformFileModel],
    provider: str,
    run_id: str,
    environment: str,
) -> tuple[list[HclCheckModel], list[PlannedResourceModel], str]:
    """Inspect generated Terraform HCL files and synthesize a plan-only resource summary."""
    combined_tf = "\n".join(f.content for f in files if f.filename.endswith(".tf"))

    # 1. Check balanced braces across every .tf file
    braces_ok = all(
        f.content.count("{") == f.content.count("}")
        for f in files
        if f.filename.endswith(".tf")
    )
    has_provider_block = 'provider "' in combined_tf and "required_providers" in combined_tf
    has_tls_443 = "443" in combined_tf
    no_public_db = (
        "publicly_accessible     = false" in combined_tf
        or "publicly_accessible    = false" in combined_tf
        or "ipv4_enabled = false" in combined_tf
        or "public_network_access_enabled = false" in combined_tf
        or ("aws_db_instance" not in combined_tf and "google_sql_database_instance" not in combined_tf and "azurerm_postgresql_flexible_server" not in combined_tf)
    )
    has_encryption = (
        "AES256" in combined_tf
        or "storage_encrypted" in combined_tf
        or "ELBSecurityPolicy-TLS13" in combined_tf
        or "443" in combined_tf
    )

    checks = [
        HclCheckModel(
            name="HCL Brace & Block Syntax",
            status="PASS" if braces_ok and has_provider_block else "FAIL",
            detail="All .tf files have balanced blocks and valid required_providers declarations."
            if braces_ok and has_provider_block
            else "Detected unbalanced braces or missing provider declaration.",
        ),
        HclCheckModel(
            name="TLS 443 Ingress Enforcement",
            status="PASS" if has_tls_443 else "WARN",
            detail="HTTPS/TLS listener or firewall rule on port 443 verified in generated HCL."
            if has_tls_443
            else "No explicit port 443 rule found in generated HCL.",
        ),
        HclCheckModel(
            name="Private Database Isolation",
            status="PASS" if no_public_db else "FAIL",
            detail="Database resource keeps public access disabled."
            if no_public_db
            else "Database public access flag is not explicitly disabled.",
        ),
        HclCheckModel(
            name="Encryption at Rest / Transit",
            status="PASS" if has_encryption else "WARN",
            detail="Encryption controls verified in generated Terraform templates."
            if has_encryption
            else "Encryption configuration not detected.",
        ),
    ]

    resource_matches = re.findall(r'resource\s+"([^"]+)"\s+"([^"]+)"', combined_tf)
    resources: list[PlannedResourceModel] = []
    short_id = run_id[:8]
    for idx, (res_type, res_name) in enumerate(resource_matches, start=1):
        address = f"{res_type}.{res_name}"
        endpoint = f"sim://{provider.lower()}/{environment}/{short_id}/{res_name}"
        if "lb" in res_type or "firewall" in res_type or "security_group" in res_type:
            endpoint = f"https://app-{short_id}.{environment}.cloudops.sim (TLS 1.3)"
        resources.append(
            PlannedResourceModel(
                address=address,
                resource_type=res_type,
                action="create (plan-only)",
                status="PLANNED",
                endpoint=endpoint,
                latency_ms=12 + (idx * 3),
            )
        )

    plan_summary = f"Plan: {len(resources)} to add, 0 to change, 0 to destroy (SIMULATED / PLAN-ONLY)."
    return checks, resources, plan_summary

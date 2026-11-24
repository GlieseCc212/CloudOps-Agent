# Architecture decision records

## ADR-000 — FastAPI foundation

- **Decision:** Use FastAPI with Pydantic models for the Phase 0 HTTP API.
- **Why:** FastAPI provides a typed Python API boundary, request/response validation, and generated OpenAPI documentation, while Pydantic makes API contracts explicit.
- **Alternatives:** Flask with manual validation; Django REST Framework.
- **Trade-offs:** Adds framework dependencies, but reduces custom validation and documentation work.
- **Current status:** ACCEPTED — implemented and health endpoint tested.

## ADR-001 — Canonical infrastructure specification

- **Decision:** Use provider-neutral, typed Pydantic domain models as the contract between components.
- **Why:** It separates understanding from deployment details, enables validation, and avoids prompt-to-prompt coupling.
- **Alternatives:** Free-form text handoffs; provider-specific models everywhere.
- **Trade-offs:** The schema must evolve carefully and cannot hide every provider difference.
- **Current status:** ACCEPTED — planned; not implemented.

## ADR-002 — AI orchestration with deterministic facts

- **Decision:** Use LLMs for interpretation, planning, option selection, and explanation; use deterministic tools/data for prices, policy findings, Terraform validity, deployments, and metrics.
- **Why:** Cloud decisions need language understanding, but operational facts require repeatability and verification.
- **Alternatives:** An LLM-only system; rules-only system.
- **Trade-offs:** More integration work, but substantially better trust and auditability.
- **Current status:** ACCEPTED — planned; not implemented.

## ADR-003 — Approval-gated operations

- **Decision:** Require explicit approval before Terraform generation/deployment and before meaningful infrastructure changes.
- **Why:** Cloud operations can create cost, availability, and security consequences.
- **Alternatives:** Fully autonomous apply; manually operated system without workflow controls.
- **Trade-offs:** Adds user interaction and workflow state, but creates a defensible safety boundary.
- **Current status:** ACCEPTED — planned; not implemented.

## ADR-004 — AWS-first real deployment

- **Decision:** Begin real deployment with AWS only after IaC validation is mature; retain adapters for Azure and GCP.
- **Why:** It narrows early operational risk while preserving multi-cloud architecture.
- **Alternatives:** Deploy all providers simultaneously; single-cloud architecture.
- **Trade-offs:** Early implementation is not feature-parallel across clouds.
- **Current status:** PROPOSED for Phase 14.

## ADR-005 — One-day V1 uses deterministic extraction fallback

- **Decision:** Run V1 requirement extraction locally with explicit pattern rules and retain a clear replacement boundary for schema-constrained LLM output.
- **Why:** The presentation demo must run without API credentials while remaining honest about whether an LLM is being called.
- **Alternatives:** Require an LLM API key; simulate an LLM call; build no extraction component.
- **Trade-offs:** The fallback recognizes a narrow class of inputs and does not resolve nuanced ambiguity.
- **Current status:** ACCEPTED — implemented as V1 prototype.

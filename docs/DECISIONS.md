# Architecture decisions

## ADR-001 — LLM as coordinator, not source of truth

- **Decision:** LLMs interpret and explain; deterministic code owns prices, findings, mapping, validation, and state.
- **Why:** Cloud operations require repeatable, auditable evidence.
- **Alternatives:** LLM-only planning.
- **Tradeoffs:** More components to maintain.
- **Current status:** ACCEPTED.

## ADR-002 — Bounded self-correction with deterministic verification

- **Decision:** A future repair loop will stop after three workspace-restricted attempts and require security re-scan and human escalation.
- **Why:** Repairs must not become unsafe or infinite.
- **Alternatives:** Unlimited autonomous repairs; no repair loop.
- **Tradeoffs:** Some failures still need human action.
- **Current status:** PROPOSED; not implemented.

## ADR-003 — LLMClient interface

- **Decision:** All model access goes through `LLMClient`; Stage 1 provides `FakeLLMClient`.
- **Why:** Tests must not use a network model or API key.
- **Alternatives:** Direct SDK calls throughout the application.
- **Tradeoffs:** Small abstraction layer.
- **Current status:** IMPLEMENTED for FakeLLMClient; Gemini implementation pending SDK verification.

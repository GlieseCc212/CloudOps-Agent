# Limitations and honest implementation boundary

- The repository currently implements only the Phase 0 FastAPI foundation. The health endpoint proves that the API process can respond; it does not prove availability of an LLM, Terraform, database, or cloud provider.
- Provider pricing is inherently variable. Future figures are estimates with stated assumptions, not billing guarantees.
- A multi-cloud abstraction will standardize common capabilities but cannot erase provider-specific services, limits, and semantics.
- Security rules reduce known misconfiguration risk; they do not constitute a complete security assessment or formal compliance certification.
- Historical preference retrieval is not LLM training. Fine-tuning, RAG, memory, and reinforcement learning are separate concepts and will be introduced only when justified.
- Autonomous remediation will remain policy-limited and approval-gated for high-impact actions.
- V1's generated Terraform is intentionally incomplete as a deployable production stack. It must be formatted, validated, security-scanned, planned, approved, and verified before a future apply.

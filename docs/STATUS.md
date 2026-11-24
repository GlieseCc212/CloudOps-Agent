# Status

| Component | Status | Evidence |
|---|---|---|
| Intent Agent | TESTED | Gemini adapter plus FakeLLMClient-backed extraction tests |
| InfraSpec Schema | TESTED | Stage 2 Pydantic schema and clarification tests |
| Orchestrator | PROTOTYPE | Existing deterministic V1 workflow; LangGraph not implemented |
| AWS/Azure/GCP Adapters | PROTOTYPE | Static provider catalog |
| Cost Engine | TESTED | Deterministic prototype dataset and unit tests |
| Security Engine | TESTED | Deterministic prototype rules and unit tests |
| Architecture Agent | PROTOTYPE | Evidence-constrained V1 recommendation |
| Explanation Layer | PROTOTYPE | Template/evidence based |
| Approval Gates | PROTOTYPE | In-memory approval before Terraform generation |
| Terraform Generator | PROTOTYPE | Review-only artifacts |
| Terraform Validation | PROTOTYPE | Safe missing-binary fallback implemented |
| Repair Loop | TESTED | Three-attempt, workspace-restricted guardrail prototype |
| AWS Deployment | NOT STARTED | Plan-only policy |
| Azure Deployment | FUTURE | Planned |
| GCP Deployment | FUTURE | Planned |
| Deployment Verification | NOT STARTED | Planned |
| Rollback | NOT STARTED | Planned |
| Monitoring | PROTOTYPE | Simulated optimization recommendation |
| Optimization | NOT STARTED | Planned |
| Deployment History | NOT STARTED | SQLite not implemented |
| Personalization | NOT STARTED | Planned |
| Compliance | FUTURE | Planned |
| CI/CD | FUTURE | Planned |
| Kubernetes | FUTURE | Planned |
| Post-deployment Self-Healing | FUTURE | Planned |

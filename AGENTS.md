# Components and agent boundaries

The word “agent” is reserved for a component that reasons, chooses next steps, or coordinates tools. A deterministic service is preferred when the answer must be reproducible or externally verifiable.

| Component | Primary role | Type | Source of truth |
|---|---|---|---|
| Intent Agent | Interpret user language into a normalized specification | AI + schema validation | User input plus validated schema |
| Orchestrator | Route state through the workflow and approvals | Deterministic workflow, optionally LLM-assisted planning later | Explicit state machine/graph |
| Provider adapters | Describe provider capabilities and map generic services | Deterministic | Versioned datasets and provider APIs |
| Cost Engine | Calculate estimates | Deterministic | Pricing datasets/APIs and formulas |
| Security Engine | Identify policy violations | Deterministic | Versioned rules and observed configuration |
| Architecture Agent | Recommend among feasible alternatives | AI-assisted decision layer | Inputs/evidence from other components |
| Explanation Layer | Present decision factors and trade-offs | AI-assisted, evidence constrained | Recorded decision inputs |
| Terraform Generator | Render provider IaC from approved spec | Deterministic templates/schema | Approved spec and templates |
| Validation/Deployment/Verification | Validate, execute, and inspect state | Deterministic tools | Terraform and cloud APIs |
| Monitoring/Optimization | Observe metrics and suggest safe changes | Deterministic detection; AI explanation optional | Monitoring APIs and policies |
| Memory | Retrieve history/preferences | Deterministic persistence/retrieval | Stored audit records |

## Agent communication

Components exchange typed state objects. They do not rely on copying a conversational prompt from one agent to another. Each output carries provenance: whether it is user-provided, estimated, policy-derived, generated, or verified by a provider.

# Architecture

## Final architecture in plain language

CloudOps-Agent is a guarded workflow, not a chatbot that directly provisions cloud resources. It turns a human request into a validated, provider-neutral plan; deterministic services calculate facts such as prices and security findings; an LLM helps interpret, compare, coordinate, and explain; approvals control every consequential action.

## V1 implemented slice

V1 implements the planning path through a FastAPI API and browser UI. It uses a local heuristic extractor in place of a configured LLM, a versioned demo provider/pricing catalog in place of live APIs, and in-memory approval state. Terraform is generated only after approval and is never applied. This preserves the final component boundaries without misrepresenting prototype data as provider truth.

```text
User request
  -> Intent Agent
  -> Canonical Infrastructure Specification
  -> Orchestrator
       -> Provider adapters (AWS / Azure / GCP)
       -> Cost engine
       -> Security-policy engine
       -> Architecture recommendation + explanation
  -> Recommendation approval
  -> Terraform generator
  -> IaC validation + security scan + plan
  -> Deployment approval
  -> Deployment agent
  -> Provider verification
  -> Monitoring
  -> Optimization / security-drift recommendations
  -> History and preference memory
```

## Complete data flow

1. The user supplies intent, constraints, and optional preferences.
2. The Intent Agent returns a Pydantic-validated, normalized infrastructure specification and identifies missing or ambiguous inputs.
3. The orchestrator passes the same structured state—not free-form chat text—to provider, cost, and security components.
4. Provider adapters map generic needs to provider services and capabilities.
5. The cost engine uses versioned structured pricing data or an approved provider pricing API to produce estimates.
6. The security engine applies explicit rules and records evidence-based findings.
7. The architecture component ranks feasible choices under requirements and constraints, emitting concise decision factors and trade-offs.
8. The user reviews and approves a recommendation before any IaC is generated.
9. Terraform is generated from validated structured data/templates, formatted, validated, scanned, and planned.
10. The user reviews the plan and explicitly approves deployment.
11. The deployment agent invokes a controlled provider/Terraform workflow; verification queries actual state and records the outcome.
12. Monitoring reads real metrics and configuration. Optimizations are recommendations unless a narrowly scoped, explicit automation policy allows action.
13. History stores requests, plans, approvals, outcomes, and preferences for future retrieval/personalization.

## Design invariants

- The canonical infrastructure specification is the contract between components.
- Provider-specific details stay in adapters; business logic depends on interfaces.
- LLM output is schema-validated and never treated as cloud truth.
- Prices, policy findings, Terraform validity, plans, deployment state, and metrics come from deterministic tools/data.
- Approval records are required before generation/deployment/change actions.
- Explanations present evidence and decision factors, never hidden chain-of-thought.

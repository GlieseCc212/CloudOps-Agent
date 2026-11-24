# Learn later — Stage 1

## What was built

The new `src/cloudops` package establishes typed configuration, safe logging, a FastAPI health endpoint, and an `LLMClient` boundary with a deterministic fake implementation.

## Concepts

- **Dependency inversion:** application code depends on the `LLMClient` interface, not a specific provider SDK.
- **Fake client:** a deterministic test double lets tests verify behavior without API keys or model variability.
- **Plan-only mode:** a safety default that prevents deployment actions.

## Viva Q&A

1. **Why use a FakeLLMClient?** It gives repeatable tests without network cost, secrets, or nondeterministic outputs.
2. **Why is the LLM not the source of truth?** Prices, security results, and deployment state must be verified by deterministic tools.
3. **What is pydantic-settings?** It maps environment variables into validated Python configuration.
4. **Why use a `src/` layout?** It separates installable application code from repository files and reduces accidental imports from the project root.
5. **Why plan-only by default?** Cloud changes can cost money or create security risk, so they need explicit approval and an additional real-deploy flag.

## Stage 2

`InfraSpec` validates structured intent data, while `missing_questions()` explicitly asks for absent traffic or budget instead of guessing. The Gemini adapter is configured by environment variables; tests use `FakeLLMClient` only.

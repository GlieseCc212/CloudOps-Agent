# CloudOps-Agent

CloudOps-Agent is a final-year project exploring safe, intent-based cloud infrastructure planning, deployment, auditing, and optimization across AWS, Azure, and GCP.

## Current status

**V1 core planning prototype is implemented and tested.** It provides typed requirement extraction, AWS/Azure/GCP comparison, deterministic demo pricing and security rules, explainable recommendation, approval-gated Terraform generation, and a browser UI. It does not deploy cloud resources.

## Product goal

A user describes an application and constraints in natural language. The system normalizes that request into an infrastructure specification, analyzes provider options with deterministic cost and security components, recommends an explainable architecture, then proceeds only through explicit approval gates for Terraform generation and real deployment.

## Safety boundary

CloudOps-Agent must never claim simulated output is a real cloud result. Any generation, validation, plan, apply, change, or deletion that can affect cloud resources is approval-gated and verified against provider APIs.

## Documentation

- [Architecture](ARCHITECTURE.md)
- [Roadmap and status](ROADMAP.md)
- [API contract](API.md)
- [Agent/component boundaries](AGENTS.md)
- [Security model](SECURITY.md)
- [Cost-engine design](COST_ENGINE.md)
- [Deployment lifecycle](DEPLOYMENT.md)
- [Architecture decisions](DECISIONS.md)
- [Known limitations](LIMITATIONS.md)

## V1 implementation boundaries

| Item | V1 status |
|---|---|
| Requirement extraction | Local heuristic prototype; LLM adapter is planned |
| Pricing | Prototype dataset — **not live cloud billing data** |
| Provider data | Curated catalog — not provider APIs |
| Security analysis | Proposed-plan rules — not cloud-account audit |
| Terraform | Generated for review only; no validate, plan, or apply |
| Approval | In memory for this process only |
| Deployment, monitoring, memory | Not implemented |

## Repository layout

```text
cloudops-agent/
├── app/                 # FastAPI application and HTTP endpoints
├── models/              # Canonical Pydantic domain models
├── services/            # Deterministic application services
├── agents/              # LLM-backed reasoning/orchestration nodes
├── providers/           # AWS, Azure, GCP adapters
├── orchestrator/        # Explicit request-to-recommendation workflow
├── pricing/             # Versioned demo pricing dataset
├── security/            # Explicit V1 policy rules
├── static/              # Browser UI
├── tests/               # Unit, integration, and end-to-end tests
├── docs/                # Optional future diagrams and detailed guides
├── scripts/             # Safe developer utilities
├── README.md
└── .env.example         # Names only; never real secrets
```

The V1 browser UI is served at `/`; the planning API is `POST /api/analyze`; approval-gated Terraform generation is `POST /api/analyses/{analysis_id}/approve`.

## Run locally

Use Python 3.11 or newer. Create a virtual environment, install the project with its development dependencies, then start the API:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## Demo UI

Start the API in one terminal with `make demo`. In a second terminal, run `make ui`, then open the Vite URL (normally `http://127.0.0.1:5173`). The dashboard is a **SIMULATED / ESTIMATED** demo workspace: it never deploys infrastructure.

Open `http://127.0.0.1:8000` for the demo, `/health` to check the API, or `/docs` for generated API documentation. Use the pre-filled demo request, select **Analyze Infrastructure**, then select **Approve Architecture & Generate Terraform**. Generated files are review artifacts only.

Run the test suite with:

```bash
pytest
```

## Presentation preparation

See [PRESENTATION.md](PRESENTATION.md) for a five-minute click-by-click demo, component explanation, likely viva questions, V1 limitations, and next steps.

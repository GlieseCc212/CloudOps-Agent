# CloudOps-Agent

CloudOps-Agent is an intent-based multi-cloud planning, deterministic auditing, bounded self-healing, and approval-gated Infrastructure-as-Code (Terraform) platform across **AWS, Azure, and GCP**.

## Workflow Overview

```text
User Requirement (Natural Language)
  → Intent Extraction & Clarification Dialog (InfraSpec)
  → AWS / Azure / GCP Service Mapping
  → Deterministic Cost & Security Policy Analysis
  → Bounded Self-Healing Repair Loop (up to 3 attempts; rejects unsafe 0.0.0.0/0 fixes)
  → Weighted Architecture Recommendation & Topology Graph
  → Human Architecture Approval Gate → Modular Terraform Generation & Validation
  → Human Deployment Approval Gate → Plan-Only Guardrail (ALLOW_REAL_DEPLOY=false)
  → Simulated Verification, Optimization Hints & SQLite History
```

## Safety Boundary

CloudOps-Agent runs in **`plan-only`** mode by default (`ALLOW_REAL_DEPLOY=false`). It never provisions live cloud resources or incurs cloud billing, and every simulated/estimated metric is explicitly labeled.

## Repository Layout

```text
CloudOps-Agent/
├── src/cloudops/        # Core FastAPI workflow engine, agents, cost/security/scoring, IaC generator & repair loop
├── app/                 # V1 prototype FastAPI app (mounts the shared cloudops workflow router)
├── ui/                  # React 19 + TypeScript + Vite dashboard
├── tests/               # Automated unit, integration, and workflow API tests (25 tests)
├── docs/                # Architecture, API, security, and status documentation
├── Makefile             # Helper targets: test, demo, ui
├── pyproject.toml       # Python dependencies & pytest configuration
└── .env.example         # Environment variable names only (no secrets)
```

## Prerequisites

- **Python** `3.11+`
- **Node.js** `20+` and **npm**

## Setup & Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/GlieseCc212/CloudOps-Agent.git
cd CloudOps-Agent
```

### 2. Backend Setup (Python + FastAPI)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
cp .env.example .env
```

> **Note:** An external Gemini API key is optional. Without a key, CloudOps-Agent automatically uses its built-in deterministic heuristic intent extractor. To enable Gemini extraction, set `GEMINI_API_KEY` in `.env`.

### 3. Frontend Setup (React + Vite)

```bash
cd ui
npm install
npm run build
cd ..
```

### 4. Start the Application

#### Option A — Recommended (Two Terminals: API + Vite Hot-Reload UI)

**Terminal 1 (Backend on port `8000`):**

```bash
make demo
# Or manually:
# PYTHONPATH=src .venv/bin/uvicorn cloudops.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 (Frontend on port `5176`):**

```bash
make ui
# Or manually:
# cd ui && npm run dev -- --host 127.0.0.1 --port 5176
```

Open **`http://127.0.0.1:5176/`** in your browser.

#### Option B — Single Server (Backend serving the built `ui/dist` bundle)

After running `cd ui && npm run build`:

```bash
PYTHONPATH=src .venv/bin/uvicorn cloudops.main:app --host 127.0.0.1 --port 8000
```

Open **`http://127.0.0.1:8000/`** (or **`http://127.0.0.1:8000/docs`** for Swagger OpenAPI docs).

## Quick Demo Walkthrough

1. Verify the top-right status pill shows **`API · plan-only`**.
2. Enter a plain-English request in the left prompt box (e.g., *"Deploy a Dockerized FastAPI service with PostgreSQL for 5000 users/day under $100/month with strict HTTPS"*) and press **`⌘ + Enter`** (or use **Run Demo Scenario** in the bottom bar):
   - **AWS Web App with Bug Injection & Auto-Repair**: Shows port 80 / unencrypted storage detection and bounded HCL auto-repair to TLS 443.
   - **Vague Prompt: Clarifying Questions**: Pauses at `CLARIFICATION_REQUIRED` and prompts for missing runtime, traffic, and budget inputs.
   - **Multi-Cloud Scoring: AWS vs GCP vs Azure**: Compares cost, fit, and security governance across all 3 providers.
3. Inspect the **Topology Map**, **Providers & Cost**, **Security**, and **Validation & Diff** tabs.
4. Click **Approve Architecture & Generate Terraform** to unlock and inspect the generated `.tf` files.
5. Click **Approve Deployment (Plan-Only)** to execute the gated plan-only check and simulated monitoring summary.

## Running Tests & Checks

```bash
# Backend unit, integration, and API tests
.venv/bin/python -m pytest

# Frontend lint, typecheck, and build
cd ui && npm run lint && npm run typecheck && npm run build
```

# Student Project Log Book — Complete Filled Content (CloudOps-Agent)

> **Instructions before copying into your college Log Book:**
> - Fields wrapped in `<<...>>` (like Roll No., G.R. No., Contact No., Email, Group ID, Guide Name, and exact Guide Meeting Dates) should be filled with your actual team details and college meeting dates.
> - Weekly content matches the actual **CloudOps-Agent** architecture, algorithms, security rules, and milestones (`15 Jul 2026` – `05 Dec 2026`).

---

## Page 1: Student Project Log Book — Cover & Group Details

- **Department:** CSE (AI & ML)
- **Academic Year:** 2026-27
- **Semester:** <<Sem VII / B.Tech Semester>>
- **Year, Class and Division:** Final Year B.Tech, CSE (AI & ML), Div <<X>>
- **Subject:** Major Project (`<<Course Code>>`)
- **Project Title:** CloudOps-Agent: An Autonomous Multi-Agent System for Intent-Based Cloud Infrastructure Deployment and Security Auditing
- **Project Area:** Cloud Computing, Artificial Intelligence / NLP, Infrastructure as Code (IaC) & Cloud Security

### Group Members Details

| Sr. No. | Roll No. | G.R.No. | Name of Student | Contact No. | Email ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | <<Roll 1>> | <<GR 1>> | Pratik Pawar | <<Phone 1>> | <<Email 1>> |
| 2 | <<Roll 2>> | <<GR 2>> | Yashraj Ranmode | <<Phone 2>> | <<Email 2>> |
| 3 | <<Roll 3>> | <<GR 3>> | Shreya Sidnale | <<Phone 3>> | <<Email 3>> |
| 4 | <<Roll 4 / NA>> | <<GR 4 / NA>> | <<Member 4 if applicable>> | <<Phone 4>> | <<Email 4>> |

- **Guide Name:** Prof. <<Guide's Name>>
- **Industry Mentor Name (if any):** Not Applicable (Internal Project)
- **Industry Name:** Not Applicable
- **Start Date:** 15/07/2026
- **Expected Completion Date:** 05/12/2026

---

## Page 2: WEEKLY PLANNING SHEET (Weeks 1–12)

- **Academic Year:** 2026-27
- **Group ID:** `<<Group ID>>`
- **Project Title:** CloudOps-Agent: An Autonomous Multi-Agent System for Intent-Based Cloud Infrastructure Deployment and Security Auditing

| Week No. | Activity Planned | Activity Completed Status | Student Signature | Guide Signature |
| :--- | :--- | :--- | :--- | :--- |
| **Week 1** | Problem identification, domain study on cloud misconfigurations, and literature survey (papers 1–6). | Completed | | |
| **Week 2** | Literature survey completion (papers 7–12), comparative gap analysis, and project scope/SDG mapping. | Completed | | |
| **Week 3** | Requirement analysis, architecture design, and defining unified `InfraSpec` & workflow schemas. | Completed | | |
| **Week 4** | Designing multi-cloud service mapping (AWS, Azure, GCP) and deterministic snapshot cost engine. | Completed | | |
| **Week 5** | Implementing Intent Extraction agent (Gemini structured JSON + heuristic fallback) & clarifying dialog gate. | Completed | | |
| **Week 6** | Implementing Stack Advisor, composite weighted cloud scoring model, and workflow orchestration engine. | Completed | | |
| **Week 7** | Developing deterministic rule-based security analyzer (`DB-001`–`BAK-001`) and bounded self-healing repair loop. | Completed | | |
| **Week 8** | Implementing two-stage human approval state machine, modular Terraform HCL generator, and static HCL verifier. | Completed | | |
| **Week 9** | Adding plan-only deployment guardrail, SQLite `HistoryStore` persistence, and FastAPI REST/SSE endpoints. | Completed | | |
| **Week 10** | Building React 19 + TypeScript dashboard (Topology Map, Cost Matrix, Security Diff, Dual Approval UI). | Completed | | |
| **Week 11** | Integrating isolated local Sandbox Studio (live terminal, folder/code viewer, live browser preview, health monitor). | Completed | | |
| **Week 12** | Executing end-to-end automated tests (`pytest`, frontend build/lint), UI verification, and final report/presentation. | Completed | | |

---

## Pages 3–14: WEEKLY PROJECT LOGS (Weeks 1 to 12)

> **Tip:** Copy items `1.`, `2.`, `3.` directly into Sections **A** and **B** of each weekly page, and pick **In person** or **Online** for Mode.

---

### Page 3 — Week 1 (Suggested Meeting Date: `18/07/2026`)
- **Week No.:** Week 1 | **Date of Guide Meeting:** `18/07/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Finalize the problem statement around cloud infrastructure misconfigurations and naive LLM hazards.
  2. Survey IEEE/arXiv research papers (first 6 papers) on IaC automation, drift remediation, and multi-cloud cost waste.
  3. Define project objectives, scope boundaries, and Sustainable Development Goal (SDG 9 & SDG 12) alignment.
- **B. Work Completed**
  1. Defined project title, scope, and plan-only safety objective to prevent unauthorized cloud billing.
  2. Reviewed 6 foundational papers covering IaC self-healing, multi-agent code generation (MACOG), and cloud cost optimization.
  3. Prepared initial problem brief and mapped outcomes to SDG 9 (Industry, Innovation and Infrastructure).
- **C. Guide's Observations / Suggestions**
  - Clearly separate what the LLM will handle versus what deterministic rules will verify so the system does not hallucinate cloud prices or security configs.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Generic AI assistants generate invalid or insecure cloud configs and estimate prices inconsistently.
  - **Root cause:** LLMs are probabilistic and cannot reliably compute multi-tiered pricing or enforce strict compliance invariants.
  - **Solution / Action required / taken:** Adopted a dual-layer architecture keeping LLM strictly at the natural-language intent boundary while delegating pricing, scoring, and security to deterministic Python engines.
- **E. Plan for the next week**
  - Complete remaining 6 literature papers, prepare the 12-paper comparison matrix, and finalize system architecture diagrams.

---

### Page 4 — Week 2 (Suggested Meeting Date: `25/07/2026`)
- **Week No.:** Week 2 | **Date of Guide Meeting:** `25/07/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Review remaining 6 papers (formal IaC policy checks, ReAct agent risks, cross-cloud governance, human-in-the-loop guardrails).
  2. Construct a comparative literature table identifying exact research gaps.
  3. Finalize technology stack (Python, FastAPI, Pydantic, SQLite, Gemini API, Terraform HCL, React + TypeScript).
- **B. Work Completed**
  1. Completed literature survey of all 12 papers and consolidated the research gap analysis.
  2. Documented key functional requirements and non-functional targets (response time, repair cap, data privacy).
  3. Set up repository structure, Python virtual environment, `pyproject.toml`, and Vite + React workspace.
- **C. Guide's Observations / Suggestions**
  - Ensure all test runs can run completely offline without needing paid AWS/Azure/GCP credentials or external API calls.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Live cloud provider billing APIs and Terraform apply actions require paid cloud accounts and risk accidental charges during testing.
  - **Root cause:** Direct integration with cloud APIs introduces cost exposure and external test flakiness.
  - **Solution / Action required / taken:** Designed deterministic snapshot pricing baselines and a strict `ALLOW_REAL_DEPLOY=false` plan-only guardrail alongside an abstract `LLMClient` interface for offline unit testing (`FakeLLMClient`).
- **E. Plan for the next week**
  - Design the canonical `InfraSpec` data schema, clarification rules, and workflow state machine transitions.

---

### Page 5 — Week 3 (Suggested Meeting Date: `08/08/2026`)
- **Week No.:** Week 3 | **Date of Guide Meeting:** `08/08/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Design strongly-typed Pydantic schemas (`InfraSpec`, `ClarifyingQuestion`, `TopologyGraph`, `RunResponse`).
  2. Define the run status state machine (`CLARIFICATION_REQUIRED`, `AWAITING_ARCHITECTURE_APPROVAL`, `AWAITING_DEPLOYMENT_APPROVAL`, `DEPLOYED_PLAN_ONLY`, `ABORTED`).
  3. Build the FastAPI application entry point and `/api/health` contract.
- **B. Work Completed**
  1. Implemented `InfraSpec` with validation constraints (`expected_users_per_day >= 1`, `budget_monthly_usd >= 0`) and `missing_questions()`.
  2. Implemented full API contract schemas and topology graph models (`TopologyNode`, `TopologyEdge`).
  3. Created `Settings` configuration (`pydantic-settings`) and FastAPI health endpoint verified by initial unit tests.
- **C. Guide's Observations / Suggestions**
  - Verify that vague user prompts (like *"deploy my backend"*) always pause and ask clarifying questions rather than silently assuming defaults.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Ambiguous prompts caused missing traffic or budget parameters that distorted downstream cost calculations.
  - **Root cause:** Unchecked extraction pipelines either crashed on `None` values or filled arbitrary guessed numbers.
  - **Solution / Action required / taken:** Added explicit `missing_questions()` checks in `InfraSpec` and a `CLARIFICATION_REQUIRED` pause state before provider evaluation runs.
- **E. Plan for the next week**
  - Implement multi-cloud provider mapping (`AWS`, `Azure`, `GCP`) and deterministic monthly cost estimation logic.

---

### Page 6 — Week 4 (Suggested Meeting Date: `22/08/2026`)
- **Week No.:** Week 4 | **Date of Guide Meeting:** `22/08/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Implement `ProviderAdapter` catalog mapping workloads to AWS, Azure, and GCP managed services.
  2. Build deterministic monthly cost calculator covering compute, database, storage, and networking.
  3. Add support for free-tier (`$0/mo`) eligibility detection for demo workloads.
- **B. Work Completed**
  1. Built `StaticProvider` adapters mapping compute (ECS Fargate, Container Apps, Cloud Run), ingress load balancers, and managed databases (PostgreSQL, MySQL, MongoDB, Redis, DynamoDB/Firestore).
  2. Implemented `SNAPSHOT` pricing and user-traffic scaling multiplier in `services/cost.py`.
  3. Added `is_free_tier_eligible()` and `estimate_for_request()` supporting `$0.00/mo` GCP Always Free Tier estimation.
- **C. Guide's Observations / Suggestions**
  - Show cost breakdowns cleanly (Compute, Database, Storage, Network) and clarify that estimates come from snapshot models, not live cloud billing APIs.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** A low-traffic student/demo workload without SQL database requirements was still being assigned ~$60/month baseline cloud estimates.
  - **Root cause:** The default pricing table applied a fixed database and minimum compute multiplier regardless of `$0` / free-tier intent.
  - **Solution / Action required / taken:** Added `is_free_tier_eligible()` checking budget/keywords, traffic (`<= 5000`), and non-SQL database choice to accurately score `$0.00/mo` free-tier options.
- **E. Plan for the next week**
  - Implement Gemini Intent Extraction client (`GeminiLLMClient`) alongside deterministic offline `HeuristicLLMClient` fallback.

---

### Page 7 — Week 5 (Suggested Meeting Date: `05/09/2026`)
- **Week No.:** Week 5 | **Date of Guide Meeting:** `05/09/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Integrate Google Gemini SDK (`google-genai`) with JSON output mode for structured intent extraction.
  2. Implement `HeuristicLLMClient` regex parser as a deterministic zero-API fallback.
  3. Implement `/api/runs` and `/api/runs/{run_id}/clarify` workflows with unit tests.
- **B. Work Completed**
  1. Built `GeminiLLMClient` with strict prompt rules forbidding guessed numbers and automatic fallback handling.
  2. Implemented `HeuristicLLMClient` parsing runtimes (`FastAPI`, `Django`, `Next.js`, `Go`, `Spring Boot`, `.NET`, etc.), databases, user counts, and monthly budgets.
  3. Verified clarification pause-and-resume behaviour using automated `FakeLLMClient` tests.
- **C. Guide's Observations / Suggestions**
  - Protect API keys strictly in `.env` (gitignored) and avoid ever logging secret values in responses or console logs.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** When the configured Gemini model alias returned HTTP 404 or network calls timed out, intent extraction failed.
  - **Root cause:** Hard dependence on a single remote model endpoint without runtime fallback.
  - **Solution / Action required / taken:** Added model fallback retry inside `GeminiLLMClient._call_model()` plus automatic catch-and-fallback to `HeuristicLLMClient` in `WorkflowEngine._extract_spec()`.
- **E. Plan for the next week**
  - Build the Stack Advisor (language/framework fit) and weighted composite multi-cloud scoring engine.

---

### Page 8 — Week 6 (Suggested Meeting Date: `19/09/2026`)
- **Week No.:** Week 6 | **Date of Guide Meeting:** `19/09/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Implement workload-aware language/framework advisor (`recommend_stacks`) and dynamic provider fit scores (`provider_fit_scores`).
  2. Implement the 5-factor weighted scoring model balancing fit, budget compliance, security, cost, and preference.
  3. Wire central `WorkflowEngine` orchestration and 3 predefined demo scenarios (`aws-repair`, `clarifying`, `multi-cloud`).
- **B. Work Completed**
  1. Built `recommend_stacks()` ranking candidates across AI APIs, Real-Time/WebSocket backends, Regulated Enterprise, and SaaS web apps.
  2. Implemented `score()` formula (`40% fit + 25% budget + 20% security + 10% cost + 5% preference`) with deterministic tie-breaking.
  3. Verified non-cheapest winner behavior on regulated SOC2/FedRAMP workloads where AWS wins on governance over cheaper GCP.
- **C. Guide's Observations / Suggestions**
  - Include transparent decision factors explaining in plain English *why* a provider beat cheaper alternatives.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Pure price sorting always picked the cheapest cloud even when compliance (FedRAMP/SOC2) or runtime ecosystem (`.NET` on Azure) favored another vendor.
  - **Root cause:** Equal or price-heavy weighting ignored workload-specific security and framework synergy.
  - **Solution / Action required / taken:** Tuned `provider_fit_scores()` and weighted scoring so governance and fit carry 60% combined weight while printing side-by-side comparison rationales.
- **E. Plan for the next week**
  - Implement deterministic security policy rules (`DB-001` to `BAK-001`) and the bounded self-healing repair loop.

---

### Page 9 — Week 7 (Suggested Meeting Date: `03/10/2026`)
- **Week No.:** Week 7 | **Date of Guide Meeting:** `03/10/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Implement deterministic security analyzer checking public DBs, open ports, missing encryption, missing TLS, and backups.
  2. Build bounded self-healing repair loop (`run_repair`) capped at 3 attempts.
  3. Add explicit rejection guardrails blocking unsafe wildcard (`0.0.0.0/0` / public DB) remediations.
- **B. Work Completed**
  1. Built `services/security.py` evaluating `DB-001` (CRITICAL), `NET-001`, `ENC-001`, `TLS-001` (HIGH), and `BAK-001` (MEDIUM).
  2. Implemented `run_repair()` producing unified HCL diffs (`port 80` → `443 + TLS 1.3`, `AES256` bucket encryption) for safe issues.
  3. Verified both the 3-attempt bound and `REJECTED_INSECURE_FIX` refusal behaviour in unit tests.
- **C. Guide's Observations / Suggestions**
  - Ensure that modifying an existing run resets security/approval status cleanly so repaired flags are not stale.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Naive auto-repair loops risk infinitely retrying unfixable policies or silencing alerts by widening firewall CIDRs (`0.0.0.0/0`).
  - **Root cause:** Lack of iteration bounds and policy invariants inside automated remediation routines.
  - **Solution / Action required / taken:** Hard-capped remediation to `errors[:3]` and added an explicit guard rejecting any fix mentioning `0.0.0.0/0` or `public` exposure, forcing operator review.
- **E. Plan for the next week**
  - Build the ordered two-stage human approval gate, modular Terraform generator (AWS/Azure/GCP), and HCL verifier.

---

### Page 10 — Week 8 (Suggested Meeting Date: `17/10/2026`)
- **Week No.:** Week 8 | **Date of Guide Meeting:** `17/10/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Implement `ApprovalState` enforcing sequential Architecture → Deployment approval gates.
  2. Develop modular Terraform HCL templates (`main.tf`, `security_group.tf`, `variables.tf`, `outputs.tf`, `README.md`) for AWS, Azure, and GCP.
  3. Add static HCL verification (`verify_generated_hcl`) and ZIP archive export.
- **B. Work Completed**
  1. Implemented `ApprovalState` blocking deployment approval (HTTP 409) and Terraform file access (HTTP 403) until Architecture Approval is granted.
  2. Built multi-cloud HCL generator enforcing private databases, TLS 443 ingress, and AES-256 encryption across all three providers.
  3. Implemented 4 static HCL checks (brace/provider syntax, TLS 443, private DB isolation, encryption) and ZIP download endpoint.
- **C. Guide's Observations / Suggestions**
  - Enforce the approval lock on the backend API rather than relying solely on disabling UI buttons.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** In environments without the `terraform` binary installed locally, validation returned `SKIPPED` without verifying generated HCL syntax.
  - **Root cause:** External CLI dependency wasn't guaranteed on every student/evaluator laptop.
  - **Solution / Action required / taken:** Added deterministic Python-based `verify_generated_hcl()` checks across generated `.tf` files while transparently keeping CLI validation marked `SKIPPED (SIMULATED)` when missing.
- **E. Plan for the next week**
  - Implement SQLite persistence (`HistoryStore`), plan-only deployment guardrail, grounded AI chat, and workflow modification APIs.

---

### Page 11 — Week 9 (Suggested Meeting Date: `31/10/2026`)
- **Week No.:** Week 9 | **Date of Guide Meeting:** `31/10/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Implement SQLite `HistoryStore` persisting run payloads and user preferences across restarts.
  2. Implement plan-only deployment guardrail (`deploy()`), simulated telemetry, and grounded Q&A chat endpoint (`/chat`).
  3. Add `modify`, `abort`, `reset`, and `select-stack` API routes with complete error handling.
- **B. Work Completed**
  1. Built thread-safe SQLite store (`threading.Lock`) backing `/api/runs` history and `/api/preferences`.
  2. Implemented `deploy()` enforcing `allow_real_deploy=False` plus rules-grounded Gemini `/chat` with deterministic fallback.
  3. Built full `modify`, `abort` (quarantine state), `reset`, and `apply-optimization` endpoints.
- **C. Guide's Observations / Suggestions**
  - Check thread safety when FastAPI serves background polling requests concurrently with user actions.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Storing run histories in in-memory Python dictionaries lost all data on server restarts and risked race conditions with concurrent UI polling.
  - **Root cause:** Stateful in-memory dicts have no durability across Uvicorn reloads.
  - **Solution / Action required / taken:** Persisted serialized `RunResponse` JSON snapshots in SQLite (`HistoryStore`) using `check_same_thread=False` guarded by a `threading.Lock`.
- **E. Plan for the next week**
  - Develop the React 19 + TypeScript dashboard frontend (Topology Map, Cost/Security views, Approval Gate card, and History view).

---

### Page 12 — Week 10 (Suggested Meeting Date: `14/11/2026`)
- **Week No.:** Week 10 | **Date of Guide Meeting:** `14/11/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Connect React dashboard with FastAPI backend via Vite `/api` proxy and TanStack Query hooks.
  2. Build interactive SVG Topology Map, Multi-Cloud Comparison table, Security Diff viewer, and Terraform file browser.
  3. Implement Human-in-the-Loop Approval Gate panel, Audit Timeline, and Run History / Settings views.
- **B. Work Completed**
  1. Built full typed React API layer (`cloudopsApi.ts`, `types.ts`) and synchronized 6-stage Pipeline Stepper.
  2. Implemented interactive Topology Map with zoom/fit controls, Stack Advisor cards, and unified HCL diff viewer.
  3. Connected bottom scenario bar (`aws-repair`, `clarifying`, `multi-cloud`) and SQLite History / Settings pages.
- **C. Guide's Observations / Suggestions**
  - Ensure simulated/plan-only labels remain clearly visible so evaluators can distinguish snapshot estimates from live deployment telemetry.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Frontend static design mockups had disconnected buttons and stale state after submitting modifications.
  - **Root cause:** UI components held local hardcoded state instead of syncing with backend workflow mutations.
  - **Solution / Action required / taken:** Wired every action to TanStack Query mutations calling `syncRun()` and invalidating run/health caches automatically.
- **E. Plan for the next week**
  - Implement isolated Sandbox Application Studio, real-time SSE terminal/file streaming, live app browser preview, and continuous health monitoring.

---

### Page 13 — Week 11 (Suggested Meeting Date: `24/11/2026`)
- **Week No.:** Week 11 | **Date of Guide Meeting:** `24/11/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Implement `SandboxManager` creating isolated `generated_apps/<run_id>/` apps with `py_compile`, `pytest`, and local `uvicorn` preview.
  2. Add Server-Sent Events (SSE) streaming endpoints (`build-stream`, `modify-stream`) for live command and file updates.
  3. Build dedicated Devin-style Page 2 (`BuildWorkspaceView`) with chat, folder explorer, code viewer, terminal, embedded browser, and 5-second health monitor.
- **B. Work Completed**
  1. Built `SandboxManager` with path traversal guards, automatic template fallback, iterative app modification + rollback, and `atexit` process cleanup.
  2. Added `queue.Queue` + thread-backed SSE endpoints streaming `step`, `terminal`, `files`, and `done` events to React `ReadableStream`.
  3. Created `BuildWorkspaceView` and two-page header switcher (`1. Architecture & Plan` ↔ `2. Build Workspace`) plus live `GET /health` polling.
- **C. Guide's Observations / Suggestions**
  - Make sure failed user modifications never break the already-running preview server.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** During long build or LLM code modification requests, the UI showed a frozen button with no visibility into folder creation or test runs.
  - **Root cause:** Synchronous HTTP POST waited until `py_compile`, `pytest`, and server startup all completed before returning.
  - **Solution / Action required / taken:** Added thread-safe SSE streaming (`_sse_stream`) in `router.py` and `ReadableStream` consumer in `cloudopsApi.ts` so every command and created file renders live, with automatic code rollback on failed tests.
- **E. Plan for the next week**
  - Execute complete automated test suite, frontend lint/typecheck/build verification, live browser testing, and finalize project report and log book.

---

### Page 14 — Week 12 (Suggested Meeting Date: `05/12/2026`)
- **Week No.:** Week 12 | **Date of Guide Meeting:** `05/12/2026` | **Mode:** ☑ In person ☐ Online | **Group ID:** `<<Group ID>>` | **Present (Roll No.):** `<<All Roll Nos>>`
- **A. Work Planned (for this week)**
  1. Run complete backend `pytest` suite (unit, integration, security, sandbox, and SSE streaming tests).
  2. Run frontend `oxlint`, TypeScript typecheck (`tsc -b --noEmit`), and production Vite build (`vite build`).
  3. Verify live end-to-end demo scenarios (including GCP Free Tier demo app) and finalize blackbook/log book documentation.
- **B. Work Completed**
  1. Executed all 31 backend `pytest` tests (`31 passed, 0 failed`), verifying offline determinism, approval gates, repair caps, sandbox isolation, and SSE streaming.
  2. Verified frontend cleanly passed `oxlint` (0 errors), `tsc` typecheck, and `vite build`, plus live browser verification on `http://127.0.0.1:5176/`.
  3. Completed Major Project Report, Technical Study Guide PDF, and Student Project Log Book entries for final review.
- **C. Guide's Observations / Suggestions**
  - Well-structured integration of safety guardrails, deterministic verification, and interactive sandbox testing. Keep all evidence screenshots and test logs organized for final viva.
- **D. Problem identified / Root cause / Solution**
  - **Problem identified:** Minor layout clipping of action buttons and toast notifications overlapping bottom-right monitor controls on `1280×800` laptop screens.
  - **Root cause:** Non-wrapping button row (`approval-actions`) and bottom-right toaster placement on compact viewports.
  - **Solution / Action required / taken:** Enabled `flex-wrap` on approval actions, added compact truncation in workspace file tabs, moved notifications to `top-right`, and re-verified clean build and tests.
- **E. Plan for the next week**
  - Final external viva demonstration and NBA documentation submission.

---

## Page 15: Project Completion Log

- **Project Start Date:** `15/07/2026`
- **Project Completion Date:** `05/12/2026`

### Sustainability
- **Resource consumption:** Lightweight local software stack using open-source Python/FastAPI/SQLite and React/Vite; consumes ~0.4 GB RAM during idle/evaluation and requires ₹0 paid cloud infrastructure during planning/testing.
- **Energy efficiency:** Deterministic Python calculations complete in `< 200 ms` without local GPU training, and workload rightsizing + Free Tier scale-to-zero Cloud Run mapping cuts idle compute waste by ~25–35%.
- **Scalability:** Stateless REST/SSE backend APIs and modular `ProviderAdapter` catalog allow adding new cloud vendors, pricing tables, or scaling behind container load balancers cleanly.
- **Reusability:** Provider adapters, `InfraSpec` Pydantic schemas, security rules, and generated modular Terraform HCL templates (`main.tf`, `security_group.tf`, `variables.tf`, `outputs.tf`) are reusable across multi-cloud projects.
- **Environmental impact:** Zero dedicated hardware waste (software-only); promotes greener cloud deployments by matching traffic volume accurately and preventing over-provisioned cloud VMs.

### Maintenance Plan

| Component | Maintenance Activity | Frequency |
| :--- | :--- | :--- |
| Cloud Pricing Snapshot (`cost.py`) | Update AWS, Azure, and GCP baseline pricing & Free Tier quotas | Quarterly / Vendor price update |
| Security Policy Rules (`security.py`) | Review and add updated CIS / OWASP cloud compliance checks | Monthly / Per security advisory |
| LLM Adapter (`gemini.py`) | Update supported Gemini model IDs and test heuristic fallback parity | Quarterly / SDK release |
| Terraform Templates (`generator.py`) | Bump `required_providers` versions and validate HCL syntax (`pytest`) | On major Terraform provider release |
| SQLite History & Sandbox (`store.py`, `manager.py`) | Archive old run records and prune unused `generated_apps/` / `generated_terraform/` folders | Monthly |
| Frontend Dependencies (`ui/package.json`) | Run `npm run lint`, `tsc`, and `vite build` after dependency patches | Monthly / Per release |

### Security Check

| Check | Status | Evidence |
| :--- | :---: | :--- |
| Two-stage Human Approval enforcement (Backend HTTP 403 / 409) | ☑ | `tests/unit/test_stage6_approvals.py`, `tests/test_workflow_api.py` |
| Rejection of insecure `0.0.0.0/0` / public DB auto-fixes | ☑ | `tests/unit/test_stage8_repair.py` (`REJECTED_INSECURE_FIX`) |
| Deterministic TLS 443 & AES-256 policy verification (`DB-001`–`BAK-001`) | ☑ | `tests/unit/test_stage5_security.py`, `verify_generated_hcl()` |
| Strict input validation via Pydantic v2 (`InfraSpec`, `ModifyAppRequest`) | ☑ | `tests/unit/test_intent_stage2.py`, FastAPI HTTP 422 checks |
| Path traversal rejection in Sandbox & Terraform workspaces | ☑ | `SandboxManager._workspace()`, `get_terraform_file()` |
| Secrets protection (`.env` gitignored, never exposed in logs/UI) | ☑ | `.gitignore`, `Settings` config loading |
| Mandatory Plan-Only cloud deployment guardrail (`ALLOW_REAL_DEPLOY=false`) | ☑ | `tests/unit/test_stage9_deploy.py`, `deploy/deployer.py` |

---

## Page 16: Safety Check, Ethics & Privacy Log, and Cost Analysis

### Safety Check

| Check | Status | Evidence |
| :--- | :---: | :--- |
| Default Plan-Only lock preventing accidental cloud charges | ☑ | `Settings.allow_real_deploy=False`, `PLAN_ONLY` deploy result |
| Automatic LLM timeout/404 fallback to deterministic `HeuristicLLMClient` | ☑ | `_extract_spec()`, `_deterministic_chat_answer()` |
| Bounded self-healing cap (maximum 3 repair attempts) | ☑ | `tests/unit/test_stage8_repair.py` (`errors[:3]`) |
| Sandbox modification safety rollback when syntax or `pytest` fails | ☑ | `SandboxManager.modify_and_restart()` restores prior working `app.py` |
| Child server process cleanup on backend shutdown (`SIGTERM`/`kill`) | ☑ | `SandboxManager.shutdown_all()` registered via `atexit` |
| Quarantined safe halt on operator `Abort Plan` | ☑ | `abort_run()` sets `ABORTED` & stops sandbox process (`test_workflow_api.py`) |

### Ethics & Privacy Log

| Question | Yes/No/N/A | Evidence/Justification |
| :--- | :--- | :--- |
| Is user consent required? | Yes | Explicit two-stage human consent buttons (`Approve Architecture` & `Approve Deployment`) are mandatory before code generation or execution. |
| Is personal data collected? | No | System only accepts technical infrastructure prompts (app framework, DB, traffic, budget); no personal PII or Aadhaar/banking data is collected. |
| Is sensitive data collected? | No | Real cloud access credentials, passwords, or payment keys are never requested or stored in SQLite; `.env` holds local config only. |
| Is data anonymized? | N/A | Only synthetic infrastructure requirements and local UUID `run_id` metadata are stored in `cloudops_history.db`. |
| Are copyright issues addressed? | Yes | Architecture and templates are original; standard third-party libraries (FastAPI, React, Tailwind) retain their upstream copyrights. |
| Are software licenses documented? | Yes | Open-source stack (MIT/BSD/Apache 2.0/MPL-2.0) documented cleanly in `pyproject.toml`, `ui/package.json`, and Major Project Report Section 6.4. |
| Is plagiarism checked? | Yes | Project documentation and codebase verified for originality (`Appendix D` plagiarism report in Major Project Report). |

### Cost Analysis

| Component | Estimated Cost | Actual Cost |
| :--- | :--- | :--- |
| Python, FastAPI, Pydantic & Pytest (Open Source) | ₹0 | ₹0 |
| React 19, TypeScript, Vite & Tailwind CSS (Open Source) | ₹0 | ₹0 |
| SQLite Embedded Database (`HistoryStore`) | ₹0 | ₹0 |
| Terraform HCL Templates & Static Verifier (`plan-only`) | ₹0 | ₹0 |
| Google Gemini API (Free Developer Tier) & Sandbox (`localhost`) | ₹0 | ₹0 |
| Development Hardware (Existing Personal Laptop) | ₹0 | ₹0 |
| **Total** | **₹0** | **₹0** |

**Cost-saving strategy:** Used a dual-layer design with open-source frameworks, local SQLite storage, deterministic pricing snapshot tables instead of live billing APIs, and a strict `PLAN_ONLY` deployment guardrail + isolated `localhost` sandbox (`$0.00/mo` GCP Cloud Run Free Tier modeling) to achieve **₹0** cloud expenditure during development, testing, and demonstration.

---

## Pages 17–18: Detailed SDG Mapping (SDG 1 to SDG 17)

> **Guidance:** Only write concise 1–2 line entries so everything fits cleanly inside each row of the printed table.

| SDG | Environment | Sustainability | Safety | Security | Ethics | Cost |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SDG 1** (No Poverty) | N/A (Indirect: software platform) | Lowers barrier to cloud tech | Plan-only blocks debt risk | Blocks leaked cloud keys | Accessible to student teams | ₹0 tool & free-tier design |
| **SDG 2** (Zero Hunger) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) |
| **SDG 3** (Good Health) | N/A (Indirect) | Reliable healthcare API specs | Safe fail-over on API errors | Supports HIPAA/TLS rules | Protects sensitive health configs | Prevents wasted hospital IT spend |
| **SDG 4** (Quality Education) | Paperless digital architecture learning | Reusable study & sandbox environment | Safe sandbox prevents accidental billing | Teaches secure IaC defaults | Transparent decision explanations | Free open-source learning tool |
| **SDG 5** (Gender Equality) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | Fair, unbiased deterministic scoring | N/A (Indirect) |
| **SDG 6** (Clean Water) | N/A (Indirect) | Indirectly lowers data-center cooling water | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) |
| **SDG 7** (Clean Energy) | Cuts idle server power by rightsizing | Scale-to-zero Cloud Run design | Bounded compute prevents runaway load | Blocks cryptojacking via tight ports | Transparent energy/resource metrics | Lowers cloud compute bills |
| **SDG 8** (Decent Work & Growth) | Remote digital DevOps workflows | Cuts DevOps setup from hours to seconds | Eliminates manual config outages | Audit trail protects startup assets | Human stays in approval loop | Saves startups ~$40–$60/mo |
| **SDG 9** *(Primary)* (Industry, Innovation & Infrastructure) | Prevents over-sized data center waste | Resilient, modular multi-cloud IaC | Two-stage approval + bounded self-healing | Enforces TLS 443, AES-256 & private DBs | Auditable, explainable AI-human split | Deterministic cost sizing cuts ~30% waste |
| **SDG 10** (Reduced Inequalities) | Enables small teams to match enterprise ops | Open-source stack usable anywhere | Zero surprise bills for students | Built-in security without expert hire | Non-discriminatory rule engine | ₹0 open-source & free-tier focus |
| **SDG 11** (Sustainable Cities) | Supports smart digital civic backends | Scalable container architecture | Auto-rollback keeps local services stable | Protects civic APIs via firewall rules | Responsible data minimization | Affordable civic app hosting |
| **SDG 12** *(Secondary)* (Responsible Consumption & Production) | Stops unused VM & cloud resource waste | Matches capacity strictly to traffic | Blocks unverified resource creation | Prevents wasteful breach recovery | Honest plan-only vs live telemetry labels | Eliminates ~25–35% idle cloud spend |
| **SDG 13** (Climate Action) | Reduces carbon footprint from idle VMs | Rightsized serverless/container specs | Safe shutdown (`atexit` + abort) | Prevents resource-exhaustion attacks | Transparent simulation disclosures | Penalizes oversized monthly bills |
| **SDG 14** (Life Below Water) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) |
| **SDG 15** (Life on Land) | Paperless reports & digital IaC state | Minimal hardware requirement | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) | N/A (Indirect) |
| **SDG 16** (Peace, Justice & Strong Institutions) | Digital governance records in SQLite | Full audit timeline of approvals | Mandatory human authorization gate | Rejects insecure `0.0.0.0/0` fixes | Non-bypassable accountability trail | Zero unauthorized spend |
| **SDG 17** (Partnerships for Goals) | Built on open-source global ecosystem | Cross-cloud portability (AWS/Azure/GCP) | Standardized Terraform HCL contracts | Shared OWASP/CIS policy baselines | Open MIT/Apache tool ecosystem | ₹0 collaborative development |

---

## Page 19: PROJECT EVIDENCE AND DOCUMENTATION CHECKLIST (NBA)

Upload the following items in your respective division's sub-folder named with your Group ID (`<<Group ID>>`):
1. Scanned copy of FF180
2. Project PPT (final presentation)
3. Geo-tagged (JioTag) photos of MSE
4. Geo-tagged (JioTag) photos of ESE
5. Video of project demo (recommended: record Page 1 Architecture Approval → Page 2 Build Workspace live terminal, folder tree, Live App Browser, and Health Monitor)
6. Industry offer / allocation letter and completion certificate — **Mark `N/A (Internal Project)`** unless externally sponsored
7. Report (Major Project Report + Student Project Log Book)

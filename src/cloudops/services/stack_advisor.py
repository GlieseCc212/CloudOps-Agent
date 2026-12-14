"""Deterministic workload-to-language/framework and cloud-fit advisor."""

from __future__ import annotations

from cloudops.schemas.infrastructure import InfraSpec
from cloudops.schemas.workflow import StackOptionModel, StackRecommendationModel


def recommend_stacks(request: str, spec: InfraSpec) -> StackRecommendationModel:
    """Rank suitable languages, frameworks, databases, and cloud targets for the workload."""
    lower = request.lower()
    users = spec.expected_users_per_day or 5000

    if any(tok in lower for tok in ("ai", "ml", "llm", "chatbot", "inference", "rag", "fastapi", "python")):
        workload_type = "AI / Async Data API"
        summary = "Prioritizes async I/O throughput, Python ML ecosystem support, and containerized autoscaling."
        candidates = [
            StackOptionModel(
                language="Python",
                framework="FastAPI",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (ECS Fargate / Cloud Run)",
                best_cloud="AWS",
                fit_score=96,
                strengths=["Async ASGI performance", "Native AI/ML & Pydantic ecosystem", "Fast iteration"],
                tradeoffs=["Higher memory footprint than compiled Go/Rust binaries"],
                reason="Best overall fit for AI-enabled APIs, data validation, and rapid delivery.",
            ),
            StackOptionModel(
                language="Go",
                framework="Gin",
                recommended_database=spec.database or "Redis",
                compute_model="Managed Containers (Cloud Run / ECS Fargate)",
                best_cloud="GCP",
                fit_score=89,
                strengths=["Ultra-low latency", "Small container image size", "High concurrency"],
                tradeoffs=["Smaller native ML/LLM library ecosystem than Python"],
                reason="Strong alternative when raw gateway concurrency matters more than Python ML libraries.",
            ),
            StackOptionModel(
                language="TypeScript",
                framework="Node.js",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Serverless / Containers (Cloud Run / Lambda)",
                best_cloud="GCP",
                fit_score=85,
                strengths=["Unified JS/TS stack", "Rich streaming SDKs", "Low cold-start with serverless"],
                tradeoffs=["Single-threaded CPU-bound tasks require worker offloading"],
                reason="Good fit when frontend and backend teams share TypeScript.",
            ),
        ]
    elif any(tok in lower for tok in ("game", "multiplayer", "realtime", "real-time", "websocket", "streaming", "chat", "socket")):
        workload_type = "Real-Time / Low-Latency Backend"
        summary = "Prioritizes low tail latency, lightweight concurrency, and fast in-memory state."
        candidates = [
            StackOptionModel(
                language="Go",
                framework="Go",
                recommended_database=spec.database or "Redis",
                compute_model="Managed Containers (Cloud Run / ECS Fargate)",
                best_cloud="GCP",
                fit_score=96,
                strengths=["Goroutine concurrency", "Predictable p99 latency", "Fast container startup"],
                tradeoffs=["Less expressive type system than Rust for complex domain invariants"],
                reason="Ideal for real-time telemetry, WebSocket fan-out, and lightweight game/chat backends.",
            ),
            StackOptionModel(
                language="Rust",
                framework="Rust",
                recommended_database=spec.database or "Redis",
                compute_model="Managed Containers (ECS Fargate / Cloud Run)",
                best_cloud="AWS",
                fit_score=91,
                strengths=["Zero GC pauses", "Memory safety", "Maximum throughput per vCPU"],
                tradeoffs=["Longer compile times and steeper engineering ramp-up"],
                reason="Best when strict deterministic latency and minimal compute cost are critical.",
            ),
            StackOptionModel(
                language="TypeScript",
                framework="Node.js",
                recommended_database=spec.database or "Redis",
                compute_model="Managed Containers",
                best_cloud="AWS",
                fit_score=86,
                strengths=["Mature WebSocket tooling", "Rapid prototyping", "Non-blocking event loop"],
                tradeoffs=["Garbage collection spikes under heavy binary framing"],
                reason="Practical when speed of feature development outweighs raw CPU efficiency.",
            ),
        ]
    elif any(tok in lower for tok in ("fintech", "bank", "regulated", "hipaa", "fedramp", "soc2", "enterprise", "erp", "java", "spring", "dotnet", ".net")):
        workload_type = "Regulated Enterprise Workload"
        summary = "Prioritizes strict static typing, compliance governance, and mature enterprise cloud IAM."
        candidates = [
            StackOptionModel(
                language="Java",
                framework="Spring Boot",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (ECS Fargate / AKS)",
                best_cloud="AWS",
                fit_score=95,
                strengths=["Mature compliance/audit libraries", "Strong static typing", "Long-term LTS stability"],
                tradeoffs=["Higher baseline RAM usage and slower cold starts"],
                reason="Industry standard for regulated financial, enterprise, and high-governance systems.",
            ),
            StackOptionModel(
                language="C#",
                framework=".NET",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Azure Container Apps",
                best_cloud="Azure",
                fit_score=93,
                strengths=["Native Azure RBAC/Entra ID integration", "High AOT throughput", "Enterprise tooling"],
                tradeoffs=["Best ecosystem synergy is tightly coupled to Azure"],
                reason="Top choice for Microsoft-centric enterprises and Azure-hosted regulated services.",
            ),
            StackOptionModel(
                language="Python",
                framework="FastAPI",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (ECS Fargate)",
                best_cloud="AWS",
                fit_score=90,
                strengths=["Schema-validated contracts (Pydantic)", "Rapid compliance iteration", "Lower ops overhead"],
                tradeoffs=["Requires disciplined static type checking in CI"],
                reason="Strong lightweight alternative when rapid delivery and strict request validation are needed.",
            ),
        ]
    elif any(tok in lower for tok in ("frontend", "static", "react", "next.js", "nextjs", "blog", "saas", "ecommerce", "e-commerce", "store")):
        workload_type = "Web / Full-Stack SaaS"
        summary = "Prioritizes SSR/edge responsiveness, developer velocity, and cost-efficient scaling."
        candidates = [
            StackOptionModel(
                language="TypeScript",
                framework="Next.js",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Serverless / Containers (Cloud Run / Amplify)",
                best_cloud="GCP",
                fit_score=95,
                strengths=["Unified React SSR + API routes", "Strong SEO & edge caching", "Shared TypeScript types"],
                tradeoffs=["Serverless cold-start tuning needed for heavy backend jobs"],
                reason="Best full-stack framework for modern customer-facing web apps and SaaS storefronts.",
            ),
            StackOptionModel(
                language="TypeScript",
                framework="React Web App",
                recommended_database=spec.database,
                compute_model="Object Storage + CDN / Lightweight Container",
                best_cloud="AWS",
                fit_score=91,
                strengths=["Lowest hosting cost for static SPAs", "Zero DB overhead when static", "Global CDN"],
                tradeoffs=["Requires separate backend API for protected server logic"],
                reason="Optimal when serving a client-side SPA with minimal monthly infrastructure spend.",
            ),
            StackOptionModel(
                language="Python",
                framework="Django",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (ECS Fargate / Container Apps)",
                best_cloud="AWS",
                fit_score=88,
                strengths=["Batteries-included admin & ORM", "Built-in auth/CSRF hardening", "Rapid CRUD delivery"],
                tradeoffs=["Monolithic scaling requires careful database connection pooling"],
                reason="Great for data-driven web portals, admin dashboards, and internal tools.",
            ),
        ]
    else:
        workload_type = "High-Concurrency Service" if users >= 15000 else "General Cloud API Service"
        summary = (
            "Balances high throughput and container efficiency for elevated daily traffic."
            if users >= 15000
            else "Balances developer productivity, managed database reliability, and predictable cost."
        )
        candidates = [
            StackOptionModel(
                language="Python",
                framework="FastAPI",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (ECS Fargate)",
                best_cloud="AWS",
                fit_score=94,
                strengths=["Clean OpenAPI contracts", "High async I/O throughput", "Fast team onboarding"],
                tradeoffs=["Less raw CPU throughput than Go under heavy compute"],
                reason="Well-balanced default for modern REST APIs and cloud-native services.",
            ),
            StackOptionModel(
                language="Go",
                framework="Go",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (Cloud Run / ECS Fargate)",
                best_cloud="GCP",
                fit_score=93 if users >= 15000 else 89,
                strengths=["Low memory footprint", "Fast autoscaling", "Compiled static binary"],
                tradeoffs=["Slightly more verbose boilerplate for business CRUD"],
                reason="Top pick for cost-efficient scaling and high-throughput API traffic.",
            ),
            StackOptionModel(
                language="TypeScript",
                framework="Node.js",
                recommended_database=spec.database or "PostgreSQL",
                compute_model="Managed Containers (Cloud Run / ECS)",
                best_cloud="GCP",
                fit_score=87,
                strengths=["Massive npm ecosystem", "Shared frontend/backend language", "Quick prototyping"],
                tradeoffs=["Requires runtime memory tuning at higher concurrency"],
                reason="Strong choice for JavaScript/TypeScript engineering teams.",
            ),
        ]

    active_app = (spec.application or "").strip().lower()
    matched = False
    for option in candidates:
        is_match = bool(
            active_app
            and (
                active_app == option.framework.lower()
                or active_app == option.language.lower()
                or (active_app == "express" and option.framework == "Node.js")
                or (active_app == "spring" and option.framework == "Spring Boot")
            )
        )
        option.selected = is_match
        if is_match:
            matched = True

    if not matched and candidates:
        candidates[0].selected = bool(active_app == "")

    return StackRecommendationModel(
        workload_type=workload_type,
        summary=summary,
        options=candidates,
    )


def provider_fit_scores(spec: InfraSpec, request: str) -> dict[str, tuple[int, str]]:
    """Compute framework- and workload-aware fit scores and rationales across AWS, Azure, and GCP."""
    req_lower = request.lower()
    app_lower = (spec.application or "").lower()
    regulated = any(tok in req_lower for tok in ("regulated", "fedramp", "soc2", "hipaa", "pci"))

    aws_fit = 93
    azure_fit = 88
    gcp_fit = 86
    aws_reason = "Strong FedRAMP/SOC2 IAM governance and managed Fargate/RDS isolation."
    azure_reason = "Enterprise RBAC integration with Container Apps and managed databases."
    gcp_reason = "Competitive serverless container pricing with Cloud Run and Cloud SQL."

    if app_lower in (".net", "dotnet", "c#"):
        azure_fit, aws_fit, gcp_fit = 98, 89, 82
        azure_reason = "First-class .NET ecosystem, Entra ID, and Azure Container Apps integration."
    elif app_lower in ("next.js", "nodejs", "node.js", "express", "go", "rust") and not regulated:
        gcp_fit, aws_fit, azure_fit = 94, 91, 86
        gcp_reason = "Cloud Run scales stateless Node.js/Go/Next.js containers to zero with lowest baseline cost."
    elif app_lower in ("java", "spring", "spring boot"):
        aws_fit, azure_fit, gcp_fit = 95, 92, 85
        aws_reason = "Mature JVM support on ECS/EKS with enterprise IAM and RDS integration."

    if regulated or spec.security_level == "high":
        aws_fit = max(aws_fit, 97)
        if app_lower not in (".net", "dotnet", "c#"):
            gcp_fit = min(gcp_fit, 76 if regulated else 86)
            if regulated:
                gcp_reason = "Lowest baseline compute cost via Cloud Run, with narrower compliance fit for regulated workloads."

    if "aws" in req_lower and "vs" not in req_lower and "compare" not in req_lower:
        aws_fit = max(aws_fit, 97)
    if "azure" in req_lower and "vs" not in req_lower and "compare" not in req_lower:
        azure_fit = max(azure_fit, 96)
    if ("gcp" in req_lower or "google cloud" in req_lower) and "vs" not in req_lower and "compare" not in req_lower:
        gcp_fit = max(gcp_fit, 96)
    if any(tok in req_lower for tok in ("free tier", "always free", "free service", "$0")):
        gcp_fit = max(gcp_fit, 97)
        gcp_reason = "GCP Cloud Run Always Free tier (2M requests/mo, scale-to-zero) fits $0 demo hosting."

    return {
        "AWS": (aws_fit, aws_reason),
        "Azure": (azure_fit, azure_reason),
        "GCP": (gcp_fit, gcp_reason),
    }

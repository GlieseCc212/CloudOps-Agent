# API contract

## Implemented endpoints

`GET /health` returns a small service-health response for local development, deployment probes, and automated tests. It must not reveal secrets or deployment information.

Example response:

```json
{
  "status": "ok",
  "service": "CloudOps-Agent",
  "environment": "development"
}
```

`status: "ok"` means this API process can answer the request. It does not assert that a cloud provider, LLM, database, or Terraform is available.

`POST /api/analyze` accepts `{"request": "..."}` and returns the typed requirements, provider options, demo cost breakdowns, security findings, recommendation, and explanation.

`POST /api/analyses/{analysis_id}/approve` generates review-only Terraform artifacts for an in-memory analysis. It does not invoke Terraform, access cloud credentials, or deploy resources.

## Future API direction

The API will later expose request submission, specification review, analysis/recommendation retrieval, approvals, validation results, deployment status, and monitoring results. Payloads will use Pydantic models and versioned response schemas.

REST is an HTTP design style in which resources/actions are represented through predictable URLs, HTTP methods, request data, and response status codes. FastAPI will provide typed request validation and automatically generated OpenAPI documentation.

# Deployment lifecycle

No deployment capability is implemented. V1 can generate a review-only Terraform artifact after architecture approval; it never invokes Terraform or accesses a cloud account.

## Future safe lifecycle

1. Approved architecture and infrastructure specification.
2. Deterministic Terraform rendering.
3. `terraform fmt`, schema checks, policy scan, `terraform validate`, and `terraform plan`.
4. User reviews the exact plan and explicitly approves apply.
5. Deployment runs in a selected sandbox/environment with least-privileged credentials.
6. The system queries cloud APIs/endpoints to verify expected resources and security posture.
7. Results, plans, approvals, errors, and verification evidence are persisted.

Terraform is declarative Infrastructure as Code: files describe desired resources. `plan` previews changes; `apply` requests the provider to make them. Terraform state must be protected because it can contain sensitive metadata.

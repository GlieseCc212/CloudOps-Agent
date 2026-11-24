# Security and safety model

## Non-negotiable controls

- No credentials, API keys, Terraform state containing secrets, or `.env` files are committed to Git.
- Configuration comes from environment variables; a committed `.env.example` contains names only.
- Database public exposure, broad firewall rules, privileged IAM, missing encryption, and unsafe ports are explicit policy checks.
- Infrastructure creation, mutation, deletion, and IAM changes require an approval gate and audit record.
- Production and sandbox credentials/environments remain separate.
- Terraform is formatted, validated, scanned, and planned before apply.
- Deployment success is reported only after actual-state verification.

## Approval lifecycle

`detect/plan -> explain -> preview -> explicit approval -> execute -> verify -> audit record`

## V1 behavior

V1 applies deterministic planning rules for private databases, HTTPS, encryption, public data-resource language, and unrestricted firewall language. Findings state that they evaluate a proposed plan, not an actual cloud account. Architecture approval permits generation of review-only Terraform files; it does not execute Terraform or deployment.

Later phases will define identity, authorization, encrypted secrets management, approval persistence, and retention rules. Until then, no cloud operation exists in the project.

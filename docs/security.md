# Security

## Controls implemented

- **No secrets required**: the demo uses local example inputs only.
- **No secret printing**: the CLI avoids echoing sensitive env vars (e.g., `GITHUB_TOKEN`).
- **Git hygiene**:
  - `artifacts/` is gitignored.
  - `.env*`, private keys, credentials patterns, and Terraform state files are gitignored.
- **CI least privilege**: GitHub Actions workflow declares minimal `permissions` and uses `persist-credentials: false`.
- **Auditability**: the report is deterministic from inputs and can be attached to change records.

## Least privilege guidance

- In real environments, CI should default to read-only permissions and request escalations only for the job that needs it.
- Release promotions should require approvals and immutable build artifacts.

## Out of scope (intentional)

- Direct integration with AWS/Azure/GCP APIs. This repo is designed to be runnable on a clean machine with no network access.


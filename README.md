# 47-iac-delivery-incident-guardrails

A portfolio-grade, runnable guardrails toolkit that makes DevOps work safer and faster by catching common failure modes **before** they hit production:

- Infrastructure & automation drift (inconsistent IaC changes across environments).
- CI/CD delivery friction (slow/flaky pipelines and risky releases).
- Reliability under SLA pressure (incidents, MTTR, and “unknown unknowns”).

## What breaks in real orgs (and why it hurts)

Teams ship changes across multiple environments and geographies. Without consistent guardrails:

- Environments diverge silently until a deploy fails or a rollback becomes unsafe.
- Pipelines become “tribal knowledge”, flakes pile up, and releases get delayed.
- On-call turns into firefighting because runbooks and ownership are unclear.

This repo provides **deterministic, local checks** that generate an interview-friendly report and fail fast when key controls are violated.

## Architecture (inputs → checks → outputs → runbooks)

1. **Inputs** (`examples/`): sanitized but realistic data for IaC state, release plans, and incident timelines.
2. **Checks** (`src/portfolio_proof/`): drift/policy checks, CI/CD guardrails, release readiness rules, and incident/SLA hygiene.
3. **Outputs** (`artifacts/`): a Markdown report you can attach to a PR or change record.
4. **Runbooks** (`docs/runbooks/`): concrete steps to remediate each class of failure.

See `docs/architecture.md`.

## Quick start

```bash
make setup
make demo
```

Open `artifacts/report.md`.

## Demo: how it maps to the top pain points

The report is organized to directly demonstrate:

1. **Infrastructure drift + fragile automation**: compares desired vs. actual state and enforces baseline controls.
2. **Delivery friction**: checks that CI runs predictable quality gates and avoids common workflow foot-guns.
3. **Reliability under on-call pressure**: validates runbook coverage and produces incident metrics (MTTR) from sample data.

To validate (non-zero exit on violations):

```bash
PYTHONPATH=src python3 -m portfolio_proof validate --examples examples
```

## Security (what we do and what we don’t)

- No secrets are required for the demo and `artifacts/` is gitignored.
- The tooling avoids printing sensitive env vars and includes lightweight secret-pattern scanning.
- Out of scope: real cloud API calls (AWS/Azure/GCP). Inputs are modeled locally to keep the demo deterministic.

See `docs/security.md`.


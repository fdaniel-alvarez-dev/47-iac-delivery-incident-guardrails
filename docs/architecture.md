# Architecture

## Goal

Provide a **deterministic, local** way to demonstrate three DevOps outcomes that show up in real roles:

1. Reduce infrastructure drift by making changes reviewable and policy-checked.
2. Reduce delivery friction by enforcing predictable CI/CD quality gates.
3. Reduce incident pain by standardizing runbooks and measuring MTTR against targets.

## Data flow

1. **Examples** (`examples/`) provide sanitized source-of-truth inputs:
   - IaC desired vs actual state snapshots (JSON)
   - Release plan (JSON)
   - Incident timeline sample (JSON)
2. The CLI runs checks and emits findings:
   - `python3 -m portfolio_proof validate` returns non-zero on high severity violations.
   - `python3 -m portfolio_proof report` writes `artifacts/report.md`.
3. Findings point to remediation runbooks under `docs/runbooks/`.

## Threat model notes (portfolio-scale)

### Assets
- Repository content (source, examples, docs).
- Local environment variables (including potential tokens).
- Generated artifacts.

### Threats & mitigations
- **Accidental secret disclosure**: do not print tokens; `.env*`, key material and artifacts are gitignored; secret-pattern scanning exists.
- **Unsafe CI permissions**: CI workflow declares minimal permissions and avoids persisting credentials.
- **False sense of safety**: checks are intentionally narrow and documented; runbooks emphasize verification steps and rollback planning.

### Assumptions
- Python 3.11+ is available.
- Demo runs without cloud access; inputs model multi-environment realities.


# Runbook: IaC drift & baseline controls

## When to use

- A change is ready to merge/deploy and you need to confirm environments won’t drift.
- A production issue suggests configuration drift (works in staging, breaks in prod).

## Signals

- Resources exist in “actual” but not “desired”.
- Required tags are missing (`owner`, `env`, `cost_center`).
- Storage resources are not encrypted or are publicly accessible.

## Steps

1. Identify drifted resources (IDs/types) in `artifacts/report.md`.
2. Decide the desired direction:
   - **Reconcile to desired**: update infrastructure to match desired state.
   - **Update desired**: if the drift is legitimate, update desired state and document rationale.
3. Enforce baseline controls:
   - Add/normalize tags.
   - Ensure encryption is enabled.
   - Ensure public access is disabled unless explicitly approved.
4. Validate again:
   - `PYTHONPATH=src python3 -m portfolio_proof validate --examples examples`

## Verification

- Drift findings are removed.
- Baseline controls pass.

## Rollback guidance

- Prefer reverting to last known good desired state snapshot.
- If state changes were applied, revert resource configuration and re-run validation.


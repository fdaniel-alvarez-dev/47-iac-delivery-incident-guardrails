# Runbook: CI/CD delivery friction (flaky/slow pipelines)

## When to use

- PRs are blocked by flaky checks or long feedback cycles.
- Builds are inconsistent across contributors or environments.

## Signals

- CI workflow lacks explicit quality gates (`make lint`, `make test`).
- Missing concurrency leads to redundant runs.
- Workflow permissions are overly broad.

## Steps

1. Review `artifacts/report.md` for CI guardrail findings.
2. Ensure the CI workflow has:
   - Explicit `make lint` and `make test`
   - `concurrency` to cancel stale runs
   - Minimal `permissions`
3. Reduce flakiness:
   - Make tests hermetic (no network dependencies for unit tests).
   - Add smoke tests that validate the demo output.
4. Validate:
   - `make lint && make test`

## Verification

- CI completes in predictable time.
- Re-runs are rarely needed; failures are actionable.

## Rollback guidance

- Revert CI changes if they block all merges; keep the guardrails in a separate PR if needed.


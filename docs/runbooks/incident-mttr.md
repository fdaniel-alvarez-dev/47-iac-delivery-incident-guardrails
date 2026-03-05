# Runbook: Incident response hygiene (MTTR + SLA)

## When to use

- An incident occurred and you need repeatable response steps.
- Post-incident review reveals missing ownership, unclear runbooks, or delayed mitigation.

## Signals

- No runbook link exists for the failure mode.
- Incident timelines are incomplete (missing start/end/impact).
- MTTR exceeds the target (example uses 60 minutes as a default).

## Steps

1. Start the timeline:
   - Capture detection time, mitigation start, and resolution time.
2. Execute mitigation:
   - Stop the bleeding (feature flag, rollback, traffic shift).
3. Communicate:
   - Update stakeholders; record customer impact.
4. Recover safely:
   - Verify SLO indicators and error budgets.
5. Post-incident:
   - Document root cause, follow-ups, and prevention guardrails.
6. Re-run the report for traceability:
   - `make demo`

## Verification

- MTTR is measured and trendable.
- Runbooks exist for repeated failure modes.

## Rollback guidance

- Prefer safe deployment rollback or traffic shift to last known good version.


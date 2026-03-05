from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from ..findings import Finding, Severity


def _parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def check_incident_hygiene(incident_path: Path, runbooks_dir: Path, target_mttr_minutes: int = 60) -> list[Finding]:
    if not incident_path.exists():
        return [
            Finding(
                severity=Severity.MEDIUM,
                category="Incident & SLA",
                title="Missing incident sample input",
                evidence=f"Expected {incident_path}",
                remediation="Add examples/ops/incident_sample.json with detected/mitigated/resolved timestamps.",
                runbook="docs/runbooks/incident-mttr.md",
            )
        ]

    data = json.loads(incident_path.read_text(encoding="utf-8"))
    required = ["detected_at", "resolved_at", "severity", "service"]
    missing = [k for k in required if not data.get(k)]
    findings: list[Finding] = []

    if missing:
        findings.append(
            Finding(
                severity=Severity.HIGH,
                category="Incident & SLA",
                title="Incident timeline incomplete",
                evidence=f"Missing fields: {', '.join(missing)}",
                remediation="Capture the minimum timeline fields to compute MTTR and improve post-incident learning.",
                runbook="docs/runbooks/incident-mttr.md",
            )
        )
        return findings

    detected = _parse_ts(str(data["detected_at"]))
    resolved = _parse_ts(str(data["resolved_at"]))
    mttr_min = int((resolved - detected).total_seconds() / 60)

    if mttr_min > target_mttr_minutes:
        findings.append(
            Finding(
                severity=Severity.HIGH,
                category="Incident & SLA",
                title="MTTR exceeds target",
                evidence=f"MTTR={mttr_min}m (target={target_mttr_minutes}m)",
                remediation="Improve detection, reduce toil via automation, and ensure runbooks are accurate and discoverable.",
                runbook="docs/runbooks/incident-mttr.md",
            )
        )
    else:
        findings.append(
            Finding(
                severity=Severity.INFO,
                category="Incident & SLA",
                title="MTTR within target",
                evidence=f"MTTR={mttr_min}m (target={target_mttr_minutes}m)",
                remediation="Keep runbooks updated and continue trend tracking.",
                runbook="docs/runbooks/incident-mttr.md",
            )
        )

    expected = {"iac-drift.md", "cicd-delivery-friction.md", "incident-mttr.md"}
    if runbooks_dir.exists():
        present = {p.name for p in runbooks_dir.glob("*.md")}
        missing_runbooks = sorted(expected - present)
        if missing_runbooks:
            findings.append(
                Finding(
                    severity=Severity.MEDIUM,
                    category="Incident & SLA",
                    title="Runbook coverage incomplete",
                    evidence=f"Missing runbooks: {', '.join(missing_runbooks)}",
                    remediation="Add runbooks for common failure modes to reduce on-call cognitive load.",
                    runbook="docs/runbooks/incident-mttr.md",
                )
            )
    else:
        findings.append(
            Finding(
                severity=Severity.MEDIUM,
                category="Incident & SLA",
                title="Runbooks directory missing",
                evidence=f"Expected {runbooks_dir}",
                remediation="Add docs/runbooks with remediation steps for drift, CI/CD, and incidents.",
                runbook="docs/runbooks/incident-mttr.md",
            )
        )

    return findings


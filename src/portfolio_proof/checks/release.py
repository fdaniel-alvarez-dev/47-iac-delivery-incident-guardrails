from __future__ import annotations

import json
from pathlib import Path

from ..findings import Finding, Severity


def check_release_readiness(release_plan_path: Path) -> list[Finding]:
    if not release_plan_path.exists():
        return [
            Finding(
                severity=Severity.HIGH,
                category="Release Readiness",
                title="Missing release plan input",
                evidence=f"Expected {release_plan_path}",
                remediation="Add examples/release/release_plan.json describing environments and promotion requirements.",
            )
        ]

    data = json.loads(release_plan_path.read_text(encoding="utf-8"))
    envs = data.get("environments") or []
    gates = set(data.get("quality_gates") or [])
    prod = data.get("prod_requirements") or {}

    findings: list[Finding] = []

    if "prod" not in envs:
        findings.append(
            Finding(
                severity=Severity.HIGH,
                category="Release Readiness",
                title="No production environment defined",
                evidence=f"environments={envs}",
                remediation="Include prod in the environment promotion chain.",
            )
        )

    for required in ("lint", "unit_tests", "smoke_tests"):
        if required not in gates:
            findings.append(
                Finding(
                    severity=Severity.MEDIUM,
                    category="Release Readiness",
                    title="Missing quality gate",
                    evidence=f"Missing gate: {required}",
                    remediation="Add the missing gate to reduce risky releases across environments.",
                )
            )

    approvals = int(prod.get("approvals", 0) or 0)
    if approvals < 1:
        findings.append(
            Finding(
                severity=Severity.HIGH,
                category="Release Readiness",
                title="Prod approvals not required",
                evidence=f"approvals={approvals}",
                remediation="Require at least one approval for production promotions.",
            )
        )

    if not bool(prod.get("rollback_plan", False)):
        findings.append(
            Finding(
                severity=Severity.HIGH,
                category="Release Readiness",
                title="Rollback plan missing",
                evidence="prod_requirements.rollback_plan is false/missing",
                remediation="Document a rollback strategy (revert, traffic shift, or feature flag).",
            )
        )

    if not prod.get("change_window"):
        findings.append(
            Finding(
                severity=Severity.LOW,
                category="Release Readiness",
                title="No change window guidance",
                evidence="prod_requirements.change_window is missing",
                remediation="Define change windows to reduce on-call risk for high-impact changes.",
            )
        )

    return findings


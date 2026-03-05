from __future__ import annotations

import re
from pathlib import Path

from ..findings import Finding, Severity


def check_cicd_workflow(workflow_path: Path) -> list[Finding]:
    if not workflow_path.exists():
        return [
            Finding(
                severity=Severity.HIGH,
                category="CI/CD Guardrails",
                title="Missing CI workflow",
                evidence=f"Expected {workflow_path}",
                remediation="Add a GitHub Actions workflow that runs lint and tests on push/PR.",
                runbook="docs/runbooks/cicd-delivery-friction.md",
            )
        ]

    text = workflow_path.read_text(encoding="utf-8", errors="replace")
    findings: list[Finding] = []

    def require(pattern: str, title: str, remediation: str, severity: Severity = Severity.MEDIUM) -> None:
        if not re.search(pattern, text, flags=re.MULTILINE):
            findings.append(
                Finding(
                    severity=severity,
                    category="CI/CD Guardrails",
                    title=title,
                    evidence=f"{workflow_path} missing pattern: {pattern}",
                    remediation=remediation,
                    runbook="docs/runbooks/cicd-delivery-friction.md",
                )
            )

    require(r"on:\s*(\n|\r\n)\s*push:", "CI not triggered on push", "Add push trigger so mainline remains green.", Severity.HIGH)
    require(
        r"on:\s*(\n|\r\n)(?:.|\n)*?\s*pull_request:",
        "CI not triggered on pull requests",
        "Add pull_request trigger so guardrails run before merge.",
        Severity.HIGH,
    )
    require(r"permissions:\s*(\n|\r\n)\s*contents:\s*read", "CI permissions not least-privilege", "Declare minimal permissions (contents: read).")
    require(r"concurrency:", "Missing concurrency (wasted CI cycles)", "Add concurrency to cancel stale runs and reduce delivery friction.")
    require(r"make lint", "Lint gate missing", "Run make lint in CI to catch issues early.", Severity.HIGH)
    require(r"make test", "Test gate missing", "Run make test in CI to prevent risky releases.", Severity.HIGH)
    require(r"persist-credentials:\s*false", "Checkout persists credentials", "Set persist-credentials: false to avoid leaking credentials.")
    require(r"timeout-minutes:", "No job timeout", "Set timeout-minutes to avoid stuck CI runs.")

    return findings


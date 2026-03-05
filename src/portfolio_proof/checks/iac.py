from __future__ import annotations

import json
from pathlib import Path

from ..findings import Finding, Severity


REQUIRED_TAGS = {"owner", "env", "cost_center"}


def _load_resources(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    resources = data.get("resources", [])
    if not isinstance(resources, list):
        raise ValueError(f"{path} must contain a list under 'resources'")
    return resources


def _index_by_id(resources: list[dict]) -> dict[str, dict]:
    idx: dict[str, dict] = {}
    for r in resources:
        rid = str(r.get("id", "")).strip()
        if not rid:
            continue
        idx[rid] = r
    return idx


def check_iac_drift_and_policy(iac_dir: Path) -> list[Finding]:
    desired_path = iac_dir / "desired_state.json"
    actual_path = iac_dir / "actual_state.json"
    if not desired_path.exists() or not actual_path.exists():
        return [
            Finding(
                severity=Severity.HIGH,
                category="IaC Drift & Policy",
                title="Missing IaC example inputs",
                evidence=f"Expected {desired_path} and {actual_path}",
                remediation="Add desired_state.json and actual_state.json under examples/iac/.",
                runbook="docs/runbooks/iac-drift.md",
            )
        ]

    desired = _index_by_id(_load_resources(desired_path))
    actual = _index_by_id(_load_resources(actual_path))

    findings: list[Finding] = []

    missing_in_actual = sorted(set(desired) - set(actual))
    extra_in_actual = sorted(set(actual) - set(desired))
    if missing_in_actual:
        findings.append(
            Finding(
                severity=Severity.MEDIUM,
                category="IaC Drift & Policy",
                title="Desired resources missing in actual",
                evidence=", ".join(missing_in_actual),
                remediation="Reconcile environment to desired state or update desired snapshot if intentional.",
                runbook="docs/runbooks/iac-drift.md",
            )
        )
    if extra_in_actual:
        findings.append(
            Finding(
                severity=Severity.HIGH,
                category="IaC Drift & Policy",
                title="Orphan resources found in actual",
                evidence=", ".join(extra_in_actual),
                remediation="Remove/justify orphaned resources and ensure changes are applied via reviewable automation.",
                runbook="docs/runbooks/iac-drift.md",
            )
        )

    for rid, res in actual.items():
        tags = res.get("tags") or {}
        if not isinstance(tags, dict):
            tags = {}
        missing_tags = sorted(REQUIRED_TAGS - set(tags.keys()))
        if missing_tags:
            findings.append(
                Finding(
                    severity=Severity.MEDIUM,
                    category="IaC Drift & Policy",
                    title="Required tags missing",
                    evidence=f"{rid} missing: {', '.join(missing_tags)}",
                    remediation="Add required tags to make ownership and cost tracking explicit across environments.",
                    runbook="docs/runbooks/iac-drift.md",
                )
            )

        rtype = str(res.get("type", ""))
        config = res.get("config") or {}
        if not isinstance(config, dict):
            config = {}

        if rtype == "object_storage":
            enc = bool(config.get("encryption", False))
            public = bool(config.get("public_access", False))
            if not enc or public:
                findings.append(
                    Finding(
                        severity=Severity.CRITICAL if public else Severity.HIGH,
                        category="IaC Drift & Policy",
                        title="Storage baseline violated (encryption/public access)",
                        evidence=f"{rid}: encryption={enc}, public_access={public}",
                        remediation="Enable encryption and disable public access unless explicitly approved and documented.",
                        runbook="docs/runbooks/iac-drift.md",
                    )
                )

        if rtype == "security_group":
            ingress = config.get("ingress") or []
            if isinstance(ingress, list) and any("0.0.0.0/0:22" in str(x) for x in ingress):
                findings.append(
                    Finding(
                        severity=Severity.CRITICAL,
                        category="IaC Drift & Policy",
                        title="SSH open to the world",
                        evidence=f"{rid}: ingress allows 0.0.0.0/0:22",
                        remediation="Restrict SSH to approved CIDRs or remove direct SSH access in favor of managed access.",
                        runbook="docs/runbooks/iac-drift.md",
                    )
                )

    return findings


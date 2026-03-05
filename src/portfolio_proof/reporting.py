from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .engine import EngineResult
from .findings import Severity


def _severity_badge(sev: Severity) -> str:
    return f"`{sev.label}`"


def write_report_markdown(out_path: Path, result: EngineResult) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")

    by_category: dict[str, list] = {}
    for f in result.findings:
        by_category.setdefault(f.category, []).append(f)

    lines: list[str] = []
    lines.append("# Guardrails report")
    lines.append("")
    lines.append(f"- Generated at (UTC): {now}")
    lines.append(f"- High severity violations: {'YES' if result.has_high_severity else 'NO'}")
    lines.append("")
    lines.append("## What this demonstrates (top 3 pain points)")
    lines.append("")
    lines.append("1. **Infrastructure drift + fragile automation**: drift detection and baseline IaC controls.")
    lines.append("2. **Delivery friction**: CI/CD workflow guardrails and release readiness checks.")
    lines.append("3. **Reliability under SLA pressure**: incident hygiene + MTTR measurement + runbook coverage.")
    lines.append("")
    lines.append("## Findings")
    lines.append("")

    if not result.findings:
        lines.append("_No findings. Example inputs are clean._")
    else:
        for category in sorted(by_category):
            lines.append(f"### {category}")
            lines.append("")
            for f in by_category[category]:
                lines.append(f"- {_severity_badge(f.severity)} **{f.title}**")
                lines.append(f"  - Evidence: {f.evidence}")
                lines.append(f"  - Remediation: {f.remediation}")
                if f.runbook:
                    lines.append(f"  - Runbook: {f.runbook}")
            lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


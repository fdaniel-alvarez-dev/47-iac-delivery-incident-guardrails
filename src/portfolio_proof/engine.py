from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .findings import Finding, Severity
from .checks.cicd import check_cicd_workflow
from .checks.iac import check_iac_drift_and_policy
from .checks.incidents import check_incident_hygiene
from .checks.release import check_release_readiness
from .checks.secrets import check_secret_patterns


@dataclass(frozen=True)
class EngineResult:
    findings: list[Finding]

    @property
    def has_high_severity(self) -> bool:
        return any(f.severity in {Severity.HIGH, Severity.CRITICAL} for f in self.findings)


class GuardrailsEngine:
    def __init__(self, examples_dir: Path) -> None:
        self.examples_dir = examples_dir

    def run(self) -> EngineResult:
        findings: list[Finding] = []
        findings.extend(check_iac_drift_and_policy(self.examples_dir / "iac"))
        findings.extend(check_cicd_workflow(Path(".github/workflows/ci.yml")))
        findings.extend(check_release_readiness(self.examples_dir / "release" / "release_plan.json"))
        findings.extend(check_incident_hygiene(self.examples_dir / "ops" / "incident_sample.json", Path("docs/runbooks")))
        findings.extend(check_secret_patterns(Path(".")))
        findings.sort(key=lambda f: (f.severity.rank, f.category, f.title))
        return EngineResult(findings=findings)


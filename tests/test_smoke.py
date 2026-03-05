from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def _run(args: list[str], cwd: Path, expect_ok: bool = True) -> subprocess.CompletedProcess[str]:
    env = {"PYTHONPATH": str(REPO_ROOT / "src")}
    cp = subprocess.run(
        [sys.executable, "-m", "portfolio_proof", *args],
        cwd=cwd,
        env=env,
        text=True,
        capture_output=True,
    )
    if expect_ok and cp.returncode != 0:
        raise AssertionError(f"expected success, got {cp.returncode}\nstdout:\n{cp.stdout}\nstderr:\n{cp.stderr}")
    if not expect_ok and cp.returncode == 0:
        raise AssertionError("expected failure, got 0")
    return cp


class SmokeTests(unittest.TestCase):
    def test_report_creates_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "report.md"
            _run(["report", "--examples", "examples", "--out", str(out)], cwd=REPO_ROOT)
            text = out.read_text(encoding="utf-8")
            self.assertIn("# Guardrails report", text)
            self.assertIn("## Findings", text)

    def test_validate_fails_on_introduced_drift(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            examples = Path(td) / "examples"
            (examples / "iac").mkdir(parents=True, exist_ok=True)
            (examples / "release").mkdir(parents=True, exist_ok=True)
            (examples / "ops").mkdir(parents=True, exist_ok=True)

            for rel in [
                Path("examples/iac/desired_state.json"),
                Path("examples/iac/actual_state.json"),
                Path("examples/release/release_plan.json"),
                Path("examples/ops/incident_sample.json"),
            ]:
                dst = examples / rel.relative_to("examples")
                dst.write_text((REPO_ROOT / rel).read_text(encoding="utf-8"), encoding="utf-8")

            actual_path = examples / "iac/actual_state.json"
            data = json.loads(actual_path.read_text(encoding="utf-8"))
            data["resources"].append(
                {
                    "id": "orphan-extra",
                    "type": "security_group",
                    "env": "prod",
                    "tags": {"owner": "unknown", "env": "prod", "cost_center": "cc-9999"},
                    "config": {"ingress": ["0.0.0.0/0:22"]},
                }
            )
            actual_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

            _run(["validate", "--examples", str(examples)], cwd=REPO_ROOT, expect_ok=False)


if __name__ == "__main__":
    unittest.main()

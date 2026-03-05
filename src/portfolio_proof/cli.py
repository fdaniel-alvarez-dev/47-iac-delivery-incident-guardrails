from __future__ import annotations

import argparse
from pathlib import Path

from .engine import GuardrailsEngine
from .reporting import write_report_markdown


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="portfolio_proof", description="IaC/Delivery/Incident guardrails demo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_report = sub.add_parser("report", help="Generate artifacts/report.md from example inputs")
    p_report.add_argument("--examples", type=Path, default=Path("examples"))
    p_report.add_argument("--out", type=Path, default=Path("artifacts/report.md"))

    p_val = sub.add_parser("validate", help="Exit non-zero if key controls are violated")
    p_val.add_argument("--examples", type=Path, default=Path("examples"))

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    engine = GuardrailsEngine(examples_dir=args.examples)
    result = engine.run()

    if args.cmd == "report":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        write_report_markdown(out_path=args.out, result=result)
        return 0

    if args.cmd == "validate":
        return 2 if result.has_high_severity else 0

    raise RuntimeError(f"unknown command: {args.cmd}")


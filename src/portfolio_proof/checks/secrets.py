from __future__ import annotations

import os
import re
from pathlib import Path

from ..findings import Finding, Severity


SKIP_DIRS = {".git", ".terraform", "__pycache__", "node_modules", "artifacts", ".idea", ".vscode"}
SKIP_FILES = {"AGENTS.md", "STORYTELLING.md"}

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA|EC|OPENSSH|PRIVATE) KEY-----")),
    ("aws_access_key_id", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("generic_password_assignment", re.compile(r"(?i)password\\s*[:=]\\s*['\\\"][^'\\\"]+['\\\"]")),
]


def check_secret_patterns(root: Path) -> list[Finding]:
    matches: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name in SKIP_FILES:
                continue
            path = Path(dirpath) / name
            if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".pdf"}:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for label, pattern in PATTERNS:
                if pattern.search(text):
                    matches.append(f"{label}:{path}")

    if not matches:
        return []

    return [
        Finding(
            severity=Severity.HIGH,
            category="Secrets Hygiene",
            title="Potential secret patterns detected",
            evidence="; ".join(sorted(set(matches))[:10]),
            remediation="Remove secrets from the repo, rotate credentials, and prefer secret managers + CI masked vars.",
        )
    ]


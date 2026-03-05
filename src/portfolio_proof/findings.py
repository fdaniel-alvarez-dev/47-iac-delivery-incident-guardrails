from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    INFO = ("INFO", 10)
    LOW = ("LOW", 20)
    MEDIUM = ("MEDIUM", 30)
    HIGH = ("HIGH", 40)
    CRITICAL = ("CRITICAL", 50)

    def __init__(self, label: str, rank: int) -> None:
        self.label = label
        self.rank = rank


@dataclass(frozen=True)
class Finding:
    severity: Severity
    category: str
    title: str
    evidence: str
    remediation: str
    runbook: str | None = None


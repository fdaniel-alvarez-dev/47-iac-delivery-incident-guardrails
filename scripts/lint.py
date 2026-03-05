#!/usr/bin/env python3
from __future__ import annotations

import os
import sys
from pathlib import Path


CHECKED_EXTENSIONS = {".py", ".md", ".yml", ".yaml", ".json", ".txt", ".make", ""}
SKIP_DIRS = {".git", ".terraform", "__pycache__", "node_modules", "artifacts", ".idea", ".vscode"}


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = Path(dirpath) / name
            if path.name in {"AGENTS.md", "STORYTELLING.md"}:
                continue
            if path.suffix.lower() in CHECKED_EXTENSIONS or path.name == "Makefile":
                files.append(path)
    return files


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    bad: list[str] = []
    self_path = Path(__file__).resolve()

    for path in iter_files(repo_root):
        try:
            data = path.read_bytes()
        except OSError as exc:
            bad.append(f"{path}: cannot read ({exc})")
            continue

        if b"\r\n" in data:
            bad.append(f"{path}: CRLF line endings detected")

        text = None
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue

        if path.resolve() != self_path:
            if "TODO" in text or "TBD" in text:
                bad.append(f"{path}: placeholder text detected (TODO/TBD)")

        lines = text.splitlines(True)
        for idx, line in enumerate(lines, start=1):
            if line.rstrip("\n").endswith((" ", "\t")):
                bad.append(f"{path}:{idx}: trailing whitespace")
        if text and not text.endswith("\n"):
            bad.append(f"{path}: missing trailing newline")

    if bad:
        print("lint failures:")
        for item in bad:
            print(f"- {item}")
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

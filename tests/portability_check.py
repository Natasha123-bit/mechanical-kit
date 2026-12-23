#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan public kit files for private paths, Hermes coupling and oversized files."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "books", "dev", "tests", "__pycache__", ".venv", "node_modules"}
SKIP_FILES = {
    "scripts/build-release.sh",  # contains the detection regex itself
}
PATTERNS = [
    (re.compile(r"~?/\.hermes\b"), "Hermes path"),
    (re.compile(r"/Users/[A-Za-z0-9._-]+"), "absolute home path"),
    (re.compile(r"(?:Documents/)?Obsidian|机械知识库"), "personal vault path"),
    (re.compile(r"HERMES_SKILLS_ROOT|metadata\.hermes"), "Hermes configuration"),
    (re.compile(r"dev-only:(start|end)"), "dev-only marker"),
    (re.compile(r"机械设计作业|设计测试/|绘图测试/|_目录账本"), "personal project path"),
]
TEXT_SUFFIX = {".md", ".py", ".sh", ".json", ".js", ".svg", ".txt", ".toml", ".yaml", ".yml"}
MAX_BYTES = 5 * 1024 * 1024


def main():
    errors, scanned = [], 0
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if p.is_dir() or p.is_symlink():
            continue
        if str(rel) in SKIP_FILES:
            continue
        if p.stat().st_size > MAX_BYTES:
            errors.append(f"{rel}: 超过 5MB")
        if p.suffix.lower() not in TEXT_SUFFIX and p.name != "mdkit":
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        scanned += 1
        for pat, why in PATTERNS:
            m = pat.search(text)
            if m:
                line = text[:m.start()].count("\n") + 1
                errors.append(f"{rel}:{line}: {why} ({m.group(0)})")
    print(f"scanned {scanned} text files")
    if errors:
        for e in errors[:80]:
            print("  ✗", e)
        if len(errors) > 80:
            print(f"  …另有 {len(errors) - 80} 处")
        return 1
    print("PASS: no private paths or Hermes coupling in public files")
    return 0


if __name__ == "__main__":
    sys.exit(main())

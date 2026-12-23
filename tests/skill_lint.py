#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate the portable Agent Skill suite (stdlib only)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
ENTRY_BUDGET = 4500          # characters, not bytes
DESC_MAX = 1024
ALLOWED_KEYS = {"name", "description", "license", "compatibility"}
FORBIDDEN = [
    (re.compile(r"~?/\.hermes\b"), "Hermes path"),
    (re.compile(r"/Users/[A-Za-z0-9._-]+"), "absolute home path"),
    (re.compile(r"(?:Documents/)?Obsidian|机械知识库"), "personal vault path"),
    (re.compile(r"metadata\.hermes|HERMES_SKILLS_ROOT"), "Hermes metadata"),
    (re.compile(r"<!--\s*dev-only:"), "dev-only block"),
    (re.compile(r"vision_analyze|\bMEDIA:\s|browser_exec|\bexecute_code\b|\bread_file\b"), "agent-specific tool name"),
    (re.compile(r"hermes send|zcode\.cjs|\.zcode/cli/db"), "private agent integration"),
    (re.compile(r"verify_drawing_conventions"), "superseded checker entrypoint"),
    (re.compile(r"verify_numbering"), "wrong numbering script name"),
    (re.compile(r"注入\s*\d+\s*(?:个|项)"), "hardcoded mutation count"),
]
RE_REF = re.compile(r"(?:^|[\s`(])(references/[A-Za-z0-9_./-]+\.md)")
RE_LINK = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        raise ValueError("缺少 YAML frontmatter")
    end = text.find("\n---", 4)
    if end < 0:
        raise ValueError("frontmatter 未闭合")
    body = text[4:end]
    data = {}
    for raw in body.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
            raise ValueError(f"非法 frontmatter 行: {raw!r}")
        k, v = raw.split(":", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data, text[end + 5:]


def lint():
    errors, notes = [], []
    skill_dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if not skill_dirs:
        return ["没有找到任何 skill"], notes
    total_chars = 0
    for d in skill_dirs:
        p = d / "SKILL.md"
        text = p.read_text(encoding="utf-8")
        total_chars += len(text)
        if d.name == "mechanical-homework" and "单题最短路径" not in text:
            errors.append(f"{p.relative_to(ROOT)}: 缺少单题最短路径（防止开工前目录探查）")
        try:
            fm, _ = parse_frontmatter(text)
        except ValueError as e:
            errors.append(f"{p.relative_to(ROOT)}: {e}")
            continue
        for k in fm:
            if k not in ALLOWED_KEYS:
                errors.append(f"{p.relative_to(ROOT)}: frontmatter 含非标准键 {k!r}")
        for k in ("name", "description", "license"):
            if not fm.get(k):
                errors.append(f"{p.relative_to(ROOT)}: frontmatter 缺 {k}")
        if fm.get("name") != d.name:
            errors.append(f"{p.relative_to(ROOT)}: name {fm.get('name')!r} != 目录名 {d.name!r}")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", fm.get("name", "")):
            errors.append(f"{p.relative_to(ROOT)}: name 必须是 lowercase kebab-case")
        if len(fm.get("description", "")) > DESC_MAX:
            errors.append(f"{p.relative_to(ROOT)}: description 超过 {DESC_MAX} 字符")
        if len(text) > ENTRY_BUDGET:
            errors.append(f"{p.relative_to(ROOT)}: 入口 {len(text)} 字符超过预算 {ENTRY_BUDGET}")
        notes.append(f"{d.name}: 入口 {len(text)} 字符")

        targets = {p}
        targets.update(x for x in d.rglob("*.md") if x != p)
        for f in sorted(targets):
            t = f.read_text(encoding="utf-8", errors="ignore")
            rel = f.relative_to(ROOT)
            for pat, why in FORBIDDEN:
                if pat.search(t):
                    errors.append(f"{rel}: 命中禁止模式（{why}）")
            if f == p:
                for m in RE_REF.finditer(t):
                    ref = m.group(1)
                    if "<" in ref or "NN" in ref or "*" in ref:
                        continue
                    if not (d / ref).exists():
                        errors.append(f"{rel}: 引用的文件不存在: {ref}")
                for m in RE_LINK.finditer(t):
                    href = m.group(1).strip()
                    if href.startswith(("http://", "https://", "mailto:")):
                        continue
                    if "<" in href or "*" in href:
                        continue
                    if not (d / href).exists():
                        errors.append(f"{rel}: Markdown 链接不存在: {href}")

    plugin = ROOT / ".zcode-plugin" / "plugin.json"
    if not plugin.exists():
        errors.append("缺少 .zcode-plugin/plugin.json")
    else:
        try:
            manifest = json.loads(plugin.read_text(encoding="utf-8"))
            if manifest.get("skills") not in ("skills", "./skills"):
                errors.append("plugin.json: skills 必须为 'skills'")
            if manifest.get("version") != (ROOT / "VERSION").read_text().strip():
                errors.append("plugin.json: version 与 VERSION 不一致")
        except Exception as e:
            errors.append(f"plugin.json 非法: {e}")
    notes.append(f"全部入口合计 {total_chars} 字符")
    return errors, notes


def main():
    errors, notes = lint()
    for n in notes:
        print("  ", n)
    if errors:
        print("\nFAIL")
        for e in errors:
            print("  ✗", e)
        return 1
    print("\nPASS: skill suite lint")
    return 0


if __name__ == "__main__":
    sys.exit(main())

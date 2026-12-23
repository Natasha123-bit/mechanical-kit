#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Portable path and configuration resolver for mechanical-kit.

Resolution order for every setting:
  1. environment variable
  2. ~/.config/mechanical-kit/config.json (or $MDKIT_CONFIG)
  3. a neutral default under the user's home directory

No personal or agent-specific paths belong in this module.
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / "skills"
LIB = ROOT / "lib"
BIN = ROOT / "bin"
CHECK = ROOT / "check"
BOOK = ROOT / "book"
DRAW = ROOT / "draw"
TEMPLATES = ROOT / "templates"

CONFIG_ENV = "MDKIT_CONFIG"
DEFAULT_HOME = Path.home() / "mechanical-kit"


def config_path() -> Path:
    raw = os.environ.get(CONFIG_ENV)
    if raw:
        return Path(raw).expanduser()
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "mechanical-kit" / "config.json"


def load_config() -> dict:
    path = config_path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def save_config(data: dict) -> Path:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def setting(env: str, key: str, default=None):
    if os.environ.get(env):
        return os.environ[env]
    cfg = load_config()
    if cfg.get(key) not in (None, ""):
        return cfg[key]
    return default


def _path(env: str, key: str, default) -> Path:
    return Path(str(setting(env, key, default))).expanduser()


def home() -> Path:
    return _path("MDKIT_HOME", "home", ROOT)


def workspace() -> Path:
    """User projects/calculation books root."""
    return _path("MDKIT_WORKSPACE", "workspace", DEFAULT_HOME / "workspace")


def knowledge_base() -> Path:
    """Knowledge base root containing raw/assets and raw/sources."""
    return _path("MDKIT_KB", "knowledge_base", DEFAULT_HOME / "knowledge")


def assets_root() -> Path:
    return knowledge_base() / "raw" / "assets"


def sources_root() -> Path:
    return knowledge_base() / "raw" / "sources"


def books_workdir() -> Path:
    return _path("MDKIT_BOOKS", "books", home() / "books")


def chrome_candidates() -> list:
    out = []
    for env in ("MDKIT_CHROME", "CHROME"):
        if os.environ.get(env):
            out.append(Path(os.environ[env]).expanduser())
    cfg = load_config().get("chrome")
    if cfg:
        out.append(Path(str(cfg)).expanduser())
    out.extend([
        Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        Path.home() / "Applications/Chromium.app/Contents/MacOS/Chromium",
    ])
    for pattern in (
        "~/Library/Caches/ms-playwright/chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium",
        "~/Library/Caches/ms-playwright/chromium-*/chrome-mac*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
        "~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome",
        "~/.cache/ms-playwright/chromium-*/chrome-linux*/headless_shell",
    ):
        out.extend(sorted(Path.home().glob(pattern[2:] if pattern.startswith("~/") else pattern)))
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            out.append(Path(found))
    return out


def find_chrome() -> Path | None:
    for p in chrome_candidates():
        if p.exists() and os.access(p, os.X_OK):
            return p
    return None


def designer() -> str:
    return str(setting("MDKIT_DESIGNER", "designer", "示例"))


def organization() -> str:
    return str(setting("MDKIT_ORG", "organization", "示例单位"))


def as_dict() -> dict:
    return {
        "root": str(ROOT),
        "home": str(home()),
        "workspace": str(workspace()),
        "knowledge_base": str(knowledge_base()),
        "books": str(books_workdir()),
        "config": str(config_path()),
        "chrome": str(find_chrome() or ""),
    }

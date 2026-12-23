#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check path/config resolution and CLI config writing in an isolated HOME."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args, env):
    return subprocess.run(args, cwd=str(ROOT), env=env, capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory(prefix="mk-paths-") as tmp:
        home = Path(tmp) / "home"
        home.mkdir()
        env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE="1")
        env.pop("MDKIT_WORKSPACE", None)
        env.pop("MDKIT_KB", None)
        env.pop("MDKIT_CONFIG", None)
        cfg_dir = home / ".config" / "mechanical-kit"
        r = run([sys.executable, "mdkit.py", "doctor"], env)
        assert r.returncode == 0, r.stderr
        assert str(home / "mechanical-kit" / "workspace") in r.stdout
        assert str(home / "mechanical-kit" / "knowledge") in r.stdout

        ws = Path(tmp) / "ws"
        kb = Path(tmp) / "kb"
        r = run([sys.executable, "mdkit.py", "config", "--set", f"workspace={ws}", f"kb={kb}"], env)
        assert r.returncode == 0, r.stderr
        assert (cfg_dir / "config.json").exists()
        r = run([sys.executable, "mdkit.py", "doctor"], env)
        assert str(ws) in r.stdout and str(kb) in r.stdout, r.stdout

        env2 = dict(env, MDKIT_WORKSPACE=str(Path(tmp) / "envws"))
        r = run([sys.executable, "mdkit.py", "doctor"], env2)
        assert str(Path(tmp) / "envws") in r.stdout, "env must override config"

        r = run([sys.executable, "mdkit.py", "config", "--set", "chrome=/tmp/fake-chrome"], env)
        assert r.returncode == 0, r.stderr
        print("PASS: path/config resolution")
    return 0


if __name__ == "__main__":
    sys.exit(main())

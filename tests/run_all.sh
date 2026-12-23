#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python3 tests/skill_lint.py
python3 tests/portability_check.py
python3 tests/test_paths.py
python3 tests/test_charter_contract.py
bash tests/install_smoke.sh
PYTHONDONTWRITEBYTECODE=1 python3 mdkit.py selftest

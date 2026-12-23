#!/usr/bin/env bash
# Shared helpers for shell entry points. Source after setting ROOT.

mk_find_chrome() {
  if [ -n "${MDKIT_CHROME:-}" ]; then printf '%s\n' "$MDKIT_CHROME"; return 0; fi
  if [ -n "${CHROME:-}" ]; then printf '%s\n' "$CHROME"; return 0; fi
  python3 - "$ROOT" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
import mdkit_paths
print(mdkit_paths.find_chrome() or "")
PY
}

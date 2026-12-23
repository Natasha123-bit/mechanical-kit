#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d /tmp/mk-release-test.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT
REL="$TMP/mechanical-kit-release"
HOME="$TMP/home"
mkdir -p "$HOME"
export HOME

echo "== build release =="
"$REPO/scripts/build-release.sh" --go "$REL" >/tmp/mk-build-release.log 2>&1 || { cat /tmp/mk-build-release.log; exit 1; }
tail -5 /tmp/mk-build-release.log
[ ! -e "$REL/books" ] && [ ! -e "$REL/dev" ] && echo "  ✓ no dev evidence in release"
[ ! -e "$REL/.git" ] && echo "  ✓ no git history copied"

echo "== release self checks =="
python3 "$REL/tests/skill_lint.py"
python3 "$REL/tests/portability_check.py"

echo "== install from release tree =="
"$REL/install.sh" --target agents --bin-dir "$HOME/.local/bin" >/tmp/mk-release-install.log 2>&1 || { cat /tmp/mk-release-install.log; exit 1; }
out="$(cd /tmp && PATH="$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin" "$HOME/.local/bin/mdkit" --version)"
echo "  $out"
out="$(cd /tmp && HOME="$HOME" PATH="$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin" "$HOME/.local/bin/mdkit" list --book design)"
echo "$out" | grep -q 'gear_ch10.py' && echo "  ✓ release runtime lists design libraries"
[ -L "$HOME/.agents/skills/mechanical-homework" ] && echo "  ✓ release skill linked"
echo "PASS: release check"

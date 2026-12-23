#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d /tmp/mk-install-test.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT
HOME="$TMP/home"
mkdir -p "$HOME/.zcode" "$HOME/.claude" "$HOME/.codex" "$HOME/.agents"
export HOME
BIN="$HOME/.local/bin"
fail=0
ok()  { printf '  ✓ %s\n' "$1"; }
bad() { printf '  ✗ %s\n' "$1"; fail=1; }

echo "== install --target all =="
"$REPO/install.sh" --target all --bin-dir "$BIN" >/tmp/mk-install.log 2>&1 || { cat /tmp/mk-install.log; exit 1; }
for root in .agents .zcode .claude .codex .cursor; do
  for s in mechanical-homework mechanical-book-deposit; do
    [ -L "$HOME/$root/skills/$s" ] || { bad "missing link $root/$s"; continue; }
    want="$(cd "$REPO/skills/$s" && pwd -P)"
    got="$(cd "$HOME/$root/skills/$s" && pwd -P)"
    [ "$want" = "$got" ] || bad "wrong link target $root/$s"
  done
done
[ -L "$BIN/mdkit" ] && ok "mdkit launcher linked" || bad "mdkit launcher missing"
ok "all targets linked"

echo "== CLI works from a clean cwd =="
out="$(cd /tmp && PATH="$BIN:/usr/bin:/bin:/usr/sbin:/sbin" "$BIN/mdkit" --version)"
case "$out" in mechanical-kit\ *) ok "$out" ;; *) bad "unexpected version: $out" ;; esac
out="$(cd /tmp && PATH="$BIN:/usr/bin:/bin:/usr/sbin:/sbin" "$BIN/mdkit" list --book design)"
case "$out" in *"strength_ch03.py"*) ok "library listing works" ;; *) bad "library listing failed" ;; esac
out="$(cd /tmp && HOME="$HOME" PATH="$BIN:/usr/bin:/bin:/usr/sbin:/sbin" "$BIN/mdkit" doctor)"
case "$out" in *"workspace"*"$HOME"*) ok "doctor uses isolated HOME" ;; *) bad "doctor path resolution: $out" ;; esac

echo "== idempotent reinstall =="
"$REPO/install.sh" --target all --bin-dir "$BIN" >/tmp/mk-install2.log 2>&1 || { cat /tmp/mk-install2.log; bad "second install failed"; }
grep -q '^  = ' /tmp/mk-install2.log && ok "existing links reused" || bad "idempotency output"

echo "== copy mode + uninstall =="
"$REPO/install.sh" --target "$TMP/copy-skills" --copy --no-bin >/tmp/mk-copy.log 2>&1 || { cat /tmp/mk-copy.log; exit 1; }
[ -f "$TMP/copy-skills/mechanical-homework/SKILL.md" ] && ok "copy install present" || bad "copy install missing"
[ -f "$TMP/copy-skills/mechanical-homework/.mechanical-kit-installed" ] && ok "copy marker present" || bad "copy marker missing"
"$REPO/install.sh" --target "$TMP/copy-skills" --uninstall --no-bin >/tmp/mk-uninst-copy.log 2>&1 || { cat /tmp/mk-uninst-copy.log; exit 1; }
[ ! -e "$TMP/copy-skills/mechanical-homework" ] && ok "copy uninstall removed skill" || bad "copy uninstall left files"

echo "== conflicting directory is not overwritten =="
mkdir -p "$TMP/conflict/mechanical-homework"
printf 'keep\n' > "$TMP/conflict/mechanical-homework/SKILL.md"
if "$REPO/install.sh" --target "$TMP/conflict" --no-bin >/tmp/mk-conflict.log 2>&1; then
  bad "install overwrote non-link directory"
else
  [ "$(cat "$TMP/conflict/mechanical-homework/SKILL.md")" = "keep" ] && ok "conflict preserved" || bad "conflict modified"
fi

echo "== uninstall all + launcher =="
"$REPO/install.sh" --target all --uninstall --bin-dir "$BIN" >/tmp/mk-uninst.log 2>&1 || { cat /tmp/mk-uninst.log; exit 1; }
for root in .agents .zcode .claude .codex .cursor; do
  [ ! -e "$HOME/$root/skills/mechanical-homework" ] || bad "uninstall left $root"
done
[ ! -e "$BIN/mdkit" ] && ok "launcher removed" || bad "launcher remained"

echo "== auto target only touches existing agent dirs =="
H2="$TMP/home2"; mkdir -p "$H2/.zcode"
if HOME="$H2" "$REPO/install.sh" --no-bin >/tmp/mk-auto.log 2>&1; then
  [ -L "$H2/.agents/skills/mechanical-homework" ] && ok "agents installed" || bad "agents missing"
  [ -L "$H2/.zcode/skills/mechanical-homework" ] && ok "zcode detected" || bad "zcode missing"
  [ ! -e "$H2/.claude/skills/mechanical-homework" ] && ok "absent claude untouched" || bad "created claude dirs"
else
  cat /tmp/mk-auto.log; bad "auto install failed"
fi

echo
if [ "$fail" = 0 ]; then echo "PASS: installer smoke"; else echo "FAIL: installer smoke"; exit 1; fi

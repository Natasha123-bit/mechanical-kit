#!/usr/bin/env bash
# Build a clean, public-safe release tree using a whitelist.
#
#   scripts/build-release.sh /tmp/mechanical-kit-release          # dry-run
#   scripts/build-release.sh --go /tmp/mechanical-kit-release     # build + verify
#
# Never pushes, never rewrites git history. Development evidence (books/, dev/)
# is never copied. The output tree is a self-contained installable skill kit.
set -euo pipefail

GO=0
if [ "${1:-}" = "--go" ]; then GO=1; shift; fi
DEST="${1:-}"
if [ -z "$DEST" ]; then
  echo "用法: $0 [--go] <目标目录>" >&2
  exit 2
fi
case "$DEST" in /*) ;; *) DEST="$(pwd)/$DEST" ;; esac

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

WHITELIST=(
  .zcode-plugin
  skills
  mdkit
  mdkit.py
  mdkit_paths.py
  VERSION
  README.md
  AGENTS.md
  CHANGELOG.md
  LICENSE
  LICENSE-DATA
  NOTICE
  install.sh
  .gitignore
  lib
  bin
  check
  draw
  templates
  docs
  book
  scripts
  tests
)
FORBIDDEN_DIRS=(books dev raw _split .git __pycache__)
FORBIDDEN_NAMES=(handoff- "*.log" "*.bak" "*.bak-before-*")
EXCLUDE_RE='(^|/)(dev|books|raw|_split|__pycache__)(/|$)|(^|/)make-public\.sh$|(^|/)ITERATIONS\.md$'

echo "== 白名单 =="
printf '  %s\n' "${WHITELIST[@]}"

TMPLIST="$(mktemp)"
trap 'rm -f "$TMPLIST"' EXIT
git ls-files -z --cached --others --exclude-standard -- "${WHITELIST[@]}" > "$TMPLIST"
N=$(tr -cd '\0' < "$TMPLIST" | wc -c | tr -d ' ')
echo "  候选文件 $N 个"

if [ "$GO" -eq 0 ]; then
  echo "== dry-run：未写盘。加 --go 才生成 =="
  exit 0
fi

if [ -e "$DEST" ]; then
  echo "目标已存在：${DEST}（先删除或换目录）" >&2
  exit 3
fi
mkdir -p "$DEST"

while IFS= read -r -d '' f; do
  printf '%s' "$f" | grep -Eq "$EXCLUDE_RE" && continue
  case "$f" in
    *.pyc|.DS_Store) continue ;;
  esac
  mkdir -p "$DEST/$(dirname "$f")"
  cp -p "$f" "$DEST/$f"
done < "$TMPLIST"

# Strip dev-only blocks if any remain in built docs/code.
STRIPPED=$(python3 - "$DEST" <<'PY'
import os, re, sys
root = sys.argv[1]
pat = re.compile(r'<!-- dev-only:start -->\n.*?<!-- dev-only:end -->\n?', re.S)
n = 0
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d != '__pycache__']
    for f in fn:
        if not f.endswith(('.md', '.sh', '.py')):
            continue
        p = os.path.join(dp, f)
        if os.path.relpath(p, root) == os.path.join('scripts', 'build-release.sh'):
            continue
        t = open(p, encoding='utf-8', errors='surrogateescape').read()
        if 'dev-only:start' in t:
            new_t = pat.sub('', t)
            if new_t != t:
                open(p, 'w', encoding='utf-8', errors='surrogateescape').write(new_t)
                n += 1
print(n)
PY
)
echo "== 已剥离 dev-only 块：${STRIPPED} 个文件 =="

FAIL=0
echo "== 闸 1：越界扫描 =="
for d in "${FORBIDDEN_DIRS[@]}"; do
  HITS=$(find "$DEST" -type d -name "$d" | wc -l | tr -d ' ' || true)
  [ "$HITS" -gt 0 ] && { echo "  ✗ 出现目录 ${d}：${HITS} 个"; FAIL=1; }
done
for n in "${FORBIDDEN_NAMES[@]}"; do
  HITS=$(find "$DEST" -name "$n" | wc -l | tr -d ' ' || true)
  [ "$HITS" -gt 0 ] && { echo "  ✗ 出现文件 ${n}：${HITS} 个"; FAIL=1; }
done
PATHS=$(grep -rIlE '/Users/[A-Za-z0-9._-]+' "$DEST" 2>/dev/null | wc -l | tr -d ' ' || true)
[ "$PATHS" -gt 0 ] && { echo "  ✗ 内容含 /Users/ 绝对路径：${PATHS} 个文件"; FAIL=1; }
PRIVATE=$(grep -rIlE '\.hermes|Obsidian|机械知识库|机械设计作业|_目录账本|dev-only:(start|end)' "$DEST" --exclude-dir=tests --exclude=build-release.sh 2>/dev/null | wc -l | tr -d ' ' || true)
[ "$PRIVATE" -gt 0 ] && { echo "  ✗ 内容含 Hermes/个人路径：${PRIVATE} 个文件"; FAIL=1; }
BIG=$(find "$DEST" -type f -size +5M | wc -l | tr -d ' ' || true)
[ "$BIG" -gt 0 ] && { echo "  ✗ 有 >5MB 文件：${BIG} 个"; FAIL=1; }
[ "$FAIL" -eq 0 ] && echo "  ✓ 0 处越界"

echo "== 闸 2：必备文件 =="
for must in mdkit mdkit.py mdkit_paths.py VERSION README.md LICENSE install.sh \
            .zcode-plugin/plugin.json skills/mechanical-homework/SKILL.md \
            skills/mechanical-book-deposit/SKILL.md lib/design/gear_ch10.py; do
  [ -e "$DEST/$must" ] || { echo "  ✗ 缺 $must"; FAIL=1; }
done
[ "$FAIL" -eq 0 ] && echo "  ✓ 必备文件齐"

echo "== 闸 3：裸跑自检（发布树）=="
if (cd "$DEST" && PYTHONDONTWRITEBYTECODE=1 python3 mdkit.py selftest >/tmp/mk-release-selftest.log 2>&1); then
  tail -3 /tmp/mk-release-selftest.log
else
  echo "  ✗ selftest 失败，见 /tmp/mk-release-selftest.log"; FAIL=1
fi
find "$DEST" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true

FILES=$(find "$DEST" -type f | wc -l | tr -d ' ')
SIZE=$(du -sh "$DEST" | awk '{print $1}')
echo "  发布树：${FILES} 个文件 / ${SIZE} / $(cat "$DEST/VERSION")"
echo
if [ "$FAIL" -eq 0 ]; then
  echo "RESULT: PASS — $DEST"
else
  echo "RESULT: FAIL"; exit 1
fi

#!/bin/bash
# 验证 mechanical-kit 安装：入口可达、章库测试、import、关键文件。
# 用法: scripts/verify_install.sh [套件根目录]
set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DEFAULT_ROOT="$(cd "$HERE/../../.." && pwd)"
E="${1:-${MDKIT_HOME:-$DEFAULT_ROOT}}"
fail=0
ok()  { printf '  %-30s %s\n' "$1" "$2"; }
bad() { printf '  %-30s %s\n' "$1" "$2"; fail=1; }

echo "套件根目录: $E"
if [ -L "$E" ]; then
  ok "类型" "symlink -> $(readlink "$E")"
elif [ -d "$E" ]; then
  ok "类型" "真实目录"
else
  bad "入口存在" "缺失（断链或未安装）"
  exit 1
fi

if git -C "$E" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  ok "git 可读" "$(git -C "$E" log --oneline -1 2>/dev/null)"
  n=$(git -C "$E" status --porcelain | wc -l | tr -d ' ')
  [ "$n" = 0 ] && ok "工作区" "干净" || ok "工作区" "$n 项未提交"
else
  ok "git 可读" "非 git 安装（发布包形态）"
fi

tmp="$(mktemp -t mdkit_test.XXXXXX)"
if python3 "$E/mdkit.py" test all >"$tmp" 2>&1; then
  ok "mdkit.py test all" "$(tail -1 "$tmp")"
else
  bad "mdkit.py test all" "退出码非 0，日志 $tmp"
fi

if python3 -c "import sys; sys.path.insert(0,'$E'); from lib.design import gear_ch10" 2>/dev/null; then
  ok "绝对路径 import" "lib.design.gear_ch10"
else
  bad "绝对路径 import" "失败"
fi

for p in mdkit mdkit.py VERSION skills/mechanical-homework/SKILL.md \
         skills/mechanical-book-deposit/SKILL.md lib/design/gear_ch10.py \
         bin/ocrbox draw/gbdraw.py; do
  [ -e "$E/$p" ] && ok "存在 $p" "是" || bad "存在 $p" "缺失"
done

ok "体积（du -L）" "$(du -Lsh "$E" 2>/dev/null | awk '{print $1}')"

echo
if [ "$fail" = 0 ]; then echo "全部通过"; else echo "有 FAIL 项，逐条看上面"; fi
exit "$fail"

#!/usr/bin/env bash
# Install mechanical-kit skills into one or more Agent Skills directories.
#
#   ./install.sh                 auto: ~/.agents/skills + existing agent dirs
#   ./install.sh --target all    agents + zcode + claude + codex + cursor
#   ./install.sh --target zcode  only ~/.zcode/skills
#   ./install.sh --target /path/to/skills
#   ./install.sh --copy          copy skills instead of symlinking
#   ./install.sh --uninstall     remove links/copies created by this script
#
# The kit runtime stays in this repository; a `mdkit` launcher is linked into
# ~/.local/bin (override with --bin-dir). No network access, no system changes.
set -euo pipefail

REPO="$(cd "$(dirname "$0")" && pwd)"
MODE="install"
COPY=0
DRY=0
FORCE=0
NO_BIN=0
TARGET_SPEC="auto"
BIN_DIR="${MDKIT_BIN_DIR:-$HOME/.local/bin}"
SKILLS=(mechanical-homework mechanical-book-deposit)

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; }

need_value() { [ $# -ge 2 ] || { echo "缺少参数：$1" >&2; exit 2; }; }

while [ $# -gt 0 ]; do
  case "$1" in
    --target) need_value "$@"; TARGET_SPEC="$2"; shift 2 ;;
    --bin-dir) need_value "$@"; BIN_DIR="$2"; shift 2 ;;
    --copy) COPY=1; shift ;;
    --dry-run) DRY=1; shift ;;
    --force) FORCE=1; shift ;;
    --no-bin) NO_BIN=1; shift ;;
    --uninstall) MODE="uninstall"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1（用 --help 看用法）" >&2; exit 2 ;;
  esac
done

run() {
  if [ "$DRY" = 1 ]; then printf '[dry-run] %s\n' "$*"; else "$@"; fi
}

TARGET_DIRS=()
add_target() {
  local name="$1" dir
  case "$name" in
    agents) dir="$HOME/.agents/skills" ;;
    zcode)  dir="$HOME/.zcode/skills" ;;
    claude) dir="$HOME/.claude/skills" ;;
    codex)  dir="$HOME/.codex/skills" ;;
    cursor) dir="$HOME/.cursor/skills" ;;
    *) echo "未知 target：$name" >&2; exit 2 ;;
  esac
  for existing in ${TARGET_DIRS[@]+"${TARGET_DIRS[@]}"}; do
    [ "$existing" = "$dir" ] && return 0
  done
  TARGET_DIRS+=("$dir")
}

if [ "$TARGET_SPEC" = "auto" ]; then
  add_target agents
  for tool in zcode claude codex cursor; do
    [ -d "$HOME/.$tool" ] && add_target "$tool"
  done
elif [ "$TARGET_SPEC" = "all" ]; then
  for tool in agents zcode claude codex cursor; do add_target "$tool"; done
else
  IFS=',' read -ra parts <<< "$TARGET_SPEC"
  for part in "${parts[@]}"; do
    case "$part" in
      agents|zcode|claude|codex|cursor) add_target "$part" ;;
      */*)
        dir="${part/#\~/$HOME}"
        dup=0
        for e in ${TARGET_DIRS[@]+"${TARGET_DIRS[@]}"}; do [ "$e" = "$dir" ] && dup=1; done
        [ "$dup" = 0 ] && TARGET_DIRS+=("$dir") ;;
      *) echo "--target 只能是 agents|zcode|claude|codex|cursor|all|<目录>" >&2; exit 2 ;;
    esac
  done
fi

same_target() {
  local link="$1" want="$2"
  [ -L "$link" ] || return 1
  python3 - "$link" "$want" <<'PY'
import os, sys
sys.exit(0 if os.path.realpath(sys.argv[1]) == os.path.realpath(sys.argv[2]) else 1)
PY
}

install_skill() {
  local src="$1" dest="$2"
  run mkdir -p "$(dirname "$dest")"
  if [ -L "$dest" ]; then
    if same_target "$dest" "$src"; then
      echo "  = $dest"
      return 0
    fi
    if [ "$FORCE" != 1 ]; then
      echo "!! 已存在指向别处的链接：$dest -> $(readlink "$dest")（加 --force 覆盖）" >&2
      return 1
    fi
    run rm "$dest"
  elif [ -e "$dest" ]; then
    if [ "$COPY" = 1 ] && [ -f "$dest/.mechanical-kit-installed" ]; then
      run rm -rf "$dest"
    elif [ "$FORCE" = 1 ]; then
      run rm -rf "$dest"
    else
      echo "!! 已存在同名目录：$dest（不覆盖；换 --copy 或加 --force）" >&2
      return 1
    fi
  fi
  if [ "$COPY" = 1 ]; then
    run mkdir -p "$dest"
    run cp -R "$src/." "$dest/"
    run touch "$dest/.mechanical-kit-installed"
    echo "  + $dest (copy)"
  else
    run ln -s "$src" "$dest"
    echo "  + $dest -> $src"
  fi
}

uninstall_skill() {
  local src="$1" dest="$2"
  if [ -L "$dest" ]; then
    if same_target "$dest" "$src"; then
      run rm "$dest"; echo "  - $dest"
    else
      echo "  ! 跳过（链接不指向本仓库）：$dest" >&2
    fi
  elif [ -d "$dest" ] && [ -f "$dest/.mechanical-kit-installed" ]; then
    run rm -rf "$dest"; echo "  - $dest"
  elif [ -e "$dest" ]; then
    echo "  ! 跳过（不是本脚本安装的）：$dest" >&2
  fi
}

echo "mechanical-kit $(cat "$REPO/VERSION" 2>/dev/null || echo unknown)"
echo "repo: $REPO"

if [ "$MODE" = "uninstall" ]; then
  echo "== 卸载 skills =="
  for dir in "${TARGET_DIRS[@]}"; do
    for s in "${SKILLS[@]}"; do uninstall_skill "$REPO/skills/$s" "$dir/$s"; done
  done
  if [ "$NO_BIN" = 0 ] && [ -L "$BIN_DIR/mdkit" ] && same_target "$BIN_DIR/mdkit" "$REPO/mdkit"; then
    run rm "$BIN_DIR/mdkit"; echo "  - $BIN_DIR/mdkit"
  fi
  echo "完成。仓库本体与配置未删除。"
  exit 0
fi

[ -x "$REPO/mdkit" ] || { echo "缺少可执行入口：$REPO/mdkit" >&2; exit 1; }

fail=0
echo "== 安装 skills =="
for dir in "${TARGET_DIRS[@]}"; do
  echo "target: $dir"
  for s in "${SKILLS[@]}"; do
    [ -f "$REPO/skills/$s/SKILL.md" ] || { echo "!! 缺少 skill：$s" >&2; fail=1; continue; }
    install_skill "$REPO/skills/$s" "$dir/$s" || fail=1
  done
done

if [ "$NO_BIN" = 0 ]; then
  echo "== 安装 mdkit 命令 =="
  run mkdir -p "$BIN_DIR"
  if [ -L "$BIN_DIR/mdkit" ] && same_target "$BIN_DIR/mdkit" "$REPO/mdkit"; then
    echo "  = $BIN_DIR/mdkit"
  elif [ -e "$BIN_DIR/mdkit" ] || [ -L "$BIN_DIR/mdkit" ]; then
    if [ "$FORCE" = 1 ]; then
      run rm -f "$BIN_DIR/mdkit"; run ln -s "$REPO/mdkit" "$BIN_DIR/mdkit"
      echo "  + $BIN_DIR/mdkit -> $REPO/mdkit"
    else
      echo "!! $BIN_DIR/mdkit 已存在且不是本仓库链接（加 --force 覆盖）" >&2
      fail=1
    fi
  else
    run ln -s "$REPO/mdkit" "$BIN_DIR/mdkit"
    echo "  + $BIN_DIR/mdkit -> $REPO/mdkit"
  fi
  case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "提示：$BIN_DIR 不在 PATH 中，可加入 shell 配置后重开终端。" ;;
  esac
fi

[ "$fail" = 0 ] || { echo "安装存在失败项。" >&2; exit 1; }
echo "完成。验证：mdkit doctor && mdkit list --book design"

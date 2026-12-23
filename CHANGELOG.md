# Changelog

## 0.1.0 — 2026-12-23

首个去掉 alpha 后缀的版本。定位从 Hermes 专用工具集转为可移植的 Agent Skill 套件。

### 迁移与兼容

- 仓库迁移到 ZCode 项目目录，保留完整 git 历史；建立改造前回滚标签与分支。
- 新增跨 Agent 安装器 `install.sh`：`agents` / `zcode` / `claude` / `codex` / `cursor` / 任意目录，支持 symlink、copy、dry-run、uninstall。
- 新增 `.zcode-plugin/plugin.json` 与 PATH 入口 `mdkit`。
- 新增统一路径解析 `mdkit_paths.py`、`mdkit doctor`、`mdkit config`；移除运行时与 skill 中的 Hermes 私有路径。
- 发布改为白名单生成 `scripts/build-release.sh`，开发主干保留 `books/` 证据但不进入发布树。

### Skill 重构

- 两份 `SKILL.md` 改为标准 frontmatter + 任务路由，合计 25,713 → 7,973 字符（-69.0%）；`mechanical-homework` 新增“单题最短路径”，普通计算题只需加载入口 + 对应章文件。
- 15 + 10 份共用参考由 430 KB 压到 263 KB（-38.8%），去除历史叙述、重复段、个人路径和 Agent 专用工具，改为可扫描的规范清单。
- 章节知识文件保留内容，仅修正路径与引用。
- 详细前后字符数、预计 token 与典型任务加载文件对比见 [`docs/skill-refactor-metrics.md`](docs/skill-refactor-metrics.md)。
- 新增 4 份脱敏后的当前参考示例（旧 `draw/gear_pipeline/样例-*` 移入 `dev/archive/`，`charter/fixtures/` 明确为回归底图，不作展示样板）：
  - 蜗轮零件图 `skills/mechanical-homework/examples/worm-wheel-11-3/`（A4 1:2.5 齿圈式）；
  - 输出轴零件图 `skills/mechanical-homework/examples/output-shaft-kc-02/`（A3 1:1 六段阶梯轴，全参闸 52/0/0/0）；
  - 大齿轮零件图 `skills/mechanical-homework/examples/gear-kc-01/`（A3 1:2 腹板式，唯一 id、100% 命名、真实圆弧圆角、`@font-face`、`bore.*` 特征，带字体全参闸 47 通过 / 0 不通过 / 0 警示 / 0 未检查 / 3 不适用）；
  - 单级圆柱齿轮减速器 + V 带课程设计 `skills/mechanical-homework/examples/reducer-single-stage-vbelt/`（11 节 19 页说明书 PDF、5 张 SVG 插图、`calc/s0~s5` 分步脚本与 JSON、`参数确认单.md`、可移植 `build.py`）。
- 出图流程新增旧结果复用门槛、8 项高频预检与批量整改纪律，避免从早期版本 SVG 反向补语义。
- 旧 Hermes 同步/导出脚本和代理调度记录移入 `dev/`。

### 出图闸与运行验证

- 补齐出图闸契约：P-13 线性集纳入 `键.*.b`（并新增基于 `gear-kc-01` 的 P-13 键宽反测）、P-12 兼容 `bore.*`/`hole.*` 前缀、C8 碎线判据收敛到轮廓类角色、正式加入第五状态“不适用”（`--part gear` 时 L1-06/L1-11/L2-14）。
- 出图、PDF、书准备脚本改用统一 Chrome/知识库/工作目录配置。
- 新增 `tests/run_all.sh` 与 `tests/release_check.sh`，覆盖 skill lint、可移植性检查、路径配置测试、charter 契约回归、安装器冒烟测试与发布树自检；加固个人知识库路径检测，修复 `build-release.sh` 剥离 `dev-only` 块时误扫自身的问题。
- 修复 `mdkit.py` 的 skill 脚本查找、`pdftextlayer` 自检遗漏与死代码。

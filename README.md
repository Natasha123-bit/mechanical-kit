# mechanical-kit · v0.1.0

机械设计/机械原理/工程制图的可移植 **Agent Skill 套件**：可调用的公式库、表字典、画法函数，以及拆书、验收与出图工具链。自带两份标准 Agent Skill，可用一条命令接入大多数支持 `SKILL.md` 的 Agent。

**许可**：代码 [MIT](LICENSE) · 数据 [CC BY-NC 4.0](LICENSE-DATA) · 数值来源与免责见 [NOTICE](NOTICE) · 更新日志见 [CHANGELOG.md](CHANGELOG.md)。

## 架构

![mechanical-kit 项目架构](docs/architecture.svg)

四个分区：**① 书源与证据链**（PDF → Swift 工具 → 页图/OCR → 拆章记录，全程零模型）→ **② 沉淀资产**（公式库、表字典、画法函数、出图管线与计算书模板）→ **③ 验收与入口**（`check/` 验收器、`mdkit` CLI、两份标准 Agent Skill 与交付物）→ **④ 版本与发布**（`skills/` 唯一真源、跨 Agent 安装器与白名单发布树）。

## 一分钟安装

```bash
git clone <仓库地址> ~/mechanical-kit
cd ~/mechanical-kit
./install.sh                 # 自动装到 ~/.agents/skills 和已存在的 Agent 目录
mdkit doctor                 # 查看运行时路径与可选依赖
```

安装器默认建立符号链接，更新仓库后立即生效；不会联网、不会改系统设置。仓库本体就是运行时，`mdkit` 命令链接到 `~/.local/bin/mdkit`（可用 `--bin-dir` 改）。

### 支持的安装目标

| 目标 | 位置 | 说明 |
|---|---|---|
| `agents`（默认） | `~/.agents/skills/<skill>` | 通用 Agent Skills 标准位置，ZCode 等会读取 |
| `zcode` | `~/.zcode/skills/<skill>` | ZCode；也提供 `.zcode-plugin/plugin.json` 插件清单 |
| `claude` | `~/.claude/skills/<skill>` | Claude Code |
| `codex` | `~/.codex/skills/<skill>` | Codex |
| `cursor` | `~/.cursor/skills/<skill>` | Cursor |
| 任意目录 | `--target /path/to/skills` | 其他支持 `SKILL.md` 的 Agent |

```bash
./install.sh --target all          # 显式装到全部已知位置
./install.sh --target zcode        # 只装 ZCode
./install.sh --copy                # 复制而不是软链接
./install.sh --dry-run             # 只打印将执行的动作
./install.sh --uninstall           # 移除链接/副本；仓库与配置不删
```

默认 `auto` 只创建 `~/.agents/skills`，并额外写入已经存在的 Agent 目录；不会凭空创建不存在的生态目录。遇到同名非链接目录会拒绝覆盖（`--force` 可显式覆盖）。

## 包含什么

- **公式库**：《机械设计》12 个章库，式号即函数名，例题作断言。
- **表字典**：《机械设计课程设计手册》274 个表号 / 56,774 格 + 查找/标注层。
- **画法函数**：《机械制图》10 章 + 附录，输出 `gbdraw` AST。
- **证据链工具**：拆章、OCR、页图、逐格/扫线/编号一致性验收。
- **计算书与零件图流水线**：Markdown/HTML → PDF，SVG → 出图闸（L0 契约 + L1–L3 + common/part + “不适用”显式判定）→ PDF/PNG。

两份 skill（按需渐进加载，重构前后加载量见 [docs/skill-refactor-metrics.md](docs/skill-refactor-metrics.md)）：

| skill | 用途 |
|---|---|
| `mechanical-homework` | 做题、查表/公式、校核、GB/T 零件图、计算书、说明书审阅（内置单题最短路径与 4 份脱敏示例） |
| `mechanical-book-deposit` | 低频：把整本教材/手册沉淀成公式库、表字典或画法库，补章与验收 |

内置当前参考示例（位于 `skills/mechanical-homework/examples/`，均已脱敏且可独立复现）：

| 示例目录 | 类型 | 要点 |
|---|---|---|
| `worm-wheel-11-3/` | 蜗轮零件图（A4 1:2.5） | 齿圈式蜗轮，含计算脚本、`calc.json`、`SemSheet`、`features.json` 与说明书 |
| `output-shaft-kc-02/` | 输出轴零件图（A3 1:1） | 六段阶梯轴 + 两处移出断面 + 分区表，带字体全参闸 52/0/0/0 |
| `gear-kc-01/` | 大齿轮零件图（A3 1:2） | 腹板式直齿轮，真实圆弧圆角、`bore.*` 特征，带字体全参闸 47/0/0/0（3 项不适用） |
| `reducer-single-stage-vbelt/` | 课程设计说明书（19 页 PDF） | 单级圆柱齿轮减速器 + V 带，含参数确认单、`calc/s0~s5`、5 张 SVG 插图与 `build.py` |

## 快速使用

```bash
mdkit --version
mdkit list --book design
mdkit lib 10 --book design          # 第 10 章公式库的公开函数
mdkit lib 4 --book handbook         # 第 4 章表字典/判据
mdkit test all                      # 全部断言（约 9,310 条）
mdkit selftest                      # 路径 + 工具 + 全部断言 + gbdraw
mdkit book 计算书.md --pdf          # 计算书 → HTML/PDF
```

其他入口：

- `mdkit probe 书.pdf` 探文本层；`mdkit page 图.pdf out/` PDF 转 PNG；`mdkit ocrpdf ...` 整册 OCR。
- `mdkit prepare ...` 拆章、页图、OCR；`mdkit audit/state/index/numbering` 验收与对账。
- `python3 lib/drawing/charter/check.py 图.svg --calc 计算书.json --features features.json --fig-no KC-01 --part gear|shaft` 出图闸。
- `python3 lib/drawing/charter/mutants.py` 闸反测自检（需要本机 Chromium / fontTools）。

## 配置

所有路径均可通过环境变量或 `~/.config/mechanical-kit/config.json`（`MDKIT_CONFIG` 可改位置）设置：

| 环境变量 | 配置键 | 默认 | 用途 |
|---|---|---|---|
| `MDKIT_HOME` | `home` | 仓库根 | 运行时根目录 |
| `MDKIT_WORKSPACE` | `workspace` | `~/mechanical-kit/workspace` | 作业/项目根 |
| `MDKIT_KB` | `knowledge_base` | `~/mechanical-kit/knowledge` | 知识库根（`raw/assets`、`raw/sources`） |
| `MDKIT_BOOKS` | `books` | `$MDKIT_HOME/books` | 书的开发证据目录 |
| `MDKIT_CHROME` / `CHROME` | `chrome` | 自动检测 | Chrome/Chromium 可执行文件 |
| `MDKIT_DESIGNER` / `MDKIT_ORG` | `designer` / `organization` | `示例` / `示例单位` | 标题栏身份字段 |

```bash
mdkit config --set workspace=~/work kb=~/knowledge chrome=/path/to/chrome
mdkit doctor
```

## 仓库结构

```text
.
├── .zcode-plugin/plugin.json   # ZCode 插件清单
├── skills/                     # 两份标准 Agent Skill（唯一真源）
│   ├── mechanical-homework/
│   └── mechanical-book-deposit/
├── mdkit                       # PATH 入口
├── mdkit.py, mdkit_paths.py    # 主 CLI 与路径/配置解析
├── lib/                        # 公式库、表字典、画法函数、出图闸
├── bin/                        # macOS arm64 Swift 小工具 + 源码
├── check/                      # 表/图/编号验收脚本
├── book/                       # 拆章与页图总控
├── draw/ templates/            # 出图与计算书模板
├── docs/                       # 架构图、制图规程与 skill 加载量指标
├── tests/                      # skill lint、可移植性、契约回归、安装器与发布检查
├── scripts/build-release.sh    # 白名单生成干净发布树
├── install.sh                  # 跨 Agent 安装器
├── books/                      # 仅开发主干：书证据/handoff，不进发布
└── dev/                        # 仅开发主干：历史记录与旧工具，不进发布
```

发布树用白名单生成，不包含 `books/`、`dev/`、PDF、OCR 源、日志或私有路径：

```bash
./scripts/build-release.sh --go /tmp/mechanical-kit-release
```

## 平台与依赖

- **核心（查表、计算、测试）**：Python 3.9+，无第三方依赖。
- **计算书 PDF / 出图闸量测**：Node（KaTeX 批次渲染）、Chrome/Chromium、Pillow/numpy（部分验收脚本）。
- **OCR / PDF 渲染**：`bin/` 自带 macOS arm64 二进制与同名 `.swift`；其他平台或架构可用 `swiftc -O` 重编。缺这些能力不影响查表与计算。
- **字体**：零件图默认仿宋字体栈；如本机缺字体，按 `skills/mechanical-homework/references/svg-pipeline.md` 配置或替换。

## 数据与版权

仓库只放**能力**，不放来源：

- 三本教材/手册的 PDF、页图、OCR 源不在仓库，需自备并放 `$MDKIT_KB`。
- 没有 `books/` 时，`mdkit test all` 会跳过依赖 handoff 的交叉核对，其余断言照跑；输出会标明跳过数量。
- 数值以原书为准；原书印刷错误按原样保留并在表字典 `注` 字段标明。

## 开发与验证

```bash
bash tests/run_all.sh                                       # skill lint + 可移植性 + 路径 + charter 契约 + 安装器 + selftest
bash tests/release_check.sh                                 # 白名单构建干净发布树并做安装与自检
python3 lib/drawing/charter/mutants.py                      # 出图闸反测（需要本机 Chromium / fontTools）
```

也可单独运行各项检查（`tests/skill_lint.py`、`tests/portability_check.py`、`tests/test_paths.py`、`tests/test_charter_contract.py`、`tests/install_smoke.sh`、`mdkit.py selftest`）。

开发主干保留 `books/` 与 `dev/` 证据；发布前必须用 `scripts/build-release.sh` 重新生成并检查干净树。版本号唯一真源是 `VERSION`，改版本时同步 `.zcode-plugin/plugin.json` 与 `CHANGELOG.md`。本仓库不会自动 push 远端。

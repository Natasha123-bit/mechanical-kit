---
name: mechanical-homework
description: 机械设计/机械原理作业、课程设计与制图：查公式与标准表、校核计算、画 GB/T 零件图、生成计算书 PDF、审阅说明书。Use for mechanical design homework, formula/table lookup, gear or shaft drawings, and design-report review.
license: MIT
compatibility: Python 3.9+; Chrome/Chromium optional for PDF and drawing gates; macOS optional for Vision OCR.
---

# 机械设计/机械原理作业

用公式库、表字典、制图函数和验收闸完成计算、绘图与计算书。只读需要的参考，不一次加载全部 references。

## 单题最短路径（开工先照此，不另做目录探查）

1. **读对应章文件**：`references/design/chNN.md` 顶部已给教材页码、偏移、页图路径、公式库与函数；不要全仓库 `grep` 题号，不要逐层 `ls/find` 找书或知识库。
2. **要原题页才翻页**：先用 `references/design/book.md` 或章首的页码换算定位，按章首命令只渲染该页；不要从整本 PDF 逐页试。
3. **一次算完**：查 API 后把取值、试算、圆整、校核写进一个 `compute.py`（或一个 heredoc）一次跑完；不要零散多次调用 Python。
4. **旧解答只看版式**：数值一律回到公式库和页图重算，不通读旧脚本；发现疑点写进交付说明。
5. **目标 2 分钟**：开工不设“探查阶段”；需要页图/表值时才读取，完成后直接出计算书/图。

## 运行前置

- 命令入口：`mdkit`（安装器已链接；也可运行仓库根 `./mdkit`）。
- 首次或路径异常时跑一次 `mdkit doctor`；路径已知后直接按章文件动手，不要重复探查目录。缺 Chrome 只影响 PDF/出图闸，不影响查表与计算。
- 路径通过 `MDKIT_WORKSPACE`（作业根）、`MDKIT_KB`（知识库根）、`MDKIT_BOOKS`（书证据）或 `mdkit config --set ...` 配置。下文 `$MDKIT_KB` 指知识库根。
- 题面或老师要求与手册不同：照做并说明依据，但**只落在当前项目**，不要改 skill 或库来迁就特例。

## 任务路由

| 任务 | 先读 | 关键入口 |
|---|---|---|
| 查公式/表值/选型/校核 | 对应章 `references/design/chNN.md` | `mdkit list --book design`、`mdkit lib 10 --book design`、`mdkit lib 8 --book handbook` |
| 整章习题、单题计算 | 章文件 + `references/pitfalls-calc.md` | 公式库函数优先，表值再查字典 |
| 齿轮/蜗轮零件图 | `references/gb-gear-drawing.md`、`part-drawing-a3.md` | `draw/gbdraw.py`、`lib/drawing/sem.py`；示例 `examples/worm-wheel-11-3/`、`examples/gear-kc-01/` |
| 轴类零件图 | `references/shaft-part-drawing.md` | 参数化生成 → `charter/check.py` → PDF；示例 `examples/output-shaft-kc-02/` |
| 改图、反复调参 | `references/svg-pipeline.md`、`work-loop.md` | `lib/drawing/charter/devloop.sh` |
| 计算书排版/PDF | `references/calc-book-layout.md` | `mdkit book 计算书.md --pdf` |
| 减速器课程设计 | `references/reducer-design.md` | 参数确认单→11 节；示例 `examples/reducer-single-stage-vbelt/` |
| 审阅/复核说明书 | `references/design-review-audit.md` | 先渲染页，再按轴系/力学/文字分组核 |
| 查教材某页/查图系数 | `references/books.md`、`textbook-chart-reading.md` | 页码换算后读页图，不凭记忆 |
| 制图规范/标题栏/明细栏 | `references/drawing-book-ast.md` | 国标固定数字可直接引用 |
| 说明书插图 | `references/mech-frame.md` | 轴草图/力学模型/弯矩图/转矩图 |
| 出图验收规则与闸 | `references/drawing-gate.md`、`work-loop.md` | `lib/drawing/charter/check.py` |
| 常见错误 | `references/pitfalls-calc.md`、`pitfalls-drawing.md` | 动手前与交付前各扫一遍 |

章目录：`design` = 机械设计 1–15 章（`references/design/ch01.md`…`ch15.md`）；`handbook` = 课程设计手册（`skills/mechanical-book-deposit/references/handbook/chNN.md`）。`handbook` 章文件也可用 `mdkit lib <章> --book handbook` 查 API。

## 主流程

1. **读题并固定事实**：逐字抄下已知量、单位、图注与表格。上下文摘要或上一轮结论里的参数不可信；出图前回原题/计算书 grep 核对模数、齿数、直径、精度等级等关键数。
2. **查库与取值**：先找公式库函数（式号即函数名，数值只信测试过的结果）；要条文/符号 grep OCR 源；要表值或曲线读页图，坐标标定后取值，不猜。
3. **计算**：按该章解题步骤和教材范式列式，不跳步；写清每个查表/查图取值的表号/图号与页码。单位统一（N·m 与 N·mm 不混用）。
4. **出图（如需要）**：先读 `work-loop.md`；旧图先跑当前全参闸，缺 `data-role`/`features.json` 只当版式参考，不当底稿。用 `SemSheet` 一次建好语义轮廓与 `features.json`，再导出并跑 `charter/check.py`。**不要自拟检查器，不要手改 SVG 坐标。**
5. **排版交付**：计算书用 Markdown + `mdkit book --pdf`；插图可用命名页横放。零件图必须导出 PDF 并回渲检查，只有 SVG 不算交付。
6. **交付前自检**：尺寸链闭合、结构判据正确、查表有据、前提假设写明；计算书文字与图上粗糙度、配合、结构尺寸逐项互校；记录“未检查/受限”项，不伪装通过。

## 硬约束

- **数值与几何不靠 vision**：vision 只用于读题和整页观感复核 1–2 次；图上线位、尺寸、数字用坐标断言、像素探针或文本 grep。读小字给坐标或裁切区域。
- **视觉与几何两个信息源要分开**：参考图先读 SVG 源码（`data-role` 等可执行规格），位图只判“有没有”，量不出“几毫米、朝哪边”。
- **单一事实源**：同一尺寸/键长/段长/技术要求计数不要在多处手写副本；改一处要同步生成链和校核数据。
- **先写断言再出图**：把线位、留白、字数列成断言，生成后立即跑；不要出图→截图→问 vision 再补探针。
- **闸是底线不是装饰**：交付验收唯一入口是 `lib/drawing/charter/check.py`；报 ✗ 或“未检查”时逐条处理，不把未检查当通过。
- **交付必须可打开**：检查文件存在、页数、MediaBox、能栅格化；改图后重新导出 PDF，判据是 PDF 时间晚于 SVG。
- **预算与节奏**：单份作业（计算书+一张图）目标 20 分钟内；每完成计算/PDF/改图报一句进度与剩余工作；超过 40 分钟无交付主动说明卡点。

## 工具速查

- `mdkit list [--book design]`：列出章库；`mdkit lib <章> [--book ...]`：打印公开 API。
- `mdkit test all`：全部断言；`mdkit selftest`：路径+工具+库。
- `mdkit probe <pdf>`：探文本层；`mdkit page <pdf> <out>`：PDF 转页图；`mdkit ocrpdf`：整册 OCR（macOS Vision）。
- `mdkit book <md> --pdf`：计算书转 HTML/PDF；`mdkit book --selftest`。
- `python3 lib/drawing/charter/check.py <图.svg> --calc <json> --features <json> --fig-no <号> --part gear|shaft`：出图验收。
- `lib/drawing/charter/devloop.sh`：改图循环（build → check → 截图裁局部）。

参考文件按需读取：`books.md`、`calc-book-layout.md`、`design-review-audit.md`、`drawing-book-ast.md`、`drawing-gate.md`、`gb-gear-drawing.md`、`mech-frame.md`、`part-drawing-a3.md`、`pitfalls-calc.md`、`pitfalls-drawing.md`、`reducer-design.md`、`shaft-part-drawing.md`、`svg-pipeline.md`、`textbook-chart-reading.md`、`work-loop.md`，以及 `references/design/`。

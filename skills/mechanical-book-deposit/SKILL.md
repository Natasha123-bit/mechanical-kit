---
name: mechanical-book-deposit
description: 把教材/手册整本或某章沉淀成公式库、表字典或画法库，补章、重建章节地图、重跑验收。Use when ingesting a textbook or handbook into mechanical-kit libraries and evidence.
license: MIT
compatibility: Python 3.9+; macOS with Swift/Vision for OCR tools; optional Chrome for drawing checks.
---

# 教材沉淀（整本书 → 一章一库）

低频任务：一本新书或一个补章批次走一次。**单题计算、查表、画图请用 `mechanical-homework`**。

产物两类，不要额外膨胀文档：

1. `lib/<book>/<主题>_chNN.py` + `<主题>_chNN_tests.py`：可调用函数、表字典与断言。
2. `references/<book>/chNN.md`：章知识（解题步骤、公式/表清单、例题对照、抽查证据、未核项）。

## 运行前置与路径

- 先跑 `mdkit doctor`。书 PDF、页图、OCR 源是外部输入：`$MDKIT_KB/raw/assets`、`$MDKIT_KB/raw/sources`；开发证据放 `$MDKIT_BOOKS/<book>/`。
- 这三类原始材料不进仓库：PDF 需自备并遵守版权；页图与 OCR 源也不随套件分发。
- 代码/表值改动必须落在 `lib/`；章知识落在 skill 的 `references/`，不要写到私人文库。

## 开工三问

1. 书 PDF 路径是什么？
2. 有没有现成目录/章节页对照、页图或 OCR 源？
3. 书的短代号是什么（小写字母/数字/下划线，如 `design`、`handbook`、`drawing`）？

已有书续做时只确认增量范围。先判断书型：读 `references/book-deposit-playbook.md`，不要按书名猜。

## 主流程

1. **判形态**（判错全盘错）：
   - 公式型（教材）：编号公式几十上百条 → 式号即函数名 + 表值 + 例题断言。
   - 表型（手册/标准）：表号上百 → L1 表字典（证据）/ L2 判据函数 / L3 标注串，三层都要交。
   - 图样型（制图）：图几百张 → 画法函数 + 图幅层，输出 `gbdraw` AST；**禁止手写 `<path>`**。
2. **探文本层与建章节地图**：先 `mdkit probe 书.pdf` 看 `chars`/乱码，再决定 OCR。章节边界取目录；页眉只用于标定偏移，不按全书常数类推。拆章/页图/OCR 用 `mdkit prepare`，细规见 `references/book-splitting.md`。
3. **建证据骨架**：`books/<book>/` 下保留章节地图、handoff 原始读数、进度与验收记录；页码偏移、缺页、错位块只写进 `references/<book>/book.md`，不要写进主 skill。
4. **沉淀主体**：
   - 每章一个库 + 测试文件；数值按书的原值，例题作断言，容差按书/题要求。
   - 表值字典保留 `注` 字段说明存疑、跨页拼接、OCR 纠正；L2 判据与 L3 标注接口先用真值跑最小闭环。
   - 章文件固定结构：解题步骤 → 页码/页图 → 公式 → 表 → 例题对比 → 抽查证据 → 交叉验算 → 未核清单 → 查图指引 → 用法 → 易错点。
5. **验收再签字**：先跑静态/契约检查，再跑双解释器断言、逐格对账与抽查；判据是“不一致 0、缺席 0、抽查通过”，不是“抽样 5 格过了”。不得用 vision 替代像素/坐标/逐格核对。
6. **收尾记录**：更新验收记录、状态与快照；把新书登记到 `references/books.md`，章差异写进 `references/<book>/book.md`。报告写明跳过了哪些项及原因。

## 硬约束

- **原始证据只增不改**：`$MDKIT_KB/raw/` 是只读证据链；沉淀只读它、不写回。
- **不要只交 L1**：只存表字典会被打回；必须有可调用的判据/标注层和真值闭环。
- **每本书独立探**：同一本书两卷的文本层可能不同；每本、每章都探，不凭上一本类推。
- **先验最小闭环再派活**：新接口先用书上真值跑 3 档表 + 1 个选型 + 1 条标注 + 1 组越界拒绝，贴真实输出再批量。
- **派活写清合同**：任务书包含输入路径、产物路径、验收命令、禁止事项；不把本机私有路径、账号或通知方式写进 skill。合同模板见 `references/dispatch-contracts.md`。
- **版本与发布**：改动逐批提交；发布前用 `scripts/build-release.sh` 生成干净树并跑检查。版本号唯一真源是 `VERSION`。不要自动 push。

## 任务路由

| 任务 | 读 |
|---|---|
| 书型判断、完整流程、阶段验收 | `references/book-deposit-playbook.md` |
| 拆书、章节地图、页图、OCR | `references/book-splitting.md` |
| 表格三层（字典/判据/标注） | `references/table-index-layer.md` |
| 公式库落地与验收断言 | `references/formula-library-acceptance.md` |
| 验收证据与抽查记录 | `references/acceptance-evidence.md` |
| 批次与并发任务管理 | `references/batch-operations.md`、`references/sedimentation-delegation.md` |
| 任务合同与验收清单 | `references/dispatch-contracts.md` |
| 书清单与路径 | `references/books.md`、`references/<book>/book.md` |
| 页码/版本/发布边界 | `references/version-control.md` |

## 工具速查

- `mdkit probe <pdf>`、`mdkit ocrpdf`、`mdkit page`、`mdkit chmap`、`mdkit split`、`mdkit prepare`。
- `mdkit test all` / `mdkit test <章> --book <书>`：双解释器断言。
- `mdkit tables`、`mdkit numbers`、`mdkit audit`、`mdkit state`、`mdkit index`、`mdkit numbering`、`mdkit paths`。
- `python3 lib/drawing/charter/check.py ...`：图样章验收；`python3 check/编号一致性.py`：编号闭环。
- 脚本真身在 `skills/mechanical-book-deposit/scripts/`；改完先 `python3 -m py_compile` 或小样例验证。

参考文件按需读取：`books.md`、`book-deposit-playbook.md`、`book-splitting.md`、`table-index-layer.md`、`formula-library-acceptance.md`、`acceptance-evidence.md`、`batch-operations.md`、`sedimentation-delegation.md`、`dispatch-contracts.md`、`version-control.md`，以及 `references/<book>/`。

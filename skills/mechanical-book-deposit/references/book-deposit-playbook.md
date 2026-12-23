# 整本教材沉淀 · 可复用方案

换书只改 `<书PDF>`、`<书目录json>`、`<工作目录>`、`<知识库目录>`（`$MDKIT_KB`）。主代理出方案/任务书/验收；批量执行（OCR、按章写库、自检）交给执行代理。

## 阶段 0 · 判定要不要 OCR

```bash
pdftotext -f 50 -l 52 <书PDF> - | head -40   # 中文是否可读
mdkit probe <书PDF>                          # 看 chars
```

文本层可读 → `pdftotext` 分章，跳过 OCR（省约 90% 时间）；乱码/空白 → Swift+Vision。产物：`$MDKIT_KB/raw/{sources,assets}`、`$MDKIT_BOOKS/<book>/handoff-chNN`。

## 阶段 1 · 章节地图与拆分（机器做）

```bash
mdkit chmap <书PDF> -o $MDKIT_BOOKS/<book>/页眉扫描.jsonl
mdkit prepare --book <书PDF> --chmap $MDKIT_BOOKS/<book>/页眉扫描.jsonl --slug <book> --report-only
mdkit prepare --book <书PDF> --chmap $MDKIT_BOOKS/<book>/页眉扫描.jsonl --slug <book> \
  [--only 8,9] [--skip-existing] [--split-only] [--no-ocr]
```

1. 手抄目录 → `$MDKIT_BOOKS/<book>/book_toc.json`（章名 + 起始印刷页，只当**候选**）。
2. `--report-only` 只打地图；**边界以页眉实测为准，目录只在页眉读不出时用**；差异写进 `book_prepare.py` 的 `ERRATA`，别改 raw。
3. 逐章出单章 PDF + 页图 + `chNN-全章OCR.md`；每页 3~5 s，406 页约 25 min。

**坑**：偏移不恒定（扫描掉页会分段跳变），逐章标定；章末常多切 1~3 页，写勘误，别改 raw。细规见 `book-splitting.md`。

**手册类（无「第N章」页眉）**：`chmap` 全空，换 `mdkit ocrpdf <整本> 1 <总页> _full_ocr` → `mdkit handscan footer _full_ocr -o $MDKIT_BOOKS/<book>/页脚扫描.jsonl` → `mdkit prepare ... --chmap 页脚扫描.jsonl --toc $MDKIT_BOOKS/<book>/book_toc.json --slug <book> --report-only` → `mdkit prepare ... --slug <book> --no-ocr` → `python3 book/assemble_sources.py 章节地图.json _full_ocr $MDKIT_KB/raw/sources/<book> --slug <book> --chmap 页脚扫描.jsonl`。必做：① 锚点改「偏移众数 ±2」（写死 `2..5` 会丢锚点），拿老书 `--report-only` diff 到一字不差；② 核章首页 OCR 首行「第N章 章名」（目录页码会错）。细节 `book-splitting.md` §7。

## 阶段 2 · 出任务书

必须含 6 件事：

1. **每章产物**：`<主题>_chNN.py`（编号式函数+表字典）+ `_tests.py`；概念章写 `references/<book>/chNN-general-notes.md`（术语/关系清单），不硬造公式库。主题名固定：`belt/chain/gear/worm/screw/key/weld/friction/strength/bearing_s/bearing_r/shaft/clutch/general`。
2. **零猜测**：核不到写 `raise NotImplementedError("待核：式xx-xx，p.NNN")`；表值写 `None`；不许用通用教材知识补符号。
3. **页码**：函数/字典 docstring 末 `[核:p.NNN]`，以页图页眉为准。
4. **登记表**：先交 `handoff-chNN/00-清单.json`（式/表/例题完整清单），再分 A 公式 / B 表值 / C 断言 / D 例题复核 / E 边界勘误。
5. **批次硬闸**：一批 3 章；每批结束停下等用户回「继续」；状态只写「待验收（自检已过）」，「已验收」只能验收方改。
6. **模型白名单**：有白名单/预算时写死可用模型与「越界即停」。合同见 `dispatch-contracts.md`。

## 阶段 3 · 执行

每章 `00 → A → B → C → D → E`，handoff 全留档。批量 OCR 交脚本（`ocrbox` 独立二进制，有 shell 即可跑，先试一页）。

## 阶段 4 · 执行方自检

- 双解释器 `python3.12` 与 `/usr/bin/python3` 跑 `<mod>_tests.py` 均 exit 0。
- 断言数 ≥ 编号式数；每张表字典至少覆盖 1 行。
- 写进 `$MDKIT_BOOKS/<book>/沉淀进度.md`，状态 **待验收**；中断后照它续做。
- **批闸两侧都要把**：执行方每批停等「继续」；验收方按批验、过了才放行下一批；未验过的批不许开下一批。

## 阶段 5 · 验收（亲自跑，禁采信自述）

| 检查 | 命令 | 判据 |
|---|---|---|
| 断言 | 双解释器 `<mod>_tests.py`（或 `mdkit test <章> --book <书>`） | 均 exit 0，断言数与进度表一致 |
| 表值 | `mdkit tables <模块> <表字典> <页图> [--label-idx 0]` | 不一致 = 0（已知局限见脚本文档） |
| 例题 | `recheck_<批>.py`：只用库函数 + 书上输入复算书上中间值 | 偏差 ≤0.5%，或指认为书上取整 |

补充：抽查页图（`sips -c` 裁小区域 → 看/OCR 复核）；偏差归因（书上先圆整再递推 p、δ、η 会到 1~2%，记录指名哪步圆整）。动手前读 `formula-library-acceptance.md`。记录落 `$MDKIT_BOOKS/<book>/验收记录.md`：每章一行（断言数、例题项数、最大偏差、结论）+「已知偏差」+「工具局限」。

## 阶段 6 · 收口

进度表各章全绿 + 累计断言数 + 累计未核项；references 记三条：工具在哪、坑有哪些、下次谁干什么。

## 反复踩过的坑

见各专题：`book-splitting.md`（目录页码/窄列/OCR 分工）、`formula-library-acceptance.md`（数字并 token、`None` 破折号）、`acceptance-evidence.md`（续表归属、抽核）。另记：概念章不硬造公式库；LLM 逐页抄书不可行（脚本批量转文字）；执行方自称「已验收」会污染进度表。

## 章节沉淀：产物是公式库，不是笔记（8 步）

用户要回收章节产物时，要的是**像 `lib/design/gear_ch10.py` 的公式库**（式号即函数名+表值 dict+例题断言 `*_tests.py`），不是散文总结。

0. **清场**：上一轮半成品（公式清单、编译/wiki 目录）归档删或标 `未核`；`$MDKIT_KB/raw/` 是输入，保留。
1. **grep OCR 定位式子**（`grep -n "11-1[0-3]" $MDKIT_KB/raw/sources/<book>/ch11-全章OCR.md`，顺带 `## p.xxx`），列「式号→页→页图」。文本层抄得出的直接用；**只有公式体被 OCR 打碎的页才读图**（残迹 `R=及=25`、`dm'z3`、`op-L53KT2`），一次一页只问「本页编号公式逐字抄出」。页图偏移先验页眉/页脚，拿该章 `## p.xxx` 与页图序号现算，换章重算。
2. **公式清单先交用户确认**：编号+名称+类型（校核/设计/中间量）+页码；列出要用户定的命名/拆分/插值/测试基准四类问题。
3. **建库**：`lib/<book>/<主题>_chNN.py`，函数名 `eqNN_xx`，希腊字母 Unicode、下标 `_1`；docstring 写式号/适用条件/符号含义单位。**角度量纲全库定死弧度**，另给 `度()`/`弧度()`；唯一吃度的式（如 `Y_β=1−γ/140°`）封成 `螺旋角影响系数(γ_度)`——混量纲不报错只会错。
4. **已核写代码，未核写 `raise NotImplementedError("(11-13) 待读 p017.png")`**，不按记忆补符号。
5. **表逐格核**：表值存 dict（如 `表11_5_KA`），键用课本原词、注释写页码；坐标 OCR 拿格位+高倍裁剪视觉复核，冲突以**坐标重建**为准；只收核实行列。`None` 只许来自书上破折号/空白并在 `注` 说明几处、哪行；跨页续表要合并并注明哪个链号在哪页。
6. **测试**：该章例题从已知到最终结果逐项 assert（容差 ≤0.5%）；设计式与校核式互为反函数再 assert；全绿才算完成。
7. **回写**：范式、符号表、「式号→页码→页图→已核/未核」写进 `references/<book>/chNN.md`（一章一文件，不按日期命名）；下一轮从它开始。
8. **核读按页段外包**：公式段 2–3、表值段 2、建库 1、校验 1；固定 handoff JSON；模板/schema/三关见 `sedimentation-delegation.md`。回来自称「核过了」不算数：跑测试、抽 5 处翻页图、自造数据反算 3 个式，全过才说「可以调用」。

## 不要为「查条文」去跑编译

实测一章 32 页编出 141 页 wiki，体积 7.4 倍、一章 25–30 分钟，而 grep OCR 是 0.00 秒。**结论：解题场景不编译**，只在跨章跨书对齐口径时值那 25 分钟。硬约束：源 **≤4KB 且不含大表**（1.6KB 双栏表会撑爆分析）；`ingestReasoning: high` 才有 16,384 预算（`maxContextSize` 再大也只有 8,192）；大表先剥表格体（`strip_tables.py`）。

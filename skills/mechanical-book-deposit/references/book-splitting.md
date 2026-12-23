# 扫描教材：按章拆分与验收

适用：无文本层或文本层 CID 乱码的扫描教材，拆成单章 PDF + 页图 + 全章 OCR 源。工具在套件内：`bin/chmap`、`bin/pdfsplit`、`bin/renderall`、`bin/ocrpdf`、`book/book_prepare.py`；入口 `mdkit`（首次自动 `swiftc` 编译）。

## 1. 三条命令

```bash
mdkit chmap "<整本.pdf>" -o "$MDKIT_BOOKS/<book>/页眉扫描.jsonl"   # 406 页约 6 分钟
mdkit prepare --book "<整本.pdf>" --chmap "$MDKIT_BOOKS/<book>/页眉扫描.jsonl" --slug <book> --report-only
mdkit prepare --book "<整本.pdf>" --chmap "$MDKIT_BOOKS/<book>/页眉扫描.jsonl" --slug <book> \
    [--only 5,8] [--skip-existing] [--split-only] [--no-ocr]
```

`--report-only` 秒级打印地图，**先看地图再拆**：宁可先改 `book_toc.json`，别等 800MB 页图跑完才发现边界错。

## 2. 边界算法

- **目录权威**：`book_toc.json` 的 `printed_start` 从教材目录 OCR 抄（`mdkit ocrpdf book.pdf 1 18 outdir`），人工核后填。章首页常无页眉，不能靠页眉找章首。
- **页眉只标定偏移**：`chmap` 给「第N章 + 印刷页码」，算 `偏移 = 书内页 − 印刷页`。
- **偏移不恒定**：扫描件掉页会造成分段跳变（逐书偏移见 `references/<book>/book.md`）。算法：① 取所有 `(pdf,printed)`，只留 `2≤pdf−printed≤5` 且 `printed` 严格递增（滤 OCR 误读）；② 锚点间线性插值逐页印刷号，首尾按最近锚点外推；③ 按目录归章，连续同章页合成范围。
- **章末错位块**：篇首页/下章首页/某正文页重复、夹着上章尾巴（页数多、尾部页码回跳）。`book_toc.json` 加 `exclude_pdf` 剔除；夹着的真页用 `pdfsplit` 抽 `chNN-补页-xxx.pdf`，页图补进 `assets/chNN/` 下一序号。
- **文件里没有的章**：`book_toc.json` 标 `in_scan: false`，自动跳过。

## 3. 验收（必做）

1. **与手工拆分对齐**（最硬证据）：已有手工章 PDF 时比对页数 + 首页 OCR 首行。
2. **逐章自动化断言**：

```python
secs = re.findall(r"^## p\.(\d+)", txt, re.M)
assert len(secs) == c["pages"]          # OCR 段数 == 地图页数
assert f"第{c['ch']}章" in 首段正文       # 首段是章首页
```

   章名逐条打印目检。
3. **抽样视觉**：抽一章 `p001.png` 确认章首页、正文表格清晰、无裁切。
4. **页数三处一致**：`章节地图.json` 的 `pages`、`mdls -name kMDItemNumberOfPages` 的 PDF 页数、`ls $MDKIT_KB/raw/assets/<book>/chNN | wc -l`。

## 4. 命名与格式（下游全靠它，别自创）

| 产物 | 路径 | 规则 |
|---|---|---|
| 章 PDF（临时） | `$MDKIT_BOOKS/<book>/_split/chNN-章名.pdf` | NN 两位，章名取教材原词；渲完可删，`--split-only` 重建 |
| 页图 | `$MDKIT_KB/raw/assets/<book>/chNN/p001.png…` | **三位零填充**，`p{k}` = 章内第 k 页 |
| 全章 OCR | `$MDKIT_KB/raw/sources/<book>/chNN-全章OCR.md` | 每页 `## p.印刷页（章内第 k 页，chNN/p{k:03d}.png）` |
| 章节地图 | `$MDKIT_BOOKS/<book>/章节地图.{json,md}` | 章 / 书内页 / 印刷页 / 页数 / 偏移 |
| 勘误 | 同 `章节地图.md` 末节 | 缺页、错位、未收全、偏移跳变 |

OCR 公式体和表体必坏（残迹 `dm'z3`、`op-L53KT2`），每个 `## p.` 段必须能定位回页图；下游只从页图核公式与表值。

## 5. 交付必须写「勘误」

缺页（印刷页跳号）、错位块、章首页缺失、章被截断、整篇不在文件里——写清楚并标「正常现象，不是拆分错」，否则接手者会把缺页当正常或反过来排查半天。勘误由**生成脚本**写进 `章节地图.md` 末节（`book_prepare.py` 的 `ERRATA` 常量）：`--report-only` 会重写该文件，手改会丢；不另立第二个 md。

## 6. 工具坑

- `renderall` 输出名必须零填充（`p%03d`），否则 `p1…p10` 排序错乱，OCR 源写 `p001.png` 会取不到图。
- OCR 每页**首行常为空**（页眉识别在第二行）；核页码用 `grep -m1 -E '第N章|[0-9]{3}'`，别 `head -1`。
- 一次性脚本写 `$MDKIT_WORKSPACE/scratch/xxx.py` 再运行；终端多行 heredoc 引号嵌套易卡超时。
- `chmap` 用 `.accurate` + scale 4（`.fast` 认不出小号中文页眉），406 页约 6 分钟，只跑一次。
- `页眉扫描.jsonl` 放持久目录（`$MDKIT_BOOKS/<book>/`），别放会清理的临时目录。

## 7. 无「第N章」页眉的书（手册类）

判据：先 OCR 一页正文，首行不是「第N章」+章名 → 换链（否则 `chmap` 全 null）：

1. 整本逐页 OCR 一次：`mdkit ocrpdf <整本.pdf> 1 <总页> _full_ocr`（约 0.6 s/页，`p%03d.txt`）。
2. 页脚造伪 chmap：`mdkit handscan footer _full_ocr -o $MDKIT_BOOKS/<book>/页脚扫描.jsonl`（或 `scripts/handbook_scan.py footer …`）。抓每页末两行 `[•·]\s*(\d{1,3})`（尾部标点可能 `．。，`，正则别要求数字结尾），产 `{pdf,printed,head,flag}`，并打印**偏移众数**与跳号/回跳页；`book_prepare` 只用 `pdf`/`printed`。同脚本 `tables` 归集 `表N-x` 出 `表清单.json`。
3. **偏移用众数不写死区间**：锚点过滤改「全书偏移众数 ±2」（手册偏移可能远超 5，写死 `2..5` 会全丢）；改完拿老书 `--report-only` 与既有 `章节地图.json` **diff 到一字不差**。
4. 复用 OCR 组装章源：`python3 book/assemble_sources.py 章节地图.json _full_ocr $MDKIT_KB/raw/sources/<book> --slug <book> --chmap 页脚扫描.jsonl`；`book_prepare --no-ocr` 只拆 PDF + 渲图，别再按章 OCR（多花约 20 分钟）。
5. 逐章核章首页：`start` 页 OCR 首行应为「第N章 章名」，否则目录页码错（实测目录把上一章续表页算成下章起始）。
6. 页脚读不到是常态：章首页、整页图表页无页脚，别当缺页；按恒定偏移推出后与章首页标题对齐。
7. **表清单 `pages` 是「出现页」不是表头页**：正文引用「见表6-1」「表6-1 续表」也会被收；2 页表可列 7 页；有些表号正文引用而表体在别章/纯文字，显示「无页」。派活必须写明，让执行方**回页图核起始页**并写进 `00-清单.json`，否则按第一页切表会从中间错。

## OCR 分工

- `bin/ocrbox` 是独立 arm64 二进制（Apple Vision 封装），仅 macOS，有 shell 即可 `ocrbox 页.png` 得 `x y w h 文本`，按 y 聚行当表。
- 批量转文字（整册数百页、3~5 s/页）必须脚本，不交模型逐页抄：慢、贵、输出不同、无法 diff。
- 视觉只补难格：窄列、乱码公式、被并成一个 token 的相邻数字；handoff `"how":"vision"` + `"png":"p017.png"` 留痕。
- 分层：**脚本出全量文本 → 代理视觉补难格 → 验收脚本逐格比 + 抽查页图**。
- **引擎是选型，不是待升级项**：Apple Vision 给行级文本 + 逐行 bbox（2056×2927 约 0.57 s/页，零模型零依赖），公式表体必坏但坐标准、可 diff、可复现。生成式文档模型能出 Markdown/HTML 表/LaTeX，但无逐行 bbox，会把数字「读顺」成假值；曲线标定、窄列复核、逐格对账都靠坐标与原文 token。只可当**第二读手**交叉核盲区；否则别换引擎（不提升可信度，多一条误差链，且要重跑半小时以上 OCR）。

## 只拆几章（不进沉淀流程）

探 outline → 节号定位 → 读页眉/目录定边界 → `mdkit split` → 验收页数与首页首行。本书偏移、错位块、章边界见 `references/<book>/book.md`。

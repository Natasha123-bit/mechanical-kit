# 书清单（加书只改这里 + 新建 `<book>/book.md`）

| 书 | 书根 | 章数 | 章映射与例外 | 章文件 | 公式库 |
|---|---|---|---|---|---|
| 《机械设计》（濮良贵 第十一版，第一至四篇） | `$MDKIT_BOOKS/design/` | 15 | `references/design/book.md` | `references/design/` | `lib/design/` |
| 《机械原理》（西工大 孙桓 版；本机无 PDF） | `$MDKIT_BOOKS/mechanisms/` | — | `references/mechanisms/book.md`（待建） | `references/mechanisms/` | `lib/mechanisms/` |
| 《机械制图》（331 页，纯扫描无文本层） | `$MDKIT_BOOKS/drawing/` | 10 | `$MDKIT_BOOKS/drawing/页眉扫描.jsonl`（逐页 `pdf`/`printed`；**印刷页 + 8 = PDF 页**） | 无 `chNN.md`；见 `references/drawing-book-ast.md` | 无（`lib/drawing/` 是图面 AST） |

## 标准件数据源（非教材，不沉淀）

《机械设计课程设计手册》（第5版），330 页，**纯扫描无文本层**（`mdkit probe` chars=0），只能渲页图/OCR。教材给公式与系数表，**标准件尺寸与 C、C₀ 在此**（轴承、键、联轴器、电动机…）。

1. 目录 OCR 前 16 页（PDF 索引 7 是目录）：两栏；页码列 x>400，须与条目同 y。
2. 页码：第6章 **PDF 页 = 印刷页 + 11**（42→053、68→079、70→081），会漂：第17章印刷 221 = PDF **233**（+12）。不硬算：候选页 72 dpi 缩略图与 `$MDKIT_KB/raw/assets/handbook/chNN/pNNN.png` 归一化相关取唯一高峰（正确页 ≈0.997，邻页 ≤0.26）；5–8 px 小标注从原 PDF 按 **600 dpi** 重渲裁图。
3. **表6-1 深沟球（GB/T 276—2013）跨印刷 68–70**：6000 系列 68 起，6200/6300 系列 70（p081）；列 = 代号|d|D|B|安装尺寸|C/kN|C₀/kN|极限转速。
4. **表页码（印刷/PDF 索引，+11）**：表6-1 深沟球 68–70（68/79、70/81）；表6-2 圆柱滚子 71 起（82）；表6-6 角接触球 77–78（88 收 70000、89 收 72xx）；表6-7 圆锥滚子 79（90）；表6-8 推力球 80 起（91 起，已 303xx，找 513xx 前后翻）。按锚点跳附近逐页确认表号，勿从 p001 顺扫。
5. **表6-7、表6-8 整页旋转 90°**：先 `PIL.Image.rotate(-90, expand=True)` 存 `_rot.png` 再读；表6-1/6-2/6-6 正向。
6. **表6-6 载荷列双栏（70000C/70000AC 各一组），各带 `a/mm` 压力中心距**：一行 `… r_a | a(C) | C(C) | C₀(C) | a(AC) | C(AC) | C₀(AC) | 脂 | 油`，6 数连排，易读成 4 数并把 AC 的 C 当 C₀。先数首行列边界，用同页 7207C（C=30.5、C₀=20）回验。
7. 密排数字表勿靠 OCR 逐格（串行/漏行）：150 dpi 渲一页、只问一行几个数；按已定位行 y 裁；问到后在 `chNN.md` 落一行取值。

## 把教材某几页发给用户（截图 / 核页）

用户要「截图那几页书」= **整页原图**，不是读数用裁切图。以《机械制图》（331 页扫描件）为例：

1. **定位**：印刷页 + 8 = PDF 页（`$MDKIT_BOOKS/drawing/页眉扫描.jsonl` 逐页记 `pdf`/`printed`；印刷7→pdf15、9→17、276→284）。
2. **渲整页**：`bin/pdfsplit 全书.pdf map.json 出目录` → `bin/renderall 出目录/<一页>.pdf 该页目录 4`（scale 4 = 2381×3393，同 `$MDKIT_KB/raw/assets`）。坑：`renderall` 固定输出 `p001.png`，多页同目录互盖——**一页一目录**；`pdfsplit` 前加 `chNN-`，按 map name 取会 No such file。少量页用 `scripts/render_pdf_pages.swift`（PDFKit，按页范围）。
3. **发前核页**：`bin/ocrbox 页.png | head -3` 读页眉页码与章名，勿只信 PDF 序号。
4. **同源说清**：`md5 -q` 对比 `$MDKIT_KB/raw/assets/<book>/chNN/pNNN.png`；同一页照实说「同一张」。

## 加一本书

1. 本表加一行。
2. 建 `references/<book>/book.md`：PDF 路径、页图/OCR 源根、章节映射、页码偏移与缺页例外。
3. 走入口② `mechanical-book-deposit`，产出一章一个 `references/<book>/chNN.md` + `lib/<book>/*_chNN.py`。
4. 入口① 的 SKILL.md 不改。

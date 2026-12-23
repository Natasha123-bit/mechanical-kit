# 已进场的书

状态以 `mdkit test --book <book>` 实测为准；书专属页数/偏移/缺口见 `references/<book>/book.md`。

| 短代号 | 书 | 形态 | 现状与详情 |
|---|---|---|---|
| `design` | 《机械设计》濮良贵 第十一版（第一至四篇） | 教材/公式型 | 已验收；ch10 图上系数部分材料分图明确 `NotImplementedError`；`references/design/book.md`、`$MDKIT_BOOKS/design/章节地图.md` |
| `handbook` | 《机械设计课程设计手册》第5版（吴宗泽等） | 手册/表型三层 | 已验收；已知缺口：ch15 的 15-1/15-2 两条式未落函数（0 表 2 页）；`references/handbook/book.md`、`$MDKIT_BOOKS/handbook/`（`章节地图.md`、`沉淀进度.md`、`验收记录.md`） |
| `drawing` | 《机械制图》（丁一、钮志红，2012） | 教材/标准，图样型 | 已验收；开放项见 `$MDKIT_BOOKS/drawing/验收记录.md`；`references/drawing/book.md`、`$MDKIT_BOOKS/drawing/章节地图.md` |

## 分工

| 问题 | 归谁 |
|---|---|
| 线型、剖视/半剖、图框留边、螺纹/齿轮/轴承怎么画 | `drawing` |
| 尺寸偏差、配合、粗糙度、箱体结构尺寸 | `handbook` |
| 模数、轴径、寿命等计算 | `design` |

**几何与线型归 drawing，数字归 handbook，计算归 design。** 同源表对不上以**版本较新**的为准，冲突写 `E.json`。

## 三种形态

- `design`：一章几十条编号式，主体是**公式库**（式号即函数名 + 表值 dict + 例题断言）。
- `handbook`：编号式极少、表号上百，交 **L1 表底账 + L2 判据函数 + L3 标注**；只交表字典会被驳回。
- `drawing`：**图是主体**，交**画法函数 + 图幅层**，验收靠出图像素扫线。

## 扫描件前置链

- **无「第N章」页眉（手册类）**：整本 OCR + `mdkit handscan footer` 造伪 chmap（`book-splitting.md` §7）。
- **汉字章号页眉**：`chmap` 阿拉伯数字正则失效，用页眉解析；`book_prepare.py` 边界复核同时认「第3章」「第三章」。
- 两条链都用 `book/assemble_sources.py` 复用整本 OCR 组装章源。

# 出图循环与闸的执行口径

**何时读**：出图、改图、跑闸、返工。条数与命令参数以本文件和 `lib/drawing/charter/README.md` 现读为准。

## 零、旧结果复用门槛（先查再动手）

- 旧 SVG/PDF **只有在当前全参 `check.py` 通过、图元带 `data-role`/`data-feature`、同目录有 `features.json` 时**才能当生成器底稿；缺任一项只当版式/结构参考，不要直接改旧 SVG。
- 同类任务已有当前模板（蜗轮 `examples/worm-wheel-11-3/`、输出轴 `examples/output-shaft-kc-02/`、齿轮 `examples/gear-kc-01/`）时，沿用“单一 `calc.json` → `SemSheet` → `features.json` → 全参闸”的结构，不从旧图反向补角色。
- `lib/drawing/charter/fixtures/` 是回归测试底图（部分为旧版画法，`mutants.py` 依赖其坐标与缺口），**不是展示样板**；不要拿它当新图模板或验收口径。
- 首版直接用 `SemSheet` 的 R/G 分组并写 `data-feature`，不要先画普通 SVG 再补语义。
- 首轮跑闸前预检 8 个高频失败：基准三角贴线（G-01）、圆跳动单箭头（G-02）、剖面线分组/实体、尺寸界线越界、文字压线、字形覆盖（G-13）、表格串入（G-32）、线宽角色（G-21/22）。
- 同一轮把所有红项一起修完再重跑；不要改一项跑一次。报告分开列“不通过”和“未检查”，不把 `未检查` 当通过。

## 一、参考件怎么读

- **「既有版本」指用户成品图里的那一版，不是自己现编的**。标题栏用 `gb-gear-drawing.md` 的 152×40 四行全封闭网格；动手前拆用户图代码核行数/格宽（三行或无比例栏是错的）；图号、人名、单位按本题填完再问用户。
- **参考件/样例先读身份**：读根节点 `width/height`、`<title>`、标题栏 rect 宽高与图号，别按文件名认（同名可能是 1:1、180×56 外部参照件，而非 1:2、152×40 成品）。对不上先说明它是什么，再问换不换源。
- **范式图价值在信息分层**：同一公称直径多区段要求→分区表；重复工艺要求→技术要求条目；通用粗糙度→统一注法 (√)。脚本若还是“一参数一标注”，先改 schema（区段表→标注入口）再画。

## 二、干活节奏

- 文档待办是排序不是菜单：从第 1 项往下做，不挑便宜的；每完成一项标完成并写验证证据（数字/命令输出）再下一项。
- “更新文档”指改动仓库里的当前文档：改闸就更新 `lib/drawing/charter/README.md` 与 `CHARTER.md` 的规则/数字，并在交付说明中写清；不要维护平行汇总。
- **一次改完、一次验；轮次是唯一成本**：先一起改坐标、标注、结构、参数，再跑一次 `devloop.sh`（`lib/drawing/charter/devloop.sh` 用 `bash` 起；写成 `python3 ...devloop.sh` 必 `SyntaxError`）；它 build + check + 整页截图 + 按 `data-view` 裁局部，一次返回全部图片路径。
  - `devloop.sh` 支持 `--part` / `--features` 透传，必须自己传；不传只跑 L0~L3+common（不执行 P-01~P-05/P-11~P-13）。退出码 0 无✗ / 1 有✗ / 2 build、截图或检查器失败（有✗仍出图）。交付前最后一跑直调 `check.py` 全参；0 只代表无✗，可能带未检查。
  - 跨项目工具一律留 `lib/drawing/charter/`。
  - 循环内不跑 `mutants.py`（图与检查器没变，零信息）；不逐轮视觉复核——一轮只看 devloop 裁出的 2~4 张（视觉复核只判整体观感/版式，数字与线位不用它）；同轮多处修改合成一次执行；目标 ≤10 轮，>15 轮按 micro-fix 停手重排。
- **生成器先自测再画图**：新 `build_*.py` 先给几何函数配坐标断言（`assert abs(x-期望)<0.01`，台阶/圆心/端点各一条）再出图。
- **改图前过清单，不是事后查百科**：`part-drawing-a3.md`、`gb-gear-drawing.md` 是出图前逐条打勾的检查表；同类错第二次被指出，先怀疑没照清单过，不是缺规则。
- **同图被退两次就停手**：连续几轮只改坐标仍被否，说明结构/画法判断错（整套台阶轮廓/投影/剖切范围）。把参考件/手册图渲 PNG 与己图并排逐项对，逐条数线（母线/竖线/斜线/端面各几条）；参照必须是用户给的参考件，不是套件样例或自己上一版（同源会一起错）。

## 三、自检与验收的边界

- **自检≠验收**：交付只说“改了什么、依据哪张参考图/手册图、哪几处没做/没核”。像素采样、断言全绿、测试退出码是自检结论，不是图正确的证据；不得写“已核/已验证”。
- **闸绿边界**：L3 只判文字×线；尺寸线/界线穿过轮廓（压键槽长圆、剖面线）无判据。交付前整页目视一次，并把无判据项列入“未覆盖”。
- **回话点名跑了哪条闸**：`check.py` 全参（`--calc/--features/--fig-no/--part`）、`devloop.sh`、`--selftest` 覆盖面不同；只写“N 通过”不够。倒角长度、尺寸线穿轮廓等无判据项由目视/像素核，别混进“已核”。

## 四、闸：期望值、调用、五态与盲区

- **闸与生成器不许共用期望值**：`核查*.py` 不得含尺寸/字段字面量，或 `import model` 拿同一份数据当标准；期望值来自计算书 json / 参考件 SVG 源码 / 标准表。缺 `data-role`/`data-feature` 算不通过不是跳过；未检查与规则异常一律 exit 1；闸必须变异测试。设计口径见 `drawing-gate.md`。
- **已落地闸，别另起一套**：`lib/drawing/CHARTER.md`（由 `charter/rules.json` 生成，A/M/X）+ `build_charter.py`/`check_charter.py`/`gen_api.py`/`check_contract.py`/`identify.py`；语义层 `lib/drawing/sem.py`。
- **交付前一条命令**：`python3 lib/drawing/charter/check.py 图.svg --calc <calc.json> --fig-no <图号> --part shaft|gear`（L0~L3+common/part；`--selftest` 连 L4；`--no-browser` 跳量测；`--json` 落盘证据）。图与 calc/features 同目录时必须显式传 `--features`。单目录多图时 calc/features/print 带零件后缀（`calc_输出轴.json`、`features_输出轴.json`），否则 `check.py` 自动抓同目录 `features.json` 会拿错清单且不报错。共用目录先 `ls -la` 看 mtime，别删别人的产物。
- **入口固定 measure→L0→L1-L3，末尾单列未检查**；手动拆开时漏传 `--bounds` 会让 L3 全变未检查而汇总仍写“N 通过”。单层调试顺序：`identify.py 图.svg --write`（缺身份，改完像素回归）→ `measure.py 图.svg -o bounds.json` → `check_contract.py 图.svg`（L0 契约 8 条）→ `check_rules.py 图.svg --calc ... --fig-no ... --bounds bounds.json`（`--part shaft|gear` 加载 common/part；`--json 门禁/check.json` 落盘逐条证据与 sha256）→ `mutants.py`（只改检查器时跑）。五态/退出码见 `charter/README.md`；字段见 `charter/calc.schema.md`（`键`含 `t1`/`槽长`、`材料45`、`派生`；字段对不上=未检查）与 `charter/features.schema.md`。
- **`mutants.py` 四结果分开看**：抓到 / 漏抓 / 跳过(环境：缺 fontTools 等，G-13 未检查，不算漏抓也不算通过) / 注入未生效（改完图没变，用例坏）。缺 Chromium 提示 `CHROME=<可执行文件>` 并 exit 2，别当检查器盲区。旧图缺 role/name 先 `identify.py --write` 并像素回归；加条款改 `rules.json` 重生成，不手改 CHARTER.md；不写第二个 `核查*.py`。接口以 `charter/api.md`（反射生成）为准。
- **条款映射与夹具**：规则第三参数条款号必须在 `rules.json` 存在且状态 A；`check_charter.py` import 规则表校验（不存在/非 A/重复→exit 1），改规则挂条款要同步标 A 再生成 CHARTER.md。L4 底图与计算书在 `charter/fixtures/`，不要把 `mutants.py` 常量指向项目目录；夹具缺失 exit 2 并列出。`check.py` 退出码：0 无✗ / 1 有✗ / 2 检查器或输入异常（坏 `--calc`/`--features` 也 2）。汇总按「L0 n + L1~L3 n + common/part n（合计 n）」分列。条数/A 覆盖数/注入数一律现读 `check_charter.py`/`mutants.py`。写/改规则前先读 `drawing-gate.md` 的配对判据、几何层、身份补齐、碰撞层、变换层、字形覆盖、视图归属各节（name 覆盖率不足时按 name 分组会落空；读数取箭头尖间距；缺角色新增角色）。
- **闸只查已画图元对不对，查不了“该画没画”**：L0~L3 以已有图元为前提，漏画不响。补法 L2-10 + 生成器 `features.json`：按共线段并集覆盖 ≥95%（允许 0.3mm 接缝），不足报最大缺口位置与长度。①清单由几何模型算出（`X[]/R[]` 现算），不许从 SVG 反推；②坐标与 SVG 同套（y 向下），内部 y 向上导出 `fy=H-y`；③无清单判未检查。它挡“想到但画漏”，挡不了“不知道要画”，后者靠画法规则。
- **规则只罚缝隙会奖励缩短几何**：修“缝隙”类红前先确认线本来该画多长（GB/参考件）；能写覆盖类判据（该盖的都盖了）就别用“别留缝”。
- **闸红先分图错还是契约缺口**：图上标计算书未登记尺寸即红，例如齿轮键槽宽 `14 JS9` 出自 `键.*.b`，旧 P-13 线性集只收 `输入.几何.b`/`结构.hub_l`/`结构.web_t` 时会误报——契约缺口，图是对的。现 P-13 已收 `键.*.b`；再遇“尺寸合法但不在契约集合”红，先写来源再决定改规则或登记缺口，不改图迁就；未检查逐条列出。
- **同类错第二次出现就沉进 charter，不在项目重写第二层检查器**：通用能力进 `charter/common/*`（字体、线宽、GB/T 1182 基准与跳动符号、表格压线），零件相关进 `charter/part/*`（齿部三线、轴肩画满、键槽长圆、基准三角方向）；不把直径/零件名写死进项目脚本。

## 五、查库接口用反射

- 查库接口用 `hasattr`/`inspect.signature` 或 `charter/api.md`，不 grep 名字：`_prim.py` 按中文名重导出（`线=gbdraw.L` 等），`grep "^def \|^[A-Z_]* ="` 抓不到赋值别名，会误判库无此函数或接口表是假的。

# 程序化出图管线（参数 → SVG → 校验 → PDF/PNG）

## 一、参数 schema（一次定死）

```
geometry     m, z, alpha, x, d, d_a, d_f, b, structure, bore_d,
             keyway{width,t2,length}, hub{}, web{}, chamfer, fillet
annotation   dims{每项 tol/tol_upper/tol_lower/reference/datum}, roughness{部位→Ra}, gdt[{symbol,value,datum}]
tables       grade, param_table[{name,sym,from,fmt}], title_block{}, tech_req[]
sheet        size, scale, views{}, margins, line_widths{}, hatch{}, fonts{}, layout{锚点}
```

- 坐标：所有点 = 版面锚点 + 零件尺寸 × s；算式后注释 `# 算：…`；仅 `sheet.layout` 六七个锚点（主视图左端面、端面图圆心、参数表、标题栏、技术要求、投影法符号）可写死。
- 端面图圆心 `lcx = max(anchors.left_cx, x1 + 10 + r_a)`。

## 二、三段式

`render(params) -> svg 字符串`；`check(svg, params) -> 问题清单`，每条 `[项号 项名] 测量值 vs 期望值（或算式）`。

11 项：

① 第一角画法（视图方位/高平齐/投影符号）
② 三线画法（齿顶/分度/齿根线宽线型、剖面线规则）
③ 尺寸完整/不重复/不封闭/箭头规范/**尺寸界线越过尺寸线 ≥2 mm**（每条尺寸线数穿过的细线，不足 2 条报）
④ 参数表+标题栏+技术要求齐全且一致（参数表上/右边线=内框坐标 ±0.1 mm、无“参数表”字样；标题栏逐格比对）
⑤ 粗糙度/公差位置规范
⑥ 标注数值与输入参数逐项比对
⑦ **开放折线不得闭合**（弧类用 `polyline`；`polygon` 两端多一条水平弦，齿区不许横贯轮缘的线段）
⑧ **文字不压格线/不越格**（含外框 `rect` 四边）
⑨ **字体合格**（`<style>` 无 PingFang/Heiti/sans-serif）
⑩ **图形不侵入标题栏**（bbox 相交且中心不在其中；排除图框 rect 与标题栏自身）
⑪ **剖切面后每个空腔四边闭合**：内孔腔+腹板两孔腔+轮缘内径与轮毂外径间凹腔（上下各一）=**2 孔腔+4 凹腔**；按要素坐标逐边断言，**不能以“端点接上”代闭合**（端点接别线时缺回路边，L2-01 等全绿仍漏）；按共线线段并集覆盖，不要求单段对齐（轮廓真实分段，竖线在孔口/凹腔处断 2~3 段）；配删边注入确认只有它会红。

## 三、校验三层

1. `check` 0 问题。
2. **反向测试**（约 20 项）：改齿根半径、齿顶线改细、剖面线间距乱/挪进齿区、删箭头、尺寸线挪进图形、尺寸重复、尺寸链封闭、表值/粗糙度值/形位公差值改错、引线脱离表面、基准字母改错、参数自相矛盾。
   - 注入用 `tag_of`/`set_attr`/`set_text`/`drop`+正则按 id 改属性，不 replace 整串 `<circle ...>`；改 `y1` 连 `y2` 平移，否则 45° 线变非 45°。
   - 新检查当场配注入（删孔口竖线、尺寸线平移 3mm、参数表下移 2mm、插表名、中心线拉进标题栏）；“未捕获”先疑注入没生效。
   - 换题时字符串目标易失灵（`f"φ{P['da']:.3f} h11"` vs `:g`）：期望串与注入目标同从 P 现场格式化、共用表达式（`DIMS={...}`）。
3. **扫像素**（PDF→PNG 按 mm）：
   - 线位：齿顶/分度/齿根/孔壁/轴线/端面/三圆/键槽壁/顶边，偏差 ≤0.5 mm；
   - 墨量：剖切区 ≈ 线宽÷间距（0.18/2.6≈6.9%）、齿区=孔内=图框外=0；
   - 取样：探测列不压中心线；墨量带避开线 ±0.4 mm；窄区取槽内偏离中心线 0.6×半宽；“应为空”边距 >粗线半宽+抗锯齿（粗 0.7→≥0.8，非 0.45）；直线度探针不顶相邻线（腹板面 76.8/83.2→取 77.4~82.6）；
   - 探针口径按真实几何：轮毂端面只在轴孔→轮毂外圆间；文字唯一性排除参数表/标题栏；内框越界排除图框；两线粘连先做像素剖面（1:2.5 下 0.37 mm 弧间距 <笔宽，看竖直灰阶黑带 0.15 还是 0.5 mm）。

## 三½、几何检查坑

- 标签用 `e.tag.split("}")[-1]=="line"`，非 `tag.endswith("line")`（会选中 `<polyline>`）；`text`/`rect` 同。
- emit 坐标已是 SVG（y 向下），不再 `210−y`。
- 框参数顺序 `(x0,x1,y0,y1)`，别按 bbox `(x0,y0,x1,y1)` 传。
- 文字压格线集合含 `rect` 四边；反测注入“单位栏文字压底框线”。
- “不侵入标题栏”排除图框与标题栏自身；判定=中心不在框内+bbox 相交。
- 剖面线识别会吃 45° 引线：候选（`thin`+45°±2°/135°±2°+长 0.6~14 mm）挡不住；引线/符号带 id 前缀（`ra_`、`hub_`、`dim_`、`lead_`），剖面线候选按前缀排除；剖面线本身不带 id。

## 字体落地

- `STFangsong`/`华文仿宋` 解析不到，静默回退 `serif`→STSongti（宋体，缩略图难辨）。
- 复制 `STFANGSO.ttf` 到项目 `fonts/`（跟图走，不动系统）。
- `<style>`：`.txt{font-family:'FangSong','STFangsong','GBFang',serif}`；`FangSong` 是真名，Chrome 认；`@font-face{font-family:'GBFang';src:url('fonts/STFANGSO.ttf')}` 兜底，但 headless 可能不采纳（PDF 仍 STSongti），故 `FangSong` 必须第一。
- `@font-face` 不能省（G-11 无则警示；G-13 字形覆盖判未检查）；字体不复制 15MB：图纸目录 `ln -sfn <字体目录>/fonts fonts`（Chrome 认符号链接）。
- 打印页**内联 SVG 进 HTML**（切 `<?xml?>`、从 `<svg` 插入），文档级再写 `svg text{font-family:'GBFang','STFangsong',serif}`；`<img src=x.svg>` 拒绝外部资源，字体仍 fallback。
- 验收读 PDF run 字体名：`scripts/pdf_fonts.swift <pdf>` 逐 run `字体名: 文本`，全篇只应 `FangSong`；出现 `STSongti` 即回退。缺一字整段掉宋体（如 `z₂` U+2082 仿宋无），下标换 ASCII `z2`，不换字体。无脚本筛 `re.findall(rb'/BaseFont\s*/([A-Za-z0-9+#-]+)', open(pdf,'rb').read())`，只该见 `FangSong`，见 `STSongti` 即 `FangSong` 未排第一。

## 文字碰撞（实际墨迹 + 线宽胶囊）

- 墨迹测量：`scripts/inkbox.py 图.svg`（同字体字号 rotate 搬探针页、Chromium 渲染、逐行量包围盒→`inkbox.json`，默认 15.1 px/mm）；按文字 id 查偏移加锚点；旋转已烘进探针，端上不再算旋转矩阵（否则转两遍）。
- 线段按线宽膨胀胶囊：`净距=矩形↔线段最近距离−线半宽`（粗 0.5→0.25、细/点画 0.25→0.125、尺寸 0.2→0.10、剖面 0.18→0.09），报全图最小+“字×图元”。
- 换判据后注入静默失效：基线压线≠墨迹压线；注入落点按新模型算（墨迹横跨粗母线），改完先看离最近线多远；反测“漏检”先筛用例落点是否真在失败条件内。
- `inkbox.py` 在 `selfcheck` 前跑，与 `inkbox.json` 一起进版本绑定表。

## 四、自证式校验是坑

参数表/技术要求值不许在 tables 另存（表对表永远过）。表行只存 `{"name":"模数","sym":"m","from":"geometry.m","fmt":"n"}`；渲染按 `_resolve(p,"geometry.m")` 现场解析；check 拿渲染文字 vs 参数逐格比。技术要求圆角/倒角/精度等级写 `{fillet}`/`{chamfer}`/`{grade}` 占位符再代入。

## 五、SVG → PDF/PNG

- 剖面线不用 `<pattern>`（Chrome 打印不落地、整块白）；按 spacing 逐条 45° 线，`c=x+y` 全局网格 `c=k·spacing·√2` 保相位一致、可验间距；`clipPath` 仅兜底。
- 转 PDF：HTML 包一层，`@page{size:297mm 210mm;margin:0}`+`img{width:297mm;height:210mm}`；`chrome --headless=new --no-pdf-header-footer --print-to-pdf=out.pdf wrap.html`。无 Chrome 用 Playwright `Google Chrome for Testing` + `--headless --disable-gpu --no-pdf-header-footer --print-to-pdf=<out>.pdf --allow-file-access-from-files _print.html`。
- MediaBox：A4 841.9×595.0 pt/1 页；A3 1191.12×841.92 pt（420.2×297.0）——Chrome 向上取整，页框大 0.2 mm≠比例错；1:1 要量幅面线/内框通长线（比例 0.99993）。
- 字体子集 Chrome 自动做（`XXXXXX+FangSong`+`/FontFile2`）；不必先装 fontTools/pyftsubset，`grep -a FontFile2` 核即可。
- `print.html` 不算交付：最后一环导出 PDF+回读核（页数/MediaBox/字体内嵌/栅格化一页）+哈希。
- 快速看 SVG：`qlmanage -t -s 1600 -o <dir> fig.svg`（1600×1600 方图、内容靠上）；映射从图量暗行/暗列（`np.where(np.array(im.convert("L"))<128)`）认轴线/图框边反算 px/mm 与偏移。
- headless 视口按 CSS px：`mm×96/25.4`（A3 1587×1122；`--force-device-scale-factor=2` 再×2）；高度比图幅高一截（A3 1588×1400），否则底部 20 多 mm 被切；`--window-size` 是画布非画幅（1680×1188 里 A3 只占 1587×1122，拿 1680/420=4 整体偏 5.8%）；`px_per_mm` 由图面已知要素反算（幅面线/内框横线 y=5/292 或列），误差 >0.3% 重截，或写死 `96/25.4=3.7795`；裁局部用同一 k。
- 别目测数线：打印 `<polygon points=…>` 逐点（x、y、相对轴线 dy）；只判一类元素就只渲该类（`re.sub` 留 `<polygon class="thick">`+`<style>`）；视觉复核只判整体观感（裁块 500~1100 px，整页大图超时；只看压字/重叠/缺行，几何以像素扫描为准）。

## 附：标注布局

- 端视图外圈到图框留 ~50 mm 右栏放公差框与孔组，引线不穿视图；**直径不放此栏**（圆周水平拉右栏不合规）；同轴多直径在主视图左侧嵌套（内小外大），端视图只留基准框与孔组引线。
- 角度由目标高度反算：`θ=asin((y_lab−SY)/r)`，引线到半径处水平，外推 `1.1r` 再水平到固定 `x_col`；多组 y 拉开 9~12 mm；先选角度必交叉。
- 窄槽外置箭头：6 mm 宽槽（`16 JS9`）尺寸线延到槽外、箭头由外向内，文字在延长线端部。
- 带公差深度用 45° 引线：主值+上偏差+下偏差三行叠排，行距 ≥2.5 mm（字号 2.0；1.2 mm 糊）。
- 两圆跳动分开引：端面圆跳动引端面环带（φ250~φ302.4）、齿顶圆径向引外圆，源点角差 ≥25°，公差框上下排。
- 配合直径 `φ250 H7/r6`（同尺寸并列孔轴公差带），基准字母挂尺寸线，不另拉引线到孔壁。

## 六、出图顺序（build.sh）

1 render+check → 2 PDF → 3 PDF 逐页 PNG → 4 扫像素。任一步失败不进下一步；四步全过再给人看。

### 换题

- 像素脚本 `import gear_draw as G` 取几何（`MX/MY/SX/X_L/R_TIP/R_BORE/KW/Y_KEY`），不手抄；取样框跟导出量算（`X_L+1~X_R-1`、`Y_BORE+1~Y_ROOT-1`），只留阈值/判定。
- 小半径孔（φ26 在 1:2 下 r=6.5）开键槽缺弧仅 `2·asin(KW/r)≈36°`，像素判不准；取 `side_bore` 折线点集算角度：最大角隙≈36°、平分角 270°±8°。像素管线位/墨量，拓扑（断开/开口/封闭）交 SVG。

### devloop

```bash
./devloop.sh build_gear.py --svg 齿轮零件图.svg --calc calc.json --fig-no CS1-01
./devloop.sh --no-build --svg 齿轮零件图.svg
```

- 产物在图目录 `预览/`：`整页.png`+`局部_main.png`/`局部_end.png`/`局部_title.png`…；一次拿全部路径，配一次视觉复核 看 2~4 张。
- 裁剪只认 `data-view`，无则只出整页并提示补；不按 bbox 聚类猜视图（ID-02）。`--pad` 默认 3 mm，`--max` 默认 5。
- 坑：`measure.py` bbox 屏幕坐标（y 向下），直接乘 `px_per_mm`，不再 `H−y`；放大封顶 `min(短边达标, 长边≤2000px, 3×)`；截图 URL 分绝对/相对（`file://$PWD/$SVG` 绝对路径拼坏，Chromium 截出 ERR_FILE_NOT_FOUND 仍写 PNG），第一次看整页缩略图/字节数。
- 生成器无 role/view：先 `identify.py 图.svg --write`；要自动分视图须生成器打 `data-view`。

### shell/依赖

- `$VAR` 后紧跟中文标点写 `${VAR}`（`set -u` 下全角字节吞进变量名报 unbound）。
- 新生成器不依赖 svgwrite；仅维护 `draw/gear_pipeline/` 等历史 svgwrite 生成器时，系统 Python 缺包可用 `uv run --with svgwrite --quiet python3`，`devloop.sh` 已按需切换。

## 七、预览版本绑定

- 同一轮出四件套：SVG→预览 PNG→PDF→自检日志；交付给字节数+sha256 前 16 位+mtime。
- 用户说“还是没改”先判版本：从截图认两锚点反算 `px=x0_px+(x_mm−x0_mm)·kx`、`py=y0_px+(y0_mm−y_mm)·ky`，当前渲染同区域裁 A/B 并排；在用户截图应有线那列扫暗像素。
- 不得用“我确认已经画上了”代替版本核对。

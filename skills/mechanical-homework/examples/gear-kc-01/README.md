# 大齿轮零件图示例（KC-01，腹板式）

这是当前版本生成的齿轮类参考结果，不是待修遗留稿。用于新齿轮图时先复制其“`calc.json` → `SemSheet` 语义 → `features.json` → 全参 `check.py`”的结构，再改参数、结构与版面锚点。旧 `lib/drawing/charter/fixtures/齿轮零件图.svg` 保持不动（回归底图，不作展示样板）。

## 文件

- `大齿轮零件图.svg` / `.pdf`：A3 横放 1:2，腹板式（m=3、z=100、d_a=306、b=72）；PDF 1 页（1191.12×841.92 pt），字体内嵌仅 `FangSong`。
- `gear-kc-01_build_drawing.py`：参数化生成器。`calc.json` 是唯一数值源；输出 SVG、`features.json`；圆角为真实圆弧、图元带唯一 `id` 与语义属性。
- `calc.json`：几何、结构、精度、键与材料，独立于生成器。
- `features.json`：主视图孔壁/轮缘/腹板/端面等 33 条轮廓要素，由几何模型现算，不从 SVG 反推。
- `图纸检查记录.txt`：带本机仿宋字体时跑全参闸的原始记录。

## 验收结果

- 带仿宋字体（`fonts/STFANGSO.ttf`）：**47 通过 / 0 不通过 / 0 警示 / 0 未检查 / 3 不适用**（合计 50）。
- 无本地字体：**46 通过 / 0 不通过 / 0 警示 / 1 未检查（G-13）/ 3 不适用**。
- 不适用项由 `--part gear` 显式判定（不伪造数据、不计入通过或未检查）：
  - `L1-06`：齿轮全剖+端视图无移出断面的剖切字母；
  - `L1-11`：齿轮无移出断面键槽开口方向判据；
  - `L2-14`：L2-14 按轴段表判轴肩，齿轮无段表。

## 数据与结构

- 数据源：设计说明书 §4.1.3 表7（几何）、§4.1.5（结构：腹板式、D1=80、C=21.6、δ0=8、r=5）、§6 段表（齿轮段 φ50×72）、§8（键 14×9、t2=3.8 → 毂槽深 53.8）。
- 结构：腹板式，m=3、z=100、α=20°、d=300、d_a=306、d_f=292.5、b=72；轴孔 φ50 H7、键槽 14 JS9、轮毂外径 φ80、轮缘内径 φ276.5、腹板厚 21.6、轮缘厚 8、R5。
- 标题栏制图/单位取 `mdkit` 配置（`MDKIT_DESIGNER` / `MDKIT_ORG`，默认 `示例` / `示例单位`）；仓库不保存个人身份信息。

## 字体说明

- SVG `<style>` 含 `@font-face{font-family:'GBFang';src:url('fonts/STFANGSO.ttf') format('truetype');}`，文字栈为 `'FangSong','STFangsong','GBFang','华文仿宋',serif`。
- 字体文件 `STFANGSO.ttf` 不随仓库分发；本机验证时可在本目录临时建立 `fonts/` 链接，验证后删除，不要提交字体。
- STFANGSO 无下标 `₁`（U+2081）字形，参数表 `z₁` 按既有规程改为 ASCII `z1`，不保留系统字体回退。

## 复现

```bash
cd skills/mechanical-homework/examples/gear-kc-01
python3 gear-kc-01_build_drawing.py
python3 ../../../../lib/drawing/charter/check.py 大齿轮零件图.svg \
  --calc calc.json --features features.json --fig-no KC-01 --part gear
```

检查器契约：P-13 线性集纳入 `键.*.b`（键宽）；P-12 支持 `bore.*`/`hole.*` 孔特征前缀；C8 碎线判据只针对轮廓类角色。旧齿轮 fixture 的 `齿轮_calc.json` 含 `键.齿轮毂.b=8` 但旧底图未标键宽，fixture 闸因此有 1 条已知 P-13 警示；不改 fixture 底图。

字体缺失时 `G-13` 显示“未检查”，其余规则照常；`图纸检查记录.txt` 是带字体环境下的原始记录。

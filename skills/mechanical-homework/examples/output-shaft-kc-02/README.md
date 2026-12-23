# 输出轴零件图示例（KC-02，六段阶梯轴）

这是当前版本生成的轴类参考结果，不是待修遗留稿。用于新轴图时先复制其“`calc.json` → `SemSheet` 语义 → `features.json` → 全参 `check.py`”的结构，再改段表、键与版面锚点。

## 文件

- `输出轴零件图.svg` / `.pdf`：A3 横放 1:1，当前交付闸全参通过（52 通过 / 0 不通过 / 0 警示 / 0 未检查）。
- `kc-02_build_drawing.py`：参数化生成器。`calc.json` 是唯一数值源；输出 SVG、`features.json` 与打印页。
- `calc.json`：派生尺寸、键、φ45 分区表、精度与材料，独立于生成器。
- `features.json`：轮廓要素清单，由几何模型现算，不从 SVG 反推。
- `图纸检查记录.txt`：带本机仿宋字体时跑全参闸的原始记录。

## 数据与结构

- 数据源：课程设计说明书 §6.3 表9（低速轴）、§8 表11（键）、GB/T 1095 / 1096。
- 图上 6 段：Ⅰ 联轴器 100、Ⅱ φ45 合并段 90.5（密封/右轴承/套筒，按轴向范围进分区表）、Ⅲ 齿轮段 72、Ⅳ 定位轴肩 17.5、Ⅴ 左轴承 19、Ⅵ 轴端 6；总长 305。
- 键：Ⅰ 12×8×80、Ⅲ 14×9×63；两处移出断面 A—A / B—B。
- 标题栏制图/单位取 `mdkit` 配置（`MDKIT_DESIGNER` / `MDKIT_ORG`，默认 `示例` / `示例单位`）；仓库不保存个人身份信息。

## 复现

```bash
cd skills/mechanical-homework/examples/output-shaft-kc-02
python3 kc-02_build_drawing.py
python3 ../../../../lib/drawing/charter/check.py 输出轴零件图.svg \
  --calc calc.json --features features.json --fig-no KC-02 --part shaft
```

旧版轴图只有在当前全参 `check.py` 通过、且带 `data-role`/`data-feature`/`features.json` 时才能当底稿；否则仅作版式参考，用 `SemSheet` 重建。`lib/drawing/charter/fixtures/` 是回归底图，不是展示样板。

字体文件 `STFANGSO.ttf` 不随仓库分发。若本机 `fonts/` 下没有该字体，G-13 字形覆盖会显示“未检查”（51 通过 / 0 不通过 / 0 警示 / 1 未检查），其余规则照常；`图纸检查记录.txt` 是带字体环境下的原始记录。

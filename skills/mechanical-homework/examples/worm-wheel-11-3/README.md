# 蜗轮零件图示例（教材 11-3，齿圈式）

这是当前版本生成的参考结果，不是待修遗留稿。用于新图时先复制其“参数源 → SemSheet 语义 → features/calc → 全参检查”的结构，再改几何与标注。

## 文件

- `11-3_蜗轮零件图.svg` / `.pdf`：A4 横放 1:2.5，当前交付闸（`--part gear`）通过：带字体 42 通过 / 0 不通过 / 1 警示 / 4 未检查 / 3 不适用，无本地字体 41 通过 / 0 不通过 / 1 警示 / 5 未检查 / 3 不适用。
- `11-3_build_drawing.py`：参数化生成器，`calc.json` 是唯一数值源，输出 SVG 与 `features.json`。
- `11-3_compute.py`：调用 `lib/design/worm_ch11.py` 计算并写 `calc.json`。
- `calc.json` / `features.json`：结构尺寸与要素清单。
- `11-3_蜗杆传动计算书.md`、`11-3_图纸检查记录.txt`：计算与验收证据。

## 复现

```bash
cd skills/mechanical-homework/examples/worm-wheel-11-3
python3 11-3_compute.py
python3 11-3_build_drawing.py
python3 ../../../../lib/drawing/charter/check.py 11-3_蜗轮零件图.svg \
  --calc calc.json --features features.json --fig-no 11-3-02 --part gear
```

旧版结果只有在当前全参 `check.py` 通过、且带 `data-role`/`data-feature`/`features.json` 时才能当底稿；否则仅作版式参考，用 `SemSheet` 重建。

字体文件 `STFANGSO.ttf` 不随仓库分发。若本机 `fonts/` 下没有该字体，G-13 字形覆盖会显示“未检查”，其余规则照常；`11-3_图纸检查记录.txt` 是引入“不适用”第五状态前在带字体环境下的原始记录（当时将 3 条齿轮不适用规则归入未检查，合计 42 通过 / 0 不通过 / 1 警示 / 7 未检查）。

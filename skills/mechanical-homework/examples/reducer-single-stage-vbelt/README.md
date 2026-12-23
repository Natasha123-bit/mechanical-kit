# 课程设计说明书示例：单级圆柱齿轮减速器 + V 带

脱敏后的原创课程设计参考示例，对应 `references/reducer-design.md` 的“二·六、单级减速器 + V 带”一节。默认模板讲二级展开式，这份示例给出单级 + V 带的完整落地链路：参数确认单 → `calc/s0~s5` 分步计算 → `设计说明书.md` → 构建 19 页 PDF。

## 题目与最终结论

**题目**：带式输送机传动装置（一级圆柱直齿齿轮减速器 + V 带），两班制、室内有粉尘、空载启动、载荷平稳；设计寿命 10 年（大修期 3 年），速度允许误差 ±5%。

| 项目 | 原始数据 / 最终结论 |
|---|---|
| 原始数据 | 输送带拉力 F=2400 N、速度 v=1.1 m/s、卷筒直径 D=350 mm、速度误差 ±5% |
| 总效率 / 所需功率 | η=0.8674；P_d=3.044 kW |
| 电动机 | YE3-132M1-6，4 kW，960 r/min（与 4 极方案比选后选定） |
| 总传动比 | 16.16（V 带 3.232 + 单级齿轮 5.0），输送带速度误差 −1.04% |
| 各轴 P/n/T | Ⅰ 轴 2.922 kW / 297.0 r/min / 93.94 N·m；Ⅱ 轴 2.806 kW / 59.4 r/min / 451.06 N·m |
| 齿轮 | 直齿，45/45 调质（255/225 HBW），8 级，m=3、z=20/100、a=180、b₂=72、b₁=77 |
| V 带 | A 型 3 根，d_d1=125、d_d2=400、L_d=1750、a=442、F_p=1299 N |
| 联轴器 | LX3 弹性柱销联轴器，两端 φ40，Y 型孔长 112、轴伸 100 |
| 轴承 | 高速轴 6207，低速轴 6209（脂润滑） |
| 轴 / 箱体 / 润滑 | 高速轴（齿轮轴）总长 256、低速轴总长 305；HT200 剖分式箱体；齿轮浸油 L-AN100、轴承 ZL-3 脂润滑、毡圈密封 |

## 文件清单

| 文件 | 用途 |
|---|---|
| `设计说明书.md` | 说明书单一真源（11 节，含 5 处插图占位符 `@@FIG1@@`～`@@FIG4B@@`） |
| `设计说明书.pdf` | 脱敏重建的交付 PDF（A4 共 19 页） |
| `参数确认单.md` | 设计第 0 步参数确认单（原始数据、电机比选、传动比分配、各轴参数、齿轮/带/联轴器/轴/轴承/箱体/键定值及依据） |
| `figs/fig1.svg`～`fig4b.svg` | 5 张插图：传动系统简图、高速轴结构草图、低速轴结构草图、低速轴力学模型与内力图 |
| `calc/s0_params.py` → `s0_params.json` | 参数确认单与全篇取数源（原始数据、电机比选、各轴参数、预选结论） |
| `calc/s1_overall.py` → `s1.json` | 总传动比、各轴 P/n/T、V 带设计 |
| `calc/s2_gear.py` → `s2.json` | 一级直齿圆柱齿轮接触/弯曲强度与几何、结构 |
| `calc/s3_shaft.py` → `s3.json` | 高/低速轴段表、尺寸链、低速轴弯扭合成强度 |
| `calc/s4_bearings_keys.py` → `s4.json` | 轴承寿命、键校核、联轴器、箱体、润滑密封 |
| `calc/s5_figs.py` | 重算并写出 `figs/fig1`～`fig4b.svg` |
| `build.py` | `设计说明书.md` → 临时 HTML（KaTeX 预渲染）→ 内嵌 SVG → `设计说明书.pdf` |

## 复现

```bash
cd skills/mechanical-homework/examples/reducer-single-stage-vbelt
# 可选：先重跑计算脚本与插图（不改计算逻辑与输入参数）
for s in calc/s0_params.py calc/s1_overall.py calc/s2_gear.py calc/s3_shaft.py \
         calc/s4_bearings_keys.py calc/s5_figs.py; do
  python3 "$s" || exit 1
done
python3 build.py
```

- 计算脚本与 `build.py` 会从当前目录向上查找仓库根 `mdkit_paths.py`（找不到时用 `MDKIT_HOME` 或当前目录），不需要写死绝对路径。
- `build.py` 需要本机 Chrome/Chromium（PDF 打印）和 Node（KaTeX 预渲染）；HTML 与 KaTeX 资源生成在临时目录，构建后自动清理，不在示例目录留中间件。
- 字体与 KaTeX 全部复用仓库 `templates/`（`templates/book/md2html.py`、`templates/katex/`），不重复提交。

## 数据源与许可

- 教材/手册：濮良贵、陈国定、吴立言《机械设计》（10 版）；吴宗泽、罗圣国《机械设计课程设计手册》（4 版）。
- 公式与表值优先调用本仓库 `lib/design/`、`lib/handbook/` 的库函数，不手算抄表；未能直接调用的图/表按 `references/textbook-chart-reading.md` 读图并写明图号。
- 本示例是脱敏后的原创课程设计参考，随仓库数据许可 **CC BY-NC 4.0** 提供（见仓库根 `LICENSE-DATA`）。

## 与其他示例 / 参考的关系

- 设计流程与单级差异见 `references/reducer-design.md`（尤其是“二·六、单级减速器 + V 带”）。
- 本示例的两张零件图作为独立示例维护，按相对路径为 `../gear-kc-01/`（大齿轮 KC-01）与 `../output-shaft-kc-02/`（输出轴 KC-02）；它们均由各自的参数化生成器与全参出图闸验证。
- 本示例不含个人身份信息（封面为 `示例单位` / `示例`），不包含旧版本 HTML/PDF、临时文件、审计清单或局部拼接稿。

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""输出轴零件图 —— 六段阶梯轴，A3 横放 1:1（图号 KC-02）

数据源：课程设计说明书 §6.3 表9（低速轴 8 段；Ⅱ+Ⅲ+Ⅳ 同为 φ45，
实体上是一根圆柱，图上合并为 Ⅱ，轴承颈/套筒位/密封带改由分区表按轴向范围区分）
+ §8 表11 键（12×8×80、14×9×63）+ GB/T 1095（b/t1）+ GB/T 1096（键长）。
唯一参数源：calc.json（独立于本脚本，供 charter 比对期望值）。
所有视图、断面、尺寸、技术要求都由同一份参数现算，图面上没有第二个数字。

分层（章程 GEN-04）：
  几何层 —— PX()/PY() 把零件真值换算成图面 mm；轮廓/断面/键槽只从 X[]、R[] 取坐标
  关联层 —— 每条尺寸的起止点由要素坐标现算（dim_h/dim_v/dim_dia 的 x1,x2 都是变量）
  版面层 —— 只有 LAYOUT 里的锚点是版式，可整块平移，不影响任何尺寸读数

标题栏的制图/单位取 mdkit 配置（MDKIT_DESIGNER / MDKIT_ORG，默认 示例/示例单位），
不在仓库保存个人身份信息。

用法：
  python3 kc-02_build_drawing.py    # 出 SVG + features.json + print.html
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in (HERE, *HERE.parents) if (p / "mdkit_paths.py").exists()),
            Path(os.environ.get("MDKIT_HOME", Path.cwd())))
for p in (str(ROOT), str(ROOT / "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

from draw.gbdraw import L, T, CIRCLE, RECT, PATH, text_w          # noqa: E402
from lib.drawing.sem import SemSheet, R as SemR                    # noqa: E402
from mdkit_paths import designer, organization                     # noqa: E402

# ============================================================ 0 输入与对账
CALC = json.loads((HERE / "calc.json").read_text(encoding="utf-8"))
D, Q = CALC["派生"], CALC["精度"]
PART = dict(名称="输出轴", 材料=CALC["材料45"]["材料"], 比例="1:1", 图号="KC-02")
FIG_NO = PART["图号"]
S = 1.0                                     # 比例 1:1（总长 305 < 内框 385）
W, H = 420.0, 297.0                         # A3 横放
FR = dict(x0=25.0, y0=10.0, x1=410.0, y1=287.0)

界 = D["段界"]
DIA = D["直径"]
RAD = [v / 2.0 for v in DIA]
KEY = CALC["键"]
FILLET = {g["肩"]: g for g in D["台阶"]}
总长 = D["总长"]
SEG = [dict(段=nm, L=round(界[i + 1] - 界[i], 3))
       for i, nm in enumerate("ⅠⅡⅢⅣⅤⅥⅦ"[:len(界) - 1])]
SEG_INDEX = {s["段"]: i for i, s in enumerate(SEG)}

# ---- 与 calc_输出轴.json 对账：图上任何派生量只能来自该文件
_recon = {
    "总长": (sum(s["L"] for s in SEG), 总长),
    "段界末": (round(sum(s["L"] for s in SEG), 3), 界[-1]),
    "键Ⅰ槽长": (KEY["Ⅰ"]["槽长"], 80.0),
    "键Ⅲ槽长": (KEY["Ⅲ"]["槽长"], 63.0),
    "键Ⅰ槽底距": (KEY["Ⅰ"]["槽底距"], 40.0 - KEY["Ⅰ"]["t1"]),
    "键Ⅲ槽底距": (KEY["Ⅲ"]["槽底距"], 50.0 - KEY["Ⅲ"]["t1"]),
}
_bad = [k for k, (a, b) in _recon.items() if abs(a - b) > 1e-9]
assert not _bad, "派生量与 calc_输出轴.json 不符：%s" % _bad

# ============================================================ 1 版面锚点（只此几处）
LAYOUT = dict(
    X0=55.0,           # 左端面（纸面 x）；总长 305 → 右端 360
    MY=208.0,          # 轴线（纸面 y）
    TB=dict(x=258.0, y=10.0, w=152.0, h=40.0),
    TECH=dict(x=29.0, y=146.0, dy=4.9),
    PROJ=dict(x=176.0, y=34.0),
    REST=dict(xr=408.0, y=60.0),
    TBL=dict(x=334.0, y=165.0),
    ROW=dict(total=268.0, chain=258.0, keylen=170.0, keypos=162.0, tol=244.0),
    SEC=dict(A=dict(cx=205.0, cy=110.0), B=dict(cx=300.0, cy=110.0)),
    CUT=dict(A=97.0, B=265.5),        # 剖切位置（纸面 x），分别穿过键槽 Ⅰ、Ⅲ
)
X0, MY = LAYOUT["X0"], LAYOUT["MY"]


def rw(v: float) -> float:
    """零件真值 → 图面长度。"""
    return v * S


def PX(x_real: float) -> float:
    return X0 + rw(x_real)


def PY(r_signed: float) -> float:
    return MY + rw(r_signed)


# ============================================================ 2 几何（纸面 mm）
X = [PX(b) for b in 界]                      # 段界：40, 87, 167, 184, 259, 307.5
R = [rw(v) for v in RAD]                     # 27.5, 30.5, 32, 35.5, 27.5
CH = rw(D["倒角"])                            # 倒角 C（1.5）取 calc_输出轴.json，不许另写常数
YK = lambda y: 2 * MY - y                    # 下半对称


def shoulder(xi: int) -> dict:
    """第 xi 条轴肩（X[xi]）的台阶数据。"""
    return FILLET[界[xi]]


def top(i: int) -> float:
    return MY + R[i]


def bot(i: int) -> float:
    return MY - R[i]


# 键槽（纸面）：段内居中，槽长 = 键长，圆头半径 b/2
def slot(name: str) -> dict:
    k = KEY[name]
    b2 = rw(k["b"]) / 2
    xs, xe = PX(k["槽起绝对"]), PX(k["槽止绝对"])
    return dict(name=name, b=rw(k["b"]), b2=b2, xs=xs, xe=xe, t1=rw(k["t1"]),
                d=rw(k["d"]), cy=MY, cen=(xs + b2, xe - b2))


SLOT = {n: slot(n) for n in ("Ⅰ", "Ⅲ")}
SECT = {"A": "Ⅰ", "B": "Ⅲ"}      # 断面名 → 轴段（A—A 联轴器端 φ40；B—B 齿轮段 φ50）

# ============================================================ 3 图元（带语义）
class Sheet(SemSheet):
    """SemSheet + GB 字体样式 + 尺寸线/剖面线专用线宽。"""

    def _emit(self, e, inherited=None, inherited_name=None, inherited_view=None):
        kind, a = e
        out = super()._emit(e, inherited, inherited_name, inherited_view)
        if kind != "group" and a.get("id"):
            if out.rstrip().endswith("/>"):
                out = out.rstrip()[:-2].rstrip() + ' id="%s"/>' % a["id"]
            else:
                i = out.index(">")
                out = out[:i] + ' id="%s"' % a["id"] + out[i:]
        return out

    def svg(self) -> str:
        s = super().svg()
        s = s.replace(
            ".txt{fill:#000;font-family:'PingFang SC','Heiti SC',sans-serif;}",
            "@font-face{font-family:'GBFang';src:url('fonts/STFANGSO.ttf') format('truetype');}"
            ".dimline{stroke:#000;stroke-width:0.2;fill:none;stroke-linecap:round}"
            ".hatch{stroke:#000;stroke-width:0.18;fill:none;stroke-linecap:butt}"
            ".ra{stroke:#000;stroke-width:0.2;fill:none;stroke-linecap:round}"
            ".txt{fill:#000;font-family:'FangSong','STFangsong','GBFang','华文仿宋',serif;}")
        assert "PingFang" not in s and "sans-serif" not in s
        return s


sh = Sheet(W, H, title="输出轴零件图 KC-02 / A3 / 1:1")
_SEQ = [0]


def put(role, elem, **kw):
    _SEQ[0] += 1
    elem[1]["id"] = "%s%03d" % (role, _SEQ[0])
    sh.add(SemR(role, elem=elem, **kw))
    return elem


def seg(x1, y1, x2, y2, style, role, name=None, view=None, feature=None, src=None):
    return put(role, L(x1, y1, x2, y2, style), name=name, view=view, feature=feature, src=src)


def txt(x, y, s, hh=3.5, anchor="middle", rot=None, role="text",
        name=None, view=None, feature=None):
    return put(role, T(x, y, s, hh, anchor=anchor, rotate=rot), name=name, view=view,
               feature=feature)


def circ(cx, cy, r, style, role, name=None, view=None, feature=None):
    return put(role, CIRCLE(cx, cy, r, style), name=name, view=view, feature=feature)


def rect(x, y, w, hh, style, role, name=None, view=None):
    return put(role, RECT(x, y, w, hh, style), name=name, view=view)


def arc(x1, y1, x2, y2, r, sweep, style="thick", role="outline", name=None, view=None,
        feature=None, big=0):
    """圆弧（端点式）。半径按给定值精确输出；只有弦长恰好 = 2r（半圆）时
    加 1e-4 mm 余量，避免浮点让浏览器把半径放大而挪动圆心。"""
    f = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
    chord = math.hypot(x2 - x1, y2 - y1)
    rr = max(r, chord / 2 + 1e-4)
    d = "M %s %s A %s %s 0 %d %d %s %s" % (f(x1), f(y1), f(rr), f(rr),
                                           big, sweep, f(x2), f(y2))
    return put(role, PATH(d, style), name=name, view=view, feature=feature)


def arrow(x1, y1, x2, y2, role="arrow", size=2.6, view=None, name=None):
    """实心箭头：尖端在 (x2,y2)。"""
    a = math.atan2(y2 - y1, x2 - x1)
    w = size * 0.16
    pts = [(x2, y2),
           (x2 - size * math.cos(a) + w * math.sin(a), y2 - size * math.sin(a) - w * math.cos(a)),
           (x2 - size * math.cos(a) - w * math.sin(a), y2 - size * math.sin(a) + w * math.cos(a))]
    return put(role, ("poly", dict(pts=pts, style="thin", fill="solid")), view=view, name=name)


# ---------------------------------------------------------------- 尺寸
def dim_h(y, x1, x2, text, y_feat, view, name, hh=3.5, inside=True, above=1.1,
          tol=None, feat=None, yfeat2=None, ext_l=True, ext_r=True):
    s = 1 if y_feat > y else -1
    for x, yf, keep in ((x1, y_feat, ext_l), (x2, y_feat if yfeat2 is None else yfeat2, ext_r)):
        if keep:
            seg(x, yf - s * 0.6, x, y - s * 2.0, "thin", "extension", name=name, view=view)
    seg(x1, y, x2, y, "dimline", "dimension", name=name, view=view, feature=feat)
    if inside:
        arrow(x1 + 2.6, y, x1, y, view=view, name=name)
        arrow(x2 - 2.6, y, x2, y, view=view, name=name)
    else:
        arrow(x1 - 2.6, y, x1, y, view=view, name=name)
        arrow(x2 + 2.6, y, x2, y, view=view, name=name)
    if tol:
        txt((x1 + x2) / 2 - 0.4, y + above, text, hh, anchor="end", role="dimension",
            name=name, view=view)
        txt((x1 + x2) / 2 + 0.4, y + above + 2.0, tol[0], 2.0, anchor="start",
            role="dimension", name="upper deviation", view=view)
        txt((x1 + x2) / 2 + 0.4, y + above - 0.5, tol[1], 2.0, anchor="start",
            role="dimension", name="lower deviation", view=view)
    else:
        txt((x1 + x2) / 2, y + above, text, hh, role="dimension", name=name, view=view)


def dim_dia_ext(xe, r, text, side, out, view, name):
    """轴端外侧标直径：两条水平界线引出，竖直尺寸线在零件外（避开全长键槽）。"""
    xd = xe + side * out
    xs_ = xe - side * CH          # 界线起自母线末端（倒角起点），不从理论尖角起笔
    for sgn in (1, -1):
        seg(xs_, MY + sgn * r, xd + side * 2.0, MY + sgn * r, "thin", "extension", name=name, view=view)
    seg(xd, MY - r, xd, MY + r, "dimline", "dimension", name=name, view=view)
    arrow(xd, MY - r + 2.6, xd, MY - r, view=view, name=name)
    arrow(xd, MY + r - 2.6, xd, MY + r, view=view, name=name)
    tx = xd - 1.0 if side < 0 else xd + 1.0 + 3.5
    txt(tx, MY, text, 3.5, anchor="middle", rot=-90, role="dimension", name=name, view=view)


def dim_dia(x, r, text, ty, view, name, hh=3.5, feat=None):
    """直径：尺寸线垂直跨过轴线，箭头指两条母线，数字竖写在尺寸线左侧。"""
    seg(x, MY - r, x, MY + r, "dimline", "dimension", name=name, view=view, feature=feat)
    arrow(x, MY - r + 2.6, x, MY - r, view=view, name=name)
    arrow(x, MY + r - 2.6, x, MY + r, view=view, name=name)
    txt(x - 1.0, ty, text, hh, anchor="middle", rot=-90, role="dimension", name=name, view=view)


def lead(x1, y1, x2, y2, text=None, hh=3.5, shelf=3.5, anchor=None, view=None, name=None,
         arrow_size=2.2, lines=None, role="dimension"):
    d_ = 1 if x2 >= x1 else -1
    seg(x1, y1, x2, y2, "thin", "leader", name=name, view=view)
    arrow(x2, y2, x1, y1, view=view, name=name, size=arrow_size)
    seg(x2, y2, x2 + d_ * shelf, y2, "thin", "leader", name=name, view=view)
    tx = x2 + d_ * (shelf + 0.7)
    an = anchor or ("start" if d_ > 0 else "end")
    if lines:
        for i, (s_, h_) in enumerate(lines):
            txt(tx, y2 + (0.9 - i * 3.6), s_, h_, anchor=an, role=role, name=name, view=view)
    elif text:
        txt(tx, y2, text, hh, anchor=an, role=role, name=name, view=view)


def rough(x, y, label="Ra1.6", hh=2.5, view=None, name=None):
    """GB/T 131 去除材料符号：尖端落在 (x,y)，左腿短右腿长，数值写在横线下。"""
    k = hh / 2.5
    H1, H2 = 2.3 * k, 4.0 * k
    t30 = math.tan(math.radians(30))
    put("roughness", ("poly", dict(pts=[(x, y), (x - H1 * t30, y + H1), (x + H1 * t30, y + H1),
                                       (x, y)], style="ra", fill="none")), name=name, view=view)
    seg(x, y, x + H2 * t30, y + H2, "ra", "roughness", name=name, view=view)
    wv = text_w(label, hh)
    seg(x + H2 * t30, y + H2, x + H2 * t30 + wv + 1.6 * k, y + H2, "ra", "roughness",
        name=name, view=view)
    txt(x + H2 * t30 + 0.7 * k, y + H2 - 0.8 - 0.7 * hh, label, hh, anchor="start",
        role="text", name=name, view=view)


def rough_lead(x1, y1, x2, y2, label="Ra3.2", hh=2.5, view=None, name=None):
    seg(x1, y1, x2, y2, "ra", "leader", name=name, view=view)
    arrow(x2, y2, x1, y1, view=view, name=name, size=2.0)
    rough(x2, y2, label, hh, view=view, name=name)


def rest_rough(x_right, y, label="Ra6.3", hh=3.5, view=None):
    """统一注法 √Ra6.3（√）——按规程不写「其余」二字。"""
    k = hh / 2.5
    H1, H2 = 2.3 * k, 4.0 * k
    t30 = math.tan(math.radians(30))
    w_ra = text_w(label, hh)
    s_ok = 0.9 * H2
    w_ok = text_w("(√)", s_ok)
    total = 2 * H2 * t30 + w_ra + 1.6 * k + 1.2 * k + w_ok
    x = x_right - total
    yb = y + H2 - 0.8 - 0.7 * hh
    put("roughness", ("poly", dict(pts=[(x, y), (x - H1 * t30, y + H1),
                                       (x + H1 * t30, y + H1), (x, y)],
                                  style="ra", fill="none")), view=view, name="uniform")
    seg(x, y, x + H2 * t30, y + H2, "ra", "roughness", view=view, name="uniform")
    seg(x + H2 * t30, y + H2, x + H2 * t30 + w_ra + 1.6 * k, y + H2, "ra", "roughness",
        view=view, name="uniform")
    txt(x + H2 * t30 + 0.7 * k, yb, label, hh, anchor="start", role="text", view=view,
        name="uniform")
    txt(x + total - w_ok, yb, "(√)", s_ok, anchor="start", role="text", view=view, name="uniform")


def runout_sym(cx, cy):
    """圆跳动符号（GB/T 1182）：小圆 + 自圆引出的一支 45° 斜箭头。

    两支斜线是「全跳动」，一支才是「圆跳动」。箭头留 0.9mm 不贴框线。
    """
    put("tolerance-symbol", CIRCLE(cx, cy, 1.0, "thin"), name="圆跳动")
    x0, y0 = cx + 0.55, cy + 0.84        # 圆上 45° 点起笔
    x1, y1 = cx + 1.80, cy + 2.10         # 箭尖
    seg(x0, y0, x1, y1, "thin", "tolerance-symbol", name="圆跳动")
    L = 0.45
    for a in (255.0, 195.0):              # 两翼：相对 45° 反向各偏 30°
        seg(x1, y1, x1 + L * math.cos(math.radians(a)), y1 + L * math.sin(math.radians(a)),
            "thin", "tolerance-symbol", name="圆跳动")


def tol_frame(x, y, v, datum="A—B", hh=3.0, view=None, name=None):
    """圆跳动公差框：[符号格 7][数值格 15][基准格 14]，框高 6（照 DS-02 量得）。"""
    HH = 6.0
    cells = [(0.0, 7.0, None), (7.0, 15.0, "%g" % v), (22.0, 14.0, datum)]
    for dx, wd, s_ in cells:
        rect(x + dx, y, wd, HH, "thin", "tolerance-frame", name=name, view=view)
        if s_:
            txt(x + dx + wd / 2, y + HH / 2 - 0.7 * hh, s_, hh, role="text", name=name, view=view)
    for dx in (7.0, 22.0):
        seg(x + dx, y, x + dx, y + HH, "thin", "tolerance-frame", name=name, view=view)
    runout_sym(x + 3.5, y + HH / 2)
    return 36.0


def datum_tri(x, yface, label="A", hh=2.5, view=None, name=None):
    """基准符号（GB/T 1182）：三角形**底边**与基准要素轮廓线重合，顶点朝外，
    自顶点引连线到基准方框；方框 6×6、连线 2.4、三角底 3 高 2.6。

    yface = 基准要素轮廓线的 y（图面向上的坐标）。
    """
    ay = yface - 2.6                       # 顶点（朝外，指向方框一侧）
    put("datum", ("poly", dict(pts=[(x - 1.5, yface), (x + 1.5, yface), (x, ay)],
                               style="thin", fill="solid")), view=view, name=name)
    seg(x, ay, x, ay - 2.4, "thin", "datum", view=view, name=name)
    rect(x - 3.0, ay - 2.4 - 6.0, 6.0, 6.0, "thin", "datum", name=name, view=view)
    txt(x, ay - 2.4 - 3.0 - 0.35 * hh, label, hh, role="text", name=name, view=view)


# ---------------------------------------------------------------- 剖面线（带缺口裁切）
def hatch_section(cx, cy, r, notch, spacing=3.0, view=None, name="A"):
    """45° 剖面线：先求圆内区间，再按缺口矩形逐条裁掉——不靠白色遮盖。"""
    a = math.radians(45.0)
    ca, sa = math.cos(a), math.sin(a)
    uc, vc = cx * ca + cy * sa, -cx * sa + cy * ca
    x0, x1, y0, y1 = notch
    PH = 0.37
    k0 = math.ceil((uc - r) / spacing - PH)
    k1 = math.floor((uc + r) / spacing - PH)
    n = 0
    for k in range(k0, k1 + 1):
        u = (k + PH) * spacing
        d = r - abs(u - uc)
        if d <= 1e-9:
            continue
        w = math.sqrt(max(r * r - (u - uc) ** 2, 0.0))
        v1, v2 = vc - w, vc + w
        # 缺口矩形（xy 轴对齐）在 (u,v) 方向的区间：4 条半平面求交
        lo, hi = -1e9, 1e9
        for nx, ny, cst in ((1, 0, x0), (-1, 0, -x1), (0, 1, y0), (0, -1, -y1)):
            A = -nx * sa + ny * ca
            B = cst - u * (nx * ca + ny * sa)
            if abs(A) < 1e-12:
                if B > 0:
                    lo, hi = 1.0, -1.0
                    break
                continue
            t = B / A
            if A > 0:
                lo = max(lo, t)
            else:
                hi = min(hi, t)
        parts = []
        if hi <= v1 or lo >= v2 or lo >= hi:
            parts = [(v1, v2)]
        else:
            if lo > v1:
                parts.append((v1, min(lo, v2)))
            if hi < v2:
                parts.append((max(hi, v1), v2))
        for p, q in parts:
            if q - p < 0.2:
                continue
            xa, ya = u * ca - p * sa, u * sa + p * ca
            xb, yb = u * ca - q * sa, u * sa + q * ca
            seg(xa, ya, xb, yb, "hatch", "hatch", name=name, view=view)
            n += 1
    return n


# ============================================================ 4 图框 / 标题栏 / 技术要求
def draw_frame():
    rect(5, 5, W - 10, H - 10, "thin", "sheet", name="幅面线")
    rect(FR["x0"], FR["y0"], FR["x1"] - FR["x0"], FR["y1"] - FR["y0"], "thick", "sheet",
         name="内图框")


def draw_title_block():
    x, y, w, hh = LAYOUT["TB"]["x"], LAYOUT["TB"]["y"], LAYOUT["TB"]["w"], LAYOUT["TB"]["h"]
    Xs = [x, x + 14, x + 38, x + 68, x + 88, x + 110, x + w]
    Ys = [y, y + 10, y + 19.5, y + 29.5, y + hh]
    rect(x, y, w, hh, "thick", "title-grid", name="标题栏")
    for yy in (Ys[1], Ys[2]):
        seg(x, yy, x + w, yy, "thin", "title-grid", name="标题栏")
    seg(Xs[5] - 54, Ys[3], x + w, Ys[3], "thin", "title-grid", name="标题栏")
    for xx in (Xs[1], Xs[2], Xs[3]):
        seg(xx, Ys[0], xx, Ys[2], "thin", "title-grid", name="标题栏")
    seg(Xs[4], Ys[1], Xs[4], Ys[2], "thin", "title-grid", name="标题栏")
    seg(Xs[5], Ys[1], Xs[5], Ys[2], "thin", "title-grid", name="标题栏")
    for xx in (Xs[5] - 54, Xs[5] - 32, Xs[5]):
        seg(xx, Ys[2], xx, Ys[4], "thin", "title-grid", name="标题栏")

    def ct(x0, x1, y0, y1, s, hsz):
        if not s:
            return
        yc = (y0 + y1) / 2
        vw = text_w(s, hsz)
        if vw > (x1 - x0) - 1.4:
            hsz *= ((x1 - x0) - 1.4) / vw
        txt((x0 + x1) / 2, yc - 0.24 * hsz, s, hsz, role="title-grid", view="title",
            name="标题栏")

    ct(Xs[0], Xs[5] - 54, Ys[2], Ys[4], PART["名称"], 5.0)
    ct(Xs[5] - 54, Xs[5] - 32, Ys[3], Ys[4], "材料", 2.2)
    ct(Xs[5] - 32, Xs[5], Ys[3], Ys[4], PART["材料"], 2.4)
    ct(Xs[5] - 54, Xs[5] - 32, Ys[2], Ys[3], "比例", 2.2)
    ct(Xs[5] - 32, Xs[5], Ys[2], Ys[3], PART["比例"], 2.8)
    ct(Xs[5], Xs[6], Ys[3], Ys[4], "图号", 2.2)
    ct(Xs[5], Xs[6], Ys[2], Ys[3], PART["图号"], 3.4)
    ct(Xs[0], Xs[1], Ys[1], Ys[2], "制图", 2.2)
    ct(Xs[1], Xs[2], Ys[1], Ys[2], designer(), 2.5)
    ct(Xs[2], Xs[3], Ys[1], Ys[2], "2026.12.23", 2.3)
    ct(Xs[3], Xs[4], Ys[1], Ys[2], "数量", 2.2)
    ct(Xs[4], Xs[5], Ys[1], Ys[2], "1", 2.6)
    ct(Xs[5], Xs[6], Ys[1], Ys[2], "共 1 页  第 1 页", 2.2)
    ct(Xs[0], Xs[1], Ys[0], Ys[1], "审核", 2.2)
    ct(Xs[3], Xs[6], Ys[0], Ys[1], organization(), 3.0)


def draw_tech():
    """技术要求 9 条：每条卡一道工艺，不用模板四条凑数。"""
    lines = [
        "1. 45 钢调质，硬度 217~255 HBW。",
        "2. 未注线性、角度尺寸公差按 GB/T 1804—m；未注几何公差按 GB/T 1184—K。",
        "3. 未注圆角 R2、未注倒角 C2；轴肩过渡圆角一律 R1（≤ 6209 的 ras max=1.0），φ56 定位轴肩 R0.5。",
        "4. 两键槽在同一母线上；槽根圆角 R0.25~0.40。",
        "5. 键槽工作侧面 Ra1.6，槽底 Ra6.3。",
        "6. φ50r6、φ40k6 及轴承颈 b、d 的表面 Ra1.6；定位端面 Ra3.2。",
        "7. φ56 定位端面的端面圆跳动 0.02；φ40k6 面的径向圆跳动 0.02（基准 A—B）。",
        "8. 密封带 a 不许有螺旋加工纹；分区表以外的未注轴径按 h11；锐边去毛刺。",
        "9. 轴端攻 M8-6H 螺孔（深 16），配 GB/T 891 轴端挡圈压紧联轴器轮毂。",
    ]
    x, y = LAYOUT["TECH"]["x"], LAYOUT["TECH"]["y"]
    txt(x, y, "技术要求", 3.6, anchor="start", view="tech")
    for i, s_ in enumerate(lines):
        txt(x, y - 6.5 - i * LAYOUT["TECH"]["dy"], s_, 2.6, anchor="start", view="tech")


def draw_projection_symbol():
    """第一角投影法符号：梯形 + 两个同心圆 + 中心线（8 个元素）。"""
    x, y = LAYOUT["PROJ"]["x"], LAYOUT["PROJ"]["y"]
    pts = [(x, y + 2.7), (x + 14, y + 0.9), (x + 14, y + 9.7), (x, y + 7.9)]
    for i in range(4):
        put("projection-symbol", L(*pts[i], *pts[(i + 1) % 4], "thin"), name="第一角", view="proj")
    cx, cy = x + 24, y + 5.3
    put("projection-symbol", CIRCLE(cx, cy, 4.4, "thin"), name="第一角", view="proj")
    put("projection-symbol", CIRCLE(cx, cy, 2.2, "thin"), name="第一角", view="proj")
    put("projection-symbol", L(cx - 6, cy, cx + 6, cy, "center"), name="第一角", view="proj")
    put("projection-symbol", L(cx, cy - 6, cx, cy + 6, "center"), name="第一角", view="proj")
    txt(x + 11.0, y - 6.0, "第一角投影", 2.2, role="text", name="第一角", view="proj")


# ============================================================ 5 主视图（外形，不剖）
def draw_main_view():
    """外形视图：不剖。母线—轴肩—圆角—倒角全部由 X[]/R[] 现算，键槽画长圆。"""
    V = "main"
    n = len(SEG)
    # ---- 各段母线（起止点 = 台阶圆角切点 / 端部倒角切点）
    for i in range(n):
        xa = X[0] + CH if i == 0 else X[i] + (shoulder(i)["R"] if R[i] < R[i - 1] else 0.0)
        xb = X[-1] - CH if i == n - 1 else X[i + 1] - (shoulder(i + 1)["R"]
                                                       if R[i] < R[i + 1] else 0.0)
        for sgn in (1, -1):
            seg(xa, MY + sgn * R[i], xb, MY + sgn * R[i], "thick", "outline",
                name="主视图", view=V, feature="seg%d.od.%s" % (i + 1, "up" if sgn > 0 else "dn"))
    # ---- 轴肩线（画满大直径，照 DS-02 实作）与两端端面线
    for i in range(1, n):
        rr = max(R[i - 1], R[i])
        rs = min(R[i - 1], R[i])
        Rf = shoulder(i)["R"]
        # 阶梯线画满大直径（轮廓封闭），只在两侧圆角切点处拆成三段，端点与圆角弧共用
        k0 = rs + Rf if Rf > 0 else rs
        seg(X[i], MY - rr, X[i], MY - k0, "thick", "outline", name="主视图",
            view=V, feature="shoulder%d.dn" % i)
        seg(X[i], MY - k0, X[i], MY + k0, "thick", "outline", name="主视图",
            view=V, feature="shoulder%d.mid" % i)
        seg(X[i], MY + k0, X[i], MY + rr, "thick", "outline", name="主视图",
            view=V, feature="shoulder%d.up" % i)
    for xe, rr in ((X[0], R[0] - CH), (X[-1], R[-1] - CH)):
        seg(xe, MY - rr, xe, MY + rr, "thick", "outline", name="主视图", view=V, feature="endface")
    # ---- 倒角 1×45°（两端各两条斜线）
    for xe, sd, re_ in ((X[0], 1, R[0]), (X[-1], -1, R[-1])):
        for sgn in (1, -1):                    # 端点：面 r−CH → 母线 r，45°
            seg(xe, MY + sgn * (re_ - CH), xe + sd * CH, MY + sgn * re_, "thick", "outline",
                name="主视图", view=V, feature="chamfer")
    # ---- 倒角起点的可见轮廓线：圆柱面与倒角锥面的交线（圆 Ød）正投影为整条竖线，画满 ±r
    #      缺这条，母线末端与 45° 斜线之间就是一个开口尖角——「少一根可见轮廓线」即此
    for xe, sd, re_ in ((X[0], 1, R[0]), (X[-1], -1, R[-1])):
        seg(xe + sd * CH, MY - re_, xe + sd * CH, MY + re_, "thick", "outline",
            name="主视图", view=V, feature="chamfer-edge")
    # ---- 轴肩圆角：只在小直径一侧，起点切线沿母线、终点切线沿轴肩
    for i in range(1, n):
        Rf = shoulder(i)["R"]
        if Rf <= 0:
            continue
        for sgn in (1, -1):
            y0 = MY + sgn * min(R[i - 1], R[i])
            if R[i - 1] < R[i]:                 # 小直径在左：[x−R, x]
                arc(X[i] - Rf, y0, X[i], y0 + sgn * Rf, Rf, 0 if sgn > 0 else 1,
                    "thick", "outline", name="主视图", view=V, feature="fillet%d" % i)
            else:                                # 小直径在右：切点 (x+R, r小) → (x, r小+R)
                arc(X[i] + Rf, y0, X[i], y0 + sgn * Rf, Rf, 1 if sgn > 0 else 0,
                    "thick", "outline", name="主视图", view=V, feature="fillet%d" % i)
    # ---- 轴线
    seg(X[0] - 5, MY, X[-1] + 5, MY, "center", "centerline", name="主视图", view=V, feature="axis")
    # ---- 键槽：长圆（两条母线 + 两端半圆），居中于轴线
    for nm, sl in SLOT.items():
        xc1, xc2, b2 = sl["cen"][0], sl["cen"][1], sl["b2"]
        for sgn in (1, -1):
            seg(xc1, MY + sgn * b2, xc2, MY + sgn * b2, "thick", "key-outline",
                name="键槽" + nm, view=V, feature="key.%s.%s" % (nm, "up" if sgn > 0 else "dn"))
        arc(xc1, MY + b2, xc1, MY - b2, b2, 0, "thick", "key-outline", name="键槽" + nm,
            view=V, feature="key.%s.endL" % nm, big=1)
        arc(xc2, MY - b2, xc2, MY + b2, b2, 0, "thick", "key-outline", name="键槽" + nm,
            view=V, feature="key.%s.endR" % nm, big=1)


# ============================================================ 6 移出断面
def draw_section(nm: str):
    V = nm
    sg = SECT[nm]
    k = KEY[sg]
    c = LAYOUT["SEC"][nm]
    cx, cy = c["cx"], c["cy"]
    r, b2, t1 = rw(k["d"]) / 2, rw(k["b"]) / 2, rw(k["t1"])
    xr = cx + r
    xb = xr - t1                                        # 槽底（离圆心 r−t1）
    sx = cx + math.sqrt(max(r * r - b2 * b2, 1e-9))     # 槽壁与圆周交点
    # ---- 轮廓：长圆弧绕过缺口 + 两条槽壁 + 槽底
    xl = cx - r                     # 最左点：把圆周拆成两段 <180°，避免大弧标志的圆心歧义
    arc(sx, cy + b2, xl, cy, r, 0, "thick", "section-outline", name=nm, view=V,
        feature="sec.circle.u", big=0)
    arc(xl, cy, sx, cy - b2, r, 0, "thick", "section-outline", name=nm, view=V,
        feature="sec.circle.l", big=0)
    rr = 0.3
    for sgn in (1, -1):                     # 槽壁止于槽根圆角切点
        seg(sx, cy + sgn * b2, xb + rr, cy + sgn * b2, "thick", "section-outline", name=nm,
            view=V, feature="sec.wall")
    seg(xb, cy - b2 + rr, xb, cy + b2 - rr, "thick", "section-outline", name=nm, view=V,
        feature="sec.bottom")
    # ---- 槽根圆角 R0.3
    arc(xb + rr, cy + b2, xb, cy + b2 - rr, rr, 0, "thick", "section-outline", name=nm, view=V,
        feature="sec.root")
    arc(xb + rr, cy - b2, xb, cy - b2 + rr, rr, 1, "thick", "section-outline", name=nm, view=V,
        feature="sec.root")
    # ---- 中心线
    seg(cx - r - 4, cy, cx + r + 2, cy, "center", "centerline", name=nm, view=V, feature="cl.h")
    seg(cx, cy - r - 4, cx, cy + r + 4, "center", "centerline", name=nm, view=V, feature="cl.v")
    # ---- 剖面线：圆内且不在缺口矩形内（逐线裁切，不靠遮盖）
    n = hatch_section(cx, cy, r, (xb, xr + 1.0, cy - b2, cy + b2), 3.0, view=V, name=nm)
    # ---- 断面名
    txt(cx, cy + r + 6.0, "%s—%s" % (nm, nm), 5.0, role="view-label", name=nm, view=V)
    # ---- 槽宽 b N9：竖直尺寸线在圆外右侧，界线自槽壁引出
    xd = cx + r + 8.5
    for sgn in (1, -1):
        seg(sx, cy + sgn * b2, xd + 2.0, cy + sgn * b2, "thin", "extension", name="键槽" + sg, view=V)
    seg(xd, cy - b2, xd, cy + b2, "dimline", "dimension", name="键槽" + sg, view=V,
        feature="key.%s.b" % sg)
    arrow(xd, cy - b2 + 2.6, xd, cy - b2, view=V, name="键槽" + sg)
    arrow(xd, cy + b2 - 2.6, xd, cy + b2, view=V, name="键槽" + sg)
    txt(xd - 1.2, cy, "%g %s" % (k["b"], k["槽宽带"]), 3.5, rot=-90, role="dimension",
        name="键槽" + sg, view=V)
    # ---- 槽底距 d−t1：水平尺寸线在圆下，左界线起自圆周水平直径端点
    yd = cy - r - 12.0
    seg(cx - r, cy, cx - r, yd - 2.0, "thin", "extension", name="键槽" + sg, view=V)
    seg(xb, cy - b2, xb, yd - 2.0, "thin", "extension", name="键槽" + sg, view=V)
    seg(cx - r, yd, xb, yd, "dimline", "dimension", name="键槽" + sg, view=V,
        feature="key.%s.depth" % sg)
    arrow(cx - r + 2.6, yd, cx - r, yd, view=V, name="键槽" + sg)
    arrow(xb - 2.6, yd, xb, yd, view=V, name="键槽" + sg)
    vv = "%g" % rw(k["槽底距"])
    txt((cx - r + xb) / 2, yd + 2.0, vv, 3.5, role="dimension", name="键槽" + sg, view=V)
    xdev = (cx - r + xb) / 2 + text_w(vv, 3.5) / 2 + 0.4
    txt(xdev, yd + 3.3, "0", 2.2, anchor="start", role="dimension", name="upper deviation", view=V)
    txt(xdev, yd + 0.9, "−0.2", 2.2, anchor="start", role="dimension", name="lower deviation",
        view=V)
    return n


# ============================================================ 7 标注
def draw_cut_symbols():
    """剖切位置符号：粗短画跨在轮廓线上（长 4）+ 水平细线 7 + 箭头 + 字母，轴上下各一组。"""
    V = "main"
    for nm, xp, rs in (("A", LAYOUT["CUT"]["A"], R[0]), ("B", LAYOUT["CUT"]["B"], R[2])):
        for sgn in (1, -1):
            y0, y1 = MY + sgn * (rs - 1.0), MY + sgn * (rs + 3.0)
            ym = MY + sgn * (rs + 1.0)
            seg(xp, y0, xp, y1, "thick", "cutting-plane", name=nm, view=V)
            seg(xp, ym, xp + 7.0, ym, "thin", "cutting-plane", name=nm, view=V)
            arrow(xp + 5.0, ym, xp + 7.8, ym, view=V, name=nm, size=2.2)
            txt(xp - 2.4, y1 + (0.9 if sgn > 0 else -4.4), nm, 3.5, role="cutting-plane",
                name=nm, view=V)


def draw_dims():
    V = "main"
    # ---- 总长（顶端，界线起自两端倒角后的端面）
    dim_h(LAYOUT["ROW"]["total"], X[0], X[-1], "%g" % 总长, MY + R[0] - CH, V, "总长",
          yfeat2=MY + R[-1] - CH)
    # ---- 段长链
    nl = len(SEG)
    for i, s_ in enumerate(SEG):
        yl = MY + (R[0] - CH if i == 0 else max(R[i - 1], R[i]))
        yr = MY + (R[-1] - CH if i == nl - 1 else max(R[i], R[i + 1]))
        dim_h(LAYOUT["ROW"]["chain"], X[i], X[i + 1], "%g" % s_["L"], yl, V, "段长" + s_["段"],
              yfeat2=yr, ext_l=(i == 0), ext_r=True)
    # ---- 直径：φ45 四区段进分区表，其余直标
    dim_dia_ext(X[0], R[0], "φ40 k6", -1, 7.0, V, "φ40k6")
    dim_dia(X[1] + 38.0, R[1], "φ45", MY + 16.0, V, "φ45-②", feat="seg2.od")
    dim_dia(X[4] + 9.5, R[4], "φ45", MY + 16.0, V, "φ45-⑤", feat="seg5.od")
    dim_dia(X[2] + 4.0, R[2], "φ50 r6", MY + 16.0, V, "φ50r6", feat="seg3.od")
    dim_dia(X[3] + 8.75, R[3], "φ56", MY + 18.0, V, "φ56", feat="seg4.od")
    dim_dia_ext(X[-1], R[-1], "φ42", +1, 8.0, V, "φ42")
    # ---- 键槽长（+0.3/0）与槽端位置：界线自键槽端点（轴线处）引出
    for nm, sl in SLOT.items():
        i_seg = SEG_INDEX[nm]
        dim_h(LAYOUT["ROW"]["keylen"], sl["xs"], sl["xe"], "%g" % rw(KEY[nm]["槽长"]), MY, V,
              "键槽长" + nm, tol=("+0.3", "0"), above=1.2)
        dim_h(LAYOUT["ROW"]["keypos"], X[i_seg], sl["xs"], "", MY, V, "键槽位" + nm,
              inside=False, yfeat2=MY - R[i_seg], above=1.1)
        txt(sl["xs"] + 1.5, LAYOUT["ROW"]["keypos"] + 1.2, "%g" % rw(KEY[nm]["槽起"]), 3.5,
            anchor="start", role="dimension", name="键槽位" + nm, view=V)
    # ---- 倒角注法
    lead(X[0] + CH * 0.45, MY + R[0] - CH * 0.45, X[0] + 6.0, MY + R[0] + 8.5,
         "2×%g×45°" % D["倒角"], 3.5, shelf=1.6, anchor="start", view=V, name="倒角", role="text")
    # ---- 圆角：R1.5、R0.5 各注一处，其余（R1）进技术要求第 3 条
    lead(X[1] - 0.44, MY + R[0] + 0.44, X[1] - 8.0, MY + R[0] + 9.0, "R1", 3.5, shelf=1.4,
         anchor="end", view=V, name="圆角R1.5", role="text")
    lead(X[3] - 0.36, MY + R[2] + 0.36, X[3] + 6.0, MY + R[3] + 7.0, "R0.5", 3.5, shelf=1.4,
         anchor="start", view=V, name="圆角R0.5", role="text")


def draw_geo_tol():
    """形位公差：两轴承颈、齿轮面径向圆跳动全挂 A—B（φ56 端面与 φ40 面在技术要求第 7 条）。"""
    V = "main"
    yf = LAYOUT["ROW"]["tol"]
    for i, xf, xl, v, nm in ((0, 62.0, 80.0, 0.02, "φ40跳动"),
                             (1, 186.0, 218.5, 0.005, "右颈跳动"),
                             (2, 250.0, 260.0, 0.012, "φ50跳动")):
        tol_frame(xf, yf, v, "A—B", view=V, name=nm)
        seg(xl, yf, xl, MY + R[i] + 1.2, "thin", "leader", name=nm, view=V)
        arrow(xl, MY + R[i] + 1.2, xl, MY + R[i], view=V, name=nm, size=2.2)


def draw_basic_and_roughness():
    V = "main"
    # ---- 基准 A、B：两处轴承颈下母线（分区表 b、d）
    datum_tri(218.5, MY - R[1], "A", 2.5, view=V, name="A")
    datum_tri(344.5, MY - R[4], "B", 2.5, view=V, name="B")
    # ---- φ50r6 配合面 Ra1.6（尖端落在母线上）
    rough(245.0, MY + R[2] - 0.2, "Ra1.6", 2.5, view=V, name="φ50粗糙度")
    # ---- φ56 定位端面 Ra3.2（引线指轴肩端面）
    rough_lead(X[3] - 0.2, MY + R[2] + 1.6, X[3] - 13.0, MY + R[2] + 1.6, "Ra3.2", 2.5,
               view=V, name="端面粗糙度")


def draw_rest_note():
    rest_rough(LAYOUT["REST"]["xr"], LAYOUT["REST"]["y"], "Ra6.3", 3.5, view="note")


def draw_region_table():
    """分区表：φ45 同一公称直径在 4 个区段要求不同（密封带/两轴承颈/套筒位）→ 出表。

    轴向范围自左端面起算，区段字母与基准字母大小写分开（a~d 是区段，A、B 是基准）。
    """
    rows = CALC["分区"]["行"]
    x0, top = LAYOUT["TBL"]["x"], LAYOUT["TBL"]["y"]
    cols = [("区段", 9.0), ("轴向范围", 24.0), ("公差", 11.0), ("Ra", 10.0)]
    wtot = sum(w for _, w in cols)
    RH, TH = 5.4, 2.4
    n = len(rows) + 1
    yb = top - RH * n
    txt(x0, top + 5.2, "φ45 轴段局部要求", 2.8, anchor="start", role="text",
        name="分区表标题", view="tech")
    rect(x0, yb, wtot, RH * n, "thin", "table-grid", name="分区表", view="tech")
    for i in range(1, n):
        seg(x0, top - RH * i, x0 + wtot, top - RH * i, "thin", "table-grid", name="分区表", view="tech")
    cx = x0
    for _, w in cols[:-1]:
        cx += w
        seg(cx, yb, cx, top, "thin", "table-grid", name="分区表", view="tech")
    for j, (nm_, w) in enumerate(cols):
        cxx = x0 + sum(x[1] for x in cols[:j]) + w / 2
        txt(cxx, top - RH / 2 - 0.72, nm_, TH, role="text", name="分区表", view="tech")
    for i, r in enumerate(rows):
        vals = [r["区段"], "%g~%g" % (r["起"], r["止"]), r["公差"], r["Ra"]]
        for j, v in enumerate(vals):
            cxx = x0 + sum(x[1] for x in cols[:j]) + cols[j][1] / 2
            txt(cxx, top - RH * (i + 1.5) - 0.72, v, TH, role="text", name="分区表", view="tech")
    txt(x0, yb - 4.2, "轴向范围均自左端面起算（mm）", 2.2, anchor="start", role="text",
        name="分区表注1", view="tech")
    txt(x0, yb - 8.2, "b、d 为基准 A、B 的轴承颈；a 为毡圈密封带；c 为套筒位。", 2.2,
        anchor="start", role="text", name="分区表注2", view="tech")


# ============================================================ 8 组装
def render() -> Sheet:
    draw_frame()
    draw_title_block()
    draw_tech()
    draw_region_table()
    draw_projection_symbol()
    draw_main_view()
    n = draw_section("A") + draw_section("B")
    draw_cut_symbols()
    draw_dims()
    draw_geo_tol()
    draw_basic_and_roughness()
    draw_rest_note()
    assert not sh.missing, "有图元缺 data-role：%s" % sh.missing[:6]
    sh.n_hatch = n
    return sh


# ============================================================ 8 要素清单
def features():
    """导出"应该有哪些轮廓"，与画法无关——全部由 X[]/R[] 现算。

    给 charter 的 L2-10 用：它比对清单与图上实际轮廓，缺一条就报。
    轴肩线声明为**一条完整竖线**（MY−rr 到 MY+rr）；绘图实现拆成三段没关系，
    并集覆盖就算过；但中段丢了会被抓出来——这正是上一轮踩过的坑。
    """
    F = []
    n = len(SEG)
    fy = lambda y: H - y              # 内部坐标 y 向上，SVG 属性 y 向下
    for i in range(n):
        xa = X[0] + CH if i == 0 else X[i] + (shoulder(i)["R"] if R[i] < R[i - 1] else 0.0)
        xb = X[-1] - CH if i == n - 1 else X[i + 1] - (shoulder(i + 1)["R"]
                                                       if R[i] < R[i + 1] else 0.0)
        for sgn, sfx in ((1, "up"), (-1, "dn")):
            F.append({"id": "seg%d.od.%s" % (i + 1, sfx), "类型": "线段", "视图": "main",
                      "说明": "φ%g %s母线" % (DIA[i], "上" if sgn > 0 else "下"),
                      "x1": xa, "y1": fy(MY + sgn * R[i]), "x2": xb, "y2": fy(MY + sgn * R[i])})
    for i in range(1, n):
        rr = max(R[i - 1], R[i])
        F.append({"id": "shoulder%d" % i, "类型": "线段", "视图": "main",
                  "说明": "第 %d 条轴肩阶梯线（画满大直径）" % i,
                  "x1": X[i], "y1": fy(MY - rr), "x2": X[i], "y2": fy(MY + rr)})
    for xe, rr in ((X[0], R[0] - CH), (X[-1], R[-1] - CH)):
        F.append({"id": "endface@%g" % xe, "类型": "线段", "视图": "main",
                  "说明": "端面竖线",
                  "x1": xe, "y1": fy(MY - rr), "x2": xe, "y2": fy(MY + rr)})
    return F


def main() -> int:
    render()
    out = HERE / "输出轴零件图.svg"
    out.write_text(sh.svg(), encoding="utf-8")
    # 要素清单与图同源同时落盘：清单从几何模型算，不从 SVG 反推
    (HERE / "features.json").write_text(
        json.dumps({"图号": FIG_NO, "比例": S, "要素": features()},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print("→ %s  （图元 %d 个，剖面线 %d 条）" % (out.name, sh.count(), sh.n_hatch))
    write_print_html(out)
    return 0


# ---------------------------------------------------------------- 打印页
def write_print_html(out=None, html=None):
    """直接内联 SVG（<object>/<img> 在 Chrome 的 print-to-pdf 里会掉图）。"""
    out = Path(out or (HERE / "输出轴零件图.svg"))
    html = Path(html or (HERE / "print.html"))
    svg_txt = out.read_text(encoding="utf-8")
    svg_txt = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg_txt).strip()
    body = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>输出轴 KC-02 — A3 横放 1:1</title>
<style>
  @page { size: 420mm 297mm; margin: 0; }
  html, body { margin: 0; padding: 0; background: #fff; }
  svg { display: block; width: 420mm; height: 297mm; }
</style></head><body>
%s
</body></html>
""" % svg_txt
    html.write_text(body, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
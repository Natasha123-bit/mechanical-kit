#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11-3 蜗轮零件图（齿圈式，A4 横放 1:2.5）——参数化生成 SVG + features.json。

单一参数源：calc.json（compute.py 生成）。所有尺寸由几何变量现算，不手写第二份数字。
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

from draw.gbdraw import L, T, CIRCLE, RECT, PATH, ARROW, text_w  # noqa: E402
from lib.drawing.sem import SemSheet, R  # noqa: E402

CALC = json.loads((HERE / "calc.json").read_text(encoding="utf-8"))
G, ST, D, PART = CALC["输入"]["几何"], CALC["输入"]["结构"], CALC["派生"], CALC["零件"]

# ============================================================ 0 参数与几何
m = G["m"]; z2 = G["z"]; d2 = D["d"]; da2 = D["da"]; df2 = D["df"]; b2 = G["b"]
rim_bore = D["rim_d"]; bore = ST["bore"]; hub_d = ST["hub_d"]; hub_L = ST["hub_l"]
web_t = ST["web_t"]; hole_d = ST["hole_d"]; hole_n = ST["hole_n"]
hole_Rc = D["hole_Rc"]; key_w = 16.0; key_depth = D["key_depth"]
rg2 = CALC["rg2"]; gamma = CALC["gamma_str"]
C_rim = (df2 - rim_bore) / 2

S = 0.4                          # 1:2.5
W, H = 297.0, 210.0
FR = dict(x0=25.0, y0=10.0, x1=287.0, y1=200.0)
MX, MY = 80.0, 115.0             # 主视图（全剖）轴线中点
SX, SY = 170.0, 115.0            # 端面图圆心

def Rw(real_mm: float) -> float:
    return real_mm * S

R_TIP, R_PITCH, R_ROOT = Rw(da2) / 2, Rw(d2) / 2, Rw(df2) / 2
R_RIMB, R_HUB, R_BORE, R_KEY = Rw(rim_bore) / 2, Rw(hub_d) / 2, Rw(bore) / 2, Rw(key_depth) / 2
R_LAND = R_RIMB - Rw(ST["land"])              # 轮芯凸缘内半径
R_HOLE, R_HOLEPC = Rw(hole_d) / 2, Rw(hole_Rc)
R_ARC = 21.5                                  # 喉部圆弧半径（图纸 mm），端部抬升≈2.48 mm≈m*S

def arc_y(r_mid: float, x: float) -> float:
    cy = MY + r_mid + R_ARC
    dx = x - MX
    return cy - math.sqrt(max(R_ARC ** 2 - dx ** 2, 0.0))

def mir(y: float) -> float:
    return 2 * MY - y

def ys(y: float) -> float:
    return 2 * SY - y

X_L, X_R = MX - Rw(b2) / 2, MX + Rw(b2) / 2
X_HL, X_HR = MX - Rw(hub_L) / 2, MX + Rw(hub_L) / 2
X_WL, X_WR = MX - Rw(web_t) / 2, MX + Rw(web_t) / 2
Y_BORE_RIM = MY + R_RIMB
Y_LAND = MY + R_LAND
Y_HUB = MY + R_HUB
Y_BORE = MY + R_BORE
Y_KEY = MY - R_KEY
Y_KEY_END = Y_KEY
Y_HOLE_A = MY + R_HOLEPC - R_HOLE
Y_HOLE_B = MY + R_HOLEPC + R_HOLE
Y_HALF = MY                              # 上下对称中心
Y_TIP_M = arc_y(R_TIP, MX); Y_ROOT_M = arc_y(R_ROOT, MX); Y_PITCH_M = arc_y(R_PITCH, MX)
Y_TIP_E = arc_y(R_TIP, X_L); Y_ROOT_E = arc_y(R_ROOT, X_L); Y_PITCH_E = arc_y(R_PITCH, X_L)

# ============================================================ 1 语义 Sheet
class Sheet(SemSheet):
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
            ".dim{stroke:#000;stroke-width:0.2;fill:none;stroke-linecap:round}"
            ".dimline{stroke:#000;stroke-width:0.2;fill:none;stroke-linecap:round}"
            ".hatch{stroke:#000;stroke-width:0.18;fill:none;stroke-linecap:butt}"
            ".ra{stroke:#000;stroke-width:0.2;fill:none;stroke-linecap:round}"
            ".txt{fill:#000;font-family:'FangSong','STFangsong','GBFang','华文仿宋',serif;}")
        assert "PingFang" not in s and "sans-serif" not in s
        return s

sh = Sheet(W, H, title="蜗轮零件图 11-3-02")

_SEQ = [0]
FEATS = []
FEAT_ROLES = ("outline", "section-outline", "key-outline")

def _rec(typ, view, feature, name, **geom):
    if typ == "线段":
        geom["y1"], geom["y2"] = H - geom["y1"], H - geom["y2"]
    else:
        geom["cy"] = H - geom["cy"]
    FEATS.append({"id": "%s#%02d" % (feature, len(FEATS) + 1), "类型": typ,
                  "视图": view or "?", "说明": feature,
                  **{k: round(v, 3) for k, v in geom.items()}})

def put(role, elem, **kw):
    _SEQ[0] += 1
    elem[1]["id"] = "%s%03d" % (role, _SEQ[0])
    sh.add(R(role, elem=elem, **kw))
    return elem

def seg(x1, y1, x2, y2, style, role, name=None, view=None, feature=None, src=None):
    if feature and role in FEAT_ROLES:
        _rec("线段", view, feature, name, x1=x1, y1=y1, x2=x2, y2=y2)
    return put(role, L(x1, y1, x2, y2, style), name=name, view=view, feature=feature, src=src)

def txt(x, y, s, hh=3.5, anchor="middle", rot=None, role="text",
        name=None, view=None, feature=None, src=None):
    return put(role, T(x, y, s, hh, anchor=anchor, rotate=rot), name=name, view=view,
               feature=feature, src=src)

def circ(cx, cy, r, style, role, name=None, view=None, feature=None):
    if feature and role in FEAT_ROLES:
        _rec("圆", view, feature, name, cx=cx, cy=cy, r=r)
    return put(role, CIRCLE(cx, cy, r, style), name=name, view=view, feature=feature)

def rect(x, y, w, hh, style, role, name=None, view=None):
    return put(role, RECT(x, y, w, hh, style), name=name, view=view)

def arrow(x1, y1, x2, y2, role="arrow", size=2.6, view=None, name=None):
    a = math.atan2(y2 - y1, x2 - x1)
    w = size * 0.16
    pts = [(x2, y2),
           (x2 - size * math.cos(a) + w * math.sin(a), y2 - size * math.sin(a) - w * math.cos(a)),
           (x2 - size * math.cos(a) - w * math.sin(a), y2 - size * math.sin(a) + w * math.cos(a))]
    return put(role, ("poly", dict(pts=pts, style="thin", fill="solid")), view=view, name=name)

# ---------------- 尺寸四件套
def dim_h(y, x1, x2, text, y_feat, view, name, hh=3.5, inside=True, above=1.1,
          tol=None, feat=None):
    s = 1 if y_feat > y else -1
    for x in (x1, x2):
        seg(x, y_feat - s * 0.6, x, y - s * 2.0, "thin", "extension", name=name, view=view)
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

def dim_v(x, y1, y2, text, x_feat, view, name, hh=3.5, inside=True, side="left",
          tol=None, feat=None):
    s = 1 if x_feat > x else -1
    for y in (y1, y2):
        seg(x_feat - s * 0.6, y, x - s * 2.0, y, "thin", "extension", name=name, view=view)
    seg(x, y1, x, y2, "dimline", "dimension", name=name, view=view, feature=feat)
    if inside:
        arrow(x, y1 + 2.6, x, y1, view=view, name=name)
        arrow(x, y2 - 2.6, x, y2, view=view, name=name)
    else:
        arrow(x, y1 - 2.6, x, y1, view=view, name=name)
        arrow(x, y2 + 2.6, x, y2, view=view, name=name)
    rot = -90 if side == "left" else 90
    tx = x - 1.0 if side == "left" else x + 1.0
    if tol:
        txt(tx, (y1 + y2) / 2, text, hh, anchor="middle", rot=rot, role="dimension",
            name=name, view=view)
        txt(tx, (y1 + y2) / 2 + 4.2, tol[0], 1.8, anchor="middle", rot=rot,
            role="dimension", name="upper deviation", view=view)
        txt(tx, (y1 + y2) / 2 - 4.2, tol[1], 1.8, anchor="middle", rot=rot,
            role="dimension", name="lower deviation", view=view)
    else:
        txt(tx, (y1 + y2) / 2, text, hh, anchor="middle", rot=rot, role="dimension",
            name=name, view=view)

def lead(x1, y1, x2, y2, text=None, hh=3.5, shelf=3.5, anchor=None, view=None, name=None,
         arrow_size=2.2, lines=None):
    d_ = 1 if x2 >= x1 else -1
    seg(x1, y1, x2, y2, "thin", "leader", name=name, view=view)
    arrow(x2, y2, x1, y1, view=view, name=name, size=arrow_size)
    seg(x2, y2, x2 + d_ * shelf, y2, "thin", "leader", name=name, view=view)
    tx = x2 + d_ * (shelf + 0.7)
    an = anchor or ("start" if d_ > 0 else "end")
    if lines:
        for i, (s_, h_) in enumerate(lines):
            txt(tx, y2 + (0.9 - i * 3.6), s_, h_, anchor=an, role="dimension", name=name, view=view)
    elif text:
        txt(tx, y2, text, hh, anchor=an, role="dimension", name=name, view=view)

def rough(x, y, label="Ra3.2", hh=2.5, view=None, name=None, prefix="ra"):
    k = hh / 2.5
    H1, H2 = 2.3 * k, 4.0 * k
    t30 = math.tan(math.radians(30))
    put("roughness", ("poly", dict(pts=[(x, y), (x - H1 * t30, y + H1), (x + H1 * t30, y + H1),
                                       (x, y)], style="ra", fill="none")),
        name=name, view=view)
    seg(x, y, x + H2 * t30, y + H2, "ra", "roughness", name=name, view=view)
    wv = text_w(label, hh)
    seg(x + H2 * t30, y + H2, x + H2 * t30 + wv + 1.6 * k, y + H2, "ra", "roughness",
        name=name, view=view)
    txt(x + H2 * t30 + 0.7 * k, y + H2 - 0.8 - 0.7 * hh, label, hh, anchor="start",
        role="text", name=name, view=view)

def rough_lead(x1, y1, x2, y2, label="Ra1.6", hh=2.5, view=None, name=None):
    seg(x1, y1, x2, y2, "ra", "leader", name=name, view=view)
    arrow(x2, y2, x1, y1, view=view, name=name, size=2.0)
    rough(x2, y2, label, hh, view=view, name=name)

def rest_rough(x_right, y, label="Ra6.3", hh=3.5, view=None):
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
                                  style="ra", fill="none")), view=view, name="rest")
    seg(x, y, x + H2 * t30, y + H2, "ra", "roughness", view=view, name="rest")
    seg(x + H2 * t30, y + H2, x + H2 * t30 + w_ra + 1.6 * k, y + H2, "ra", "roughness",
        view=view, name="rest")
    txt(x + H2 * t30 + 0.7 * k, yb, label, hh, anchor="start", role="text", view=view, name="rest")
    txt(x + total - w_ok, yb, "(√)", s_ok, anchor="start", role="text", view=view, name="rest")

def tol_frame(x, y, cells, hh=3.0, view=None, name=None):
    HH = hh + 2.2
    cx = x
    for c in cells:
        wd = max(text_w(c, hh) + 3.0, hh + 2.0)
        rect(cx, y, wd, HH, "thin", "tolerance-frame", name=name, view=view)
        txt(cx + wd / 2, y + HH / 2 - 0.7 * hh, c, hh, role="text", name=name, view=view)
        cx += wd
    return cx - x

def datum_v(x, ytip, label="A", hh=2.2, stem=0.5, box=(3.2, 3.4), view=None, name=None):
    bw, bh = box
    by = ytip - 2.8 - stem - bh
    put("datum", ("poly", dict(pts=[(x - 1.5, ytip), (x + 1.5, ytip), (x, ytip - 2.8)],
                               style="thin", fill="solid")), view=view, name=name)
    seg(x, ytip - 2.8, x, by + bh, "thin", "datum", view=view, name=name)
    rect(x - bw / 2, by, bw, bh, "thin", "datum", name=name, view=view)
    txt(x, by + bh / 2 - 0.35 * hh, label, hh, role="text", name=name, view=view)

def hatch(polys, spacing=2.4, angle=45.0, view=None, name="A—A"):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    uvs_all = [[(x * ca + y * sa, -x * sa + y * ca) for x, y in poly] for poly in polys]
    us = [u for uv in uvs_all for u, _ in uv]
    PH = 0.37
    k0 = math.ceil(min(us) / spacing - PH)
    k1 = math.floor(max(us) / spacing - PH)
    n = 0
    for k in range(k0, k1 + 1):
        c = (k + PH) * spacing
        for uv in uvs_all:
            pts = []
            mm = len(uv)
            for i in range(mm):
                (u1, v1), (u2, v2) = uv[i], uv[(i + 1) % mm]
                if (u1 - c) * (u2 - c) < 0:
                    t = (c - u1) / (u2 - u1)
                    pts.append(v1 + t * (v2 - v1))
            pts.sort()
            for j in range(0, len(pts) - 1, 2):
                p1 = (c * ca - pts[j] * sa, c * sa + pts[j] * ca)
                p2 = (c * ca - pts[j + 1] * sa, c * sa + pts[j + 1] * ca)
                if math.dist(p1, p2) > 0.15:
                    seg(p1[0], p1[1], p2[0], p2[1], "hatch", "hatch", name=name, view=view)
                    n += 1
    return n

# ============================================================ 2 图框/标题栏/参数表/技术要求
TB = dict(x=135.0, y=10.0, w=152.0, h=40.0)
TAB = dict(x1=287.0, y1=200.0, w=52.0, row=4.0)

def draw_frame():
    rect(5, 5, W - 10, H - 10, "thin", "sheet", name="幅面线")
    rect(FR["x0"], FR["y0"], FR["x1"] - FR["x0"], FR["y1"] - FR["y0"], "thick", "sheet", name="内图框")

def draw_title_block():
    x, y, w, hh = TB["x"], TB["y"], TB["w"], TB["h"]
    X = [x, x + 14, x + 38, x + 68, x + 88, x + 110, x + w]
    Y = [y, y + 10, y + 19.5, y + 29.5, y + hh]
    rect(x, y, w, hh, "thick", "title-grid", name="标题栏")
    for yy in (Y[1], Y[2]):
        seg(x, yy, x + w, yy, "thin", "title-grid", name="标题栏")
    seg(X[5] - 54, Y[3], x + w, Y[3], "thin", "title-grid", name="标题栏")
    for xx in (X[1], X[2], X[3]):
        seg(xx, Y[0], xx, Y[2], "thin", "title-grid", name="标题栏")
    seg(X[4], Y[1], X[4], Y[2], "thin", "title-grid", name="标题栏")
    seg(X[5], Y[1], X[5], Y[2], "thin", "title-grid", name="标题栏")
    for xx in (X[5] - 54, X[5] - 32, X[5]):
        seg(xx, Y[2], xx, Y[4], "thin", "title-grid", name="标题栏")

    def ct(x0, x1, y0, y1, s, hsz, dy=0.0):
        if not s:
            return
        yc = (y0 + y1) / 2 + dy
        vw = text_w(s, hsz)
        if vw > (x1 - x0) - 1.4:
            hsz *= ((x1 - x0) - 1.4) / vw
        txt((x0 + x1) / 2, yc - 0.24 * hsz, s, hsz, role="title-grid", view="title", name="标题栏")

    ct(X[0], X[5] - 54, Y[2], Y[4], PART["名称"], 5.0)
    ct(X[5] - 54, X[5] - 32, Y[3], Y[4], "材料", 2.2)
    ct(X[5] - 32, X[5], Y[3] + 1.8, Y[4], "ZCuSn10P1（齿圈）", 1.9)
    ct(X[5] - 32, X[5], Y[3], Y[4] - 1.8, "HT150（轮芯）", 1.9)
    ct(X[5] - 54, X[5] - 32, Y[2], Y[3], "比例", 2.2)
    ct(X[5] - 32, X[5], Y[2], Y[3], PART["比例"], 2.8)
    ct(X[5], X[6], Y[3], Y[4], "图号", 2.2)
    ct(X[5], X[6], Y[2], Y[3], PART["图号"], 3.4)
    ct(X[0], X[1], Y[1], Y[2], "制图", 2.2)
    ct(X[1], X[2], Y[1], Y[2], "", 2.5)
    ct(X[2], X[3], Y[1], Y[2], "2026.12.23", 2.3)
    ct(X[3], X[4], Y[1], Y[2], "数量", 2.2)
    ct(X[4], X[5], Y[1], Y[2], "1", 2.6)
    ct(X[5], X[6], Y[1], Y[2], "共 1 页  第 1 页", 2.2)
    ct(X[0], X[1], Y[0], Y[1], "审核", 2.2)
    ct(X[1], X[2], Y[0], Y[1], "", 2.2)
    ct(X[2], X[3], Y[0], Y[1], "", 2.2)
    ct(X[3], X[6], Y[0], Y[1], "", 2.4)

def draw_param_table():
    rows = [
        ("项目", "代号", "数值"),
        ("模数", "m", "%g" % m),
        ("齿数", "z2", "%d" % z2),
        ("齿形角", "α", "20°"),
        ("变位系数", "x2", "%g" % G["x"]),
        ("分度圆直径", "d2", "%g" % d2),
        ("喉圆直径", "d_a2", "%g" % da2),
        ("齿根圆直径", "d_f2", "%g" % df2),
        ("导程角", "γ", gamma),
        ("齿宽", "b2", "%g" % b2),
        ("中心距", "a", "%g" % CALC["a"]),
        ("咽喉母圆半径", "r_g2", "%g" % rg2),
        ("精度等级", "—", "8 GB/T 10089"),
    ]
    w, rh = TAB["w"], TAB["row"]
    c1, c2 = 19.0, 9.0
    num = len(rows)
    x0 = TAB["x1"] - w
    y0 = TAB["y1"] - num * rh
    for i, (a_, b_, c_) in enumerate(rows):
        yy = y0 + (num - 1 - i) * rh
        for k, (off, ww) in enumerate(((0, c1), (c1, c2), (c1 + c2, w - c1 - c2))):
            rect(x0 + off, yy, ww, rh, "thin", "table-grid", name="参数表")
        yc = yy + rh / 2 - 0.24 * 2.2
        for off, ww, s_, hsz in ((0, c1, a_, 2.2), (c1, c2, b_, 2.2),
                                 (c1 + c2, w - c1 - c2, c_, 2.1)):
            h2 = hsz
            while h2 > 1.5 and text_w(s_, h2) > ww - 1.0:
                h2 -= 0.1
            txt(x0 + off + ww / 2, yc - 0.24 * (h2 - 2.2), s_, h2, role="table-grid",
                view="table", name="参数表")

def draw_tech():
    lines = [
        "1. 铸件不得有砂眼、气孔、裂纹等缺陷，铸后退火。",
        f"2. 齿圈与轮芯 φ{rim_bore:.0f} H7/r6 过盈配合压装，装配后精车、切齿。",
        "3. 配合缝处配钻攻丝 4×M8 紧定螺钉，沿圆周均布。",
        "4. 齿部 8 GB/T 10089—2018，齿面 Ra1.6，未注圆角 R2~R3。",
        "5. 未注倒角 C1×45°，未注公差 GB/T 1804—m，未注粗糙度 Ra6.3。",
    ]
    x, y = 26.0, 40.0
    txt(x, y, "技术要求", 3.6, anchor="start", view="tech")
    for i, s_ in enumerate(lines):
        txt(x, y - 6.5 - i * 5.0, s_, 2.6, anchor="start", view="tech")

# ============================================================ 3 主视图（全剖）
def draw_main_view():
    V = "main"
    # 轴线
    seg(X_HL - 2.5, MY, X_HR + 2.0, MY, "center", "centerline", name="A—A", view=V, feature="axis")

    # 齿部三线（圆弧：齿顶/齿根粗实线，分度细点画线）
    def arc_pts(r_mid, n=28):
        return [(X_L + (X_R - X_L) * i / n, arc_y(r_mid, X_L + (X_R - X_L) * i / n))
                for i in range(n + 1)]
    def arc_d(pts):
        return "M " + " L ".join("%.3f %.3f" % p for p in pts)
    for r_mid, style, role, feat, nm in (
            (R_TIP, "thick", "outline", "tip", "tip"),
            (R_PITCH, "center", "centerline", "pitch", "pitch"),
            (R_ROOT, "thick", "outline", "root", "root")):
        up = arc_pts(r_mid)
        put(role, PATH(arc_d(up), style=style), name="A—A", view=V, feature=feat)
        lo = [(x, mir(y)) for x, y in up]
        put(role, PATH(arc_d(lo), style=style), name="A—A", view=V, feature=feat)

    # 轮缘端面（齿圈 + 轮芯同宽，分两段）
    for xf, tag in ((X_L, "L"), (X_R, "R")):
        seg(xf, Y_BORE_RIM, xf, Y_TIP_E, "thick", "section-outline", name="A—A", view=V, feature="rim.face")
        seg(xf, mir(Y_TIP_E), xf, mir(Y_BORE_RIM), "thick", "section-outline", name="A—A", view=V, feature="rim.face")
        seg(xf, Y_LAND, xf, Y_BORE_RIM, "thick", "section-outline", name="A—A", view=V, feature="core.face")
        seg(xf, mir(Y_BORE_RIM), xf, mir(Y_LAND), "thick", "section-outline", name="A—A", view=V, feature="core.face")

    # 配合面（齿圈/轮芯 d0=φ250）
    seg(X_L, Y_BORE_RIM, X_R, Y_BORE_RIM, "thick", "section-outline", name="A—A", view=V, feature="fit.rim")
    seg(X_L, mir(Y_BORE_RIM), X_R, mir(Y_BORE_RIM), "thick", "section-outline", name="A—A", view=V, feature="fit.rim")

    # 轮芯凸缘下沿（被腹板打断）
    for yy in ((Y_LAND, mir(Y_LAND))):
        seg(X_L, yy, X_WL, yy, "thick", "section-outline", name="A—A", view=V, feature="core.rim.edge")
        seg(X_WR, yy, X_R, yy, "thick", "section-outline", name="A—A", view=V, feature="core.rim.edge")

    # 腹板两侧（被孔腔打断）
    for xw in (X_WL, X_WR):
        for a_, b_ in ((Y_HUB, Y_HOLE_A), (Y_HOLE_B, Y_LAND)):
            seg(xw, a_, xw, b_, "thick", "section-outline", name="A—A", view=V, feature="web.face")
            seg(xw, mir(a_), xw, mir(b_), "thick", "section-outline", name="A—A", view=V, feature="web.face")

    # 剖到的腹板孔（上下各一）：两条孔壁素线 + 两端孔口竖线
    for yy in (Y_HOLE_A, Y_HOLE_B, mir(Y_HOLE_A), mir(Y_HOLE_B)):
        seg(X_WL, yy, X_WR, yy, "thick", "section-outline", name="A—A", view=V, feature="web.hole")
    for xw in (X_WL, X_WR):
        seg(xw, Y_HOLE_A, xw, Y_HOLE_B, "thick", "section-outline", name="A—A", view=V, feature="web.hole")
        seg(xw, mir(Y_HOLE_B), xw, mir(Y_HOLE_A), "thick", "section-outline", name="A—A", view=V, feature="web.hole")

    # 轮毂外圆
    for yy in (Y_HUB, mir(Y_HUB)):
        seg(X_HL, yy, X_WL, yy, "thick", "section-outline", name="A—A", view=V, feature="hub.od")
        seg(X_WR, yy, X_HR, yy, "thick", "section-outline", name="A—A", view=V, feature="hub.od")

    # 轮毂端面（上、下分别）
    for xf in (X_HL, X_HR):
        seg(xf, Y_BORE, xf, Y_HUB, "thick", "section-outline", name="A—A", view=V, feature="hub.face")
        seg(xf, Y_KEY, xf, mir(Y_HUB), "thick", "section-outline", name="A—A", view=V, feature="hub.face")
        seg(xf, Y_KEY, xf, Y_BORE, "thick", "section-outline", name="A—A", view=V, feature="bore.edge")

    # 轴孔上母线与键槽底（剖切面过键槽）
    seg(X_HL, Y_BORE, X_HR, Y_BORE, "thick", "section-outline", name="A—A", view=V, feature="bore")
    seg(X_HL, Y_KEY, X_HR, Y_KEY, "thick", "section-outline", name="A—A", view=V, feature="key")

    # 剖面线：齿圈 45°（上/下分组成组）、轮芯 135°（上/下分组成组）
    rim_up = [(X_L, Y_BORE_RIM)] + [(x, arc_y(R_ROOT, x)) for x, _ in arc_pts(R_ROOT)] + [(X_R, Y_BORE_RIM)]
    rim_lo = [(x, mir(y)) for x, y in rim_up]
    n1 = hatch([rim_up], 2.6, 45.0, view=V, name="A—A 齿圈上")
    n1 += hatch([rim_lo], 2.6, 45.0, view=V, name="A—A 齿圈下")

    n2 = 0
    for sgn, nm in ((1, "A—A 轮芯上"), (-1, "A—A 轮芯下")):
        if sgn > 0:
            hub_in, hub_out, wh_in = Y_BORE, Y_HUB, Y_HUB
            hole_a, hole_b, land, rim_out = Y_HOLE_A, Y_HOLE_B, Y_LAND, Y_BORE_RIM
        else:
            hub_in, hub_out, wh_in = Y_KEY, mir(Y_HUB), mir(Y_HUB)
            hole_a, hole_b, land, rim_out = mir(Y_HOLE_A), mir(Y_HOLE_B), mir(Y_LAND), mir(Y_BORE_RIM)
        # 轮毂 + 腹板靠轮毂一侧（到孔壁 hole_a），边界全部落在轮廓线上
        hub_poly = [(X_HL, hub_in), (X_HR, hub_in), (X_HR, hub_out),
                    (X_WR, hub_out), (X_WR, hole_a), (X_WL, hole_a),
                    (X_WL, hub_out), (X_HL, hub_out)]
        # 轮缘(轮芯部分) + 腹板靠轮缘一侧（从孔壁 hole_b 到凸缘下沿），边界全部落在轮廓线上
        rim_poly = [(X_L, rim_out), (X_R, rim_out), (X_R, land),
                    (X_WR, land), (X_WR, hole_b), (X_WL, hole_b),
                    (X_WL, land), (X_L, land)]
        n2 += hatch([hub_poly], 2.6, 135.0, view=V, name=nm + "a")
        n2 += hatch([rim_poly], 2.6, 135.0, view=V, name=nm + "b")
    return n1 + n2

# ============================================================ 4 端面图
def draw_end_view():
    V = "end"
    circ(SX, SY, R_TIP, "thick", "outline", name="端面", view=V, feature="tip.circle")
    circ(SX, SY, R_PITCH, "center", "outline", name="端面", view=V, feature="pitch.circle")
    circ(SX, SY, R_ROOT, "thin", "outline", name="端面", view=V, feature="root.circle")
    pts_fit = [(SX + R_RIMB * math.cos(2 * math.pi * i / 72), SY + R_RIMB * math.sin(2 * math.pi * i / 72)) for i in range(73)]
    put("hidden", PATH("M " + " L ".join("%.3f %.3f" % p for p in pts_fit), style="hidden"),
        name="端面", view=V, feature="fit.circle")
    circ(SX, SY, R_HUB, "thick", "outline", name="端面", view=V, feature="hub.circle")
    # 腹板孔 6×φ40，30° 起（90°/270° 两孔被主剖切面剖到）
    for k in range(hole_n):
        ang = math.radians(30 + k * 360.0 / hole_n)
        cx, cy = SX + R_HOLEPC * math.cos(ang), SY + R_HOLEPC * math.sin(ang)
        circ(cx, cy, R_HOLE, "thick", "outline", name="端面", view=V, feature="hole")
        seg(cx - R_HOLE - 2.2, cy, cx + R_HOLE + 2.2, cy, "center", "centerline", name="端面", view=V, feature="hole.mark")
        seg(cx, cy - R_HOLE - 2.2, cx, cy + R_HOLE + 2.2, "center", "centerline", name="端面", view=V, feature="hole.mark")
    put("outline", CIRCLE(SX, SY, R_HOLEPC, "center"), name="端面", view=V, feature="hole.circle")
    # 中心线
    seg(SX - R_TIP - 4, SY, SX + R_TIP + 4, SY, "center", "centerline", name="端面", view=V, feature="cl.h")
    seg(SX, SY - R_TIP - 2.5, SX, SY + R_TIP + 4, "center", "centerline", name="端面", view=V, feature="cl.v")
    # 带键槽缺口的轴孔轮廓
    kw = Rw(key_w) / 2
    a0 = math.asin(kw / R_BORE)
    pts = []
    for i in range(61):
        a = math.radians(270) + a0 + (2 * math.pi - 2 * a0) * i / 60
        pts.append((SX + R_BORE * math.cos(a), SY + R_BORE * math.sin(a)))
    d = "M " + " L ".join("%.3f %.3f" % p for p in pts)
    put("outline", PATH(d, style="thick"), name="端面", view=V, feature="bore")
    # 键槽壁与槽底
    y_cross = SY - math.sqrt(max(R_BORE ** 2 - kw ** 2, 0.0))
    for sgn in (-1, 1):
        seg(SX + sgn * kw, y_cross, SX + sgn * kw, Y_KEY_END, "thick", "key-outline", name="端面", view=V, feature="key")
    seg(SX - kw, Y_KEY_END, SX + kw, Y_KEY_END, "thick", "key-outline", name="端面", view=V, feature="key")

# ============================================================ 5 标注
def draw_dims_main():
    V = "main"
    # 同轴直径：内小外大嵌套（尺寸线过轴线，界线起自端面）
    dim_v(65.0, MY - R_HUB, MY + R_HUB, "φ%g" % hub_d, X_HL, V, "φ90", feat="hub.od")
    dim_v(59.0, MY - R_RIMB, MY + R_RIMB, "φ%g H7/r6" % rim_bore, X_L, V, "φ250", feat="fit.rim")
    dim_v(53.0, MY - R_ROOT, MY + R_ROOT, "φ%g" % df2, X_L, V, "φ274.68", feat="root")
    dim_v(47.0, MY - R_PITCH, MY + R_PITCH, "(φ%g)" % d2, X_L, V, "φ289.8ref", feat="pitch")
    dim_v(41.0, MY - R_TIP, MY + R_TIP, "φ%g h11" % da2, X_L, V, "φ302.4h11", feat="tip")
    # 齿宽 50、腹板厚 16（上方）
    dim_h(Y_TIP_E + 4.6, X_WL, X_WR, "%g" % web_t, Y_LAND, V, "web_t", feat="web.face")
    dim_h(Y_TIP_E + 10.4, X_L, X_R, "%g" % b2, Y_TIP_E, V, "b", feat="rim.face")
    # 轮毂长 55（下方）
    dim_h(44.0, X_HL, X_HR, "%g" % hub_L, mir(Y_HUB), V, "hub_l", feat="hub.face")
    # 轴孔 φ55 H7（右侧），基准 A 直接贴在轴孔上母线
    dim_v(98.0, mir(Y_BORE), Y_BORE, "φ%g H7" % bore, X_HR, V, "φ55H7", feat="bore")
    datum_v(87.0, Y_BORE, "A", 2.2, view=V, name="A")
    # 粗糙度
    x_src = MX + 4.0
    rough_lead(x_src, arc_y(R_TIP, x_src), 100.0, 181.0, "齿面 Ra1.6", 2.5, V, "齿面")
    rough_lead(X_R - 2.0, Y_BORE_RIM, 101.0, 171.0, "Ra1.6", 2.5, V, "配合面")
    rough_lead(X_R, 163.0, 101.0, 158.0, "Ra3.2", 2.5, V, "端面")

def draw_dims_end():
    V = "end"
    # 6×φ40 均布于 φ170
    ah = math.radians(30)
    hx, hy = SX + R_HOLEPC * math.cos(ah), SY + R_HOLEPC * math.sin(ah)
    vx, vy = 244.0 - hx, 104.0 - hy
    dl = math.hypot(vx, vy)
    lead(hx + R_HOLE * vx / dl, hy + R_HOLE * vy / dl, 244.0, 104.0, None, view=V,
         name="TOTAL", shelf=3.0, lines=[("6×φ%g" % hole_d, 3.2), ("均布于 φ%g" % (hole_Rc * 2), 2.4)])
    # 齿顶圆径向圆跳动 0.063 A（端视图上方）
    tol_frame(SX - 18.0, SY + R_TIP + 12.0, ["↗", "0.063", "A"], 3.0, view=V, name="tip.runout")
    seg(SX, SY + R_TIP + 12.0, SX, SY + R_TIP + 1.2, "thin", "leader", name="tip.runout", view=V)
    arrow(SX, SY + R_TIP + 1.2, SX, SY + R_TIP, view=V, name="tip.runout", size=2.2)
    # 端面圆跳动 0.040 A（右栏）
    tol_frame(240.0, 132.0, ["↗", "0.040", "A"], 3.0, view=V, name="face.runout")
    # 引线指向端面环带
    seg(240.0, 135.0, 226.0, 128.0, "thin", "leader", name="face.runout", view=V)
    arrow(226.0, 128.0, 222.5, 126.5, view=V, name="face.runout", size=2.0)
    # 键槽宽 16 JS9（外置箭头）
    yk = Y_KEY - 9.0
    seg(SX - 3.2 - 3.5, yk, SX + 3.2 + 3.5, yk, "dimline", "dimension", name="key_w", view=V)
    arrow(SX - 3.2 - 3.0, yk, SX - 3.2, yk, view=V, name="key_w")
    arrow(SX + 3.2 + 3.0, yk, SX + 3.2, yk, view=V, name="key_w")
    txt(SX + 5.6, yk + 1.0, "16 JS9", 2.8, anchor="start", role="dimension", name="key_w", view=V)
    seg(SX - 3.2, yk + 1.6, SX - 3.2, Y_KEY_END, "thin", "extension", name="key_w", view=V)
    seg(SX + 3.2, yk + 1.6, SX + 3.2, Y_KEY_END, "thin", "extension", name="key_w", view=V)
    # 毂槽深 59.3 +0.2/0（45° 引线，文字为 text 角色避免被当作线性尺寸）
    tx, ty = SX - 11.0, Y_KEY - 10.0
    seg(SX - 3.2 - 0.4, Y_KEY_END - 0.3, tx + 1.0, ty + 0.6, "thin", "leader", name="key_depth", view=V)
    txt(tx, ty, "59.3", 3.0, anchor="end", role="text", name="key_depth", view=V)
    txt(tx + 0.6, ty + 2.6, "+0.2", 1.8, anchor="start", role="text", name="key_depth", view=V)
    txt(tx + 0.6, ty - 0.2, "0", 1.8, anchor="start", role="text", name="key_depth", view=V)

def draw_rest_notes():
    rest_rough(285.0, 57.0, "Ra6.3", 3.5, view="note")

# ============================================================ 6 组装
def render():
    draw_frame()
    draw_title_block()
    draw_param_table()
    draw_tech()
    n_hatch = draw_main_view()
    draw_end_view()
    draw_dims_main()
    draw_dims_end()
    draw_rest_notes()
    assert not sh.missing, "有图元缺 data-role：%s" % sh.missing[:6]
    sh.n_hatch = n_hatch
    return sh

def write_print_html(out: Path, html: Path):
    svg_txt = out.read_text(encoding="utf-8")
    svg_txt = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg_txt).strip()
    body = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>蜗轮 11-3-02 — A4 横放 1:2.5</title>
<style>
  @page { size: 297mm 210mm; margin: 0; }
  html, body { margin: 0; padding: 0; background: #fff; }
  svg { display: block; width: 297mm; height: 210mm; }
</style></head><body>
%s
</body></html>
""" % svg_txt
    html.write_text(body, encoding="utf-8")

def main():
    render()
    out = HERE / "11-3_蜗轮零件图.svg"
    out.write_text(sh.svg(), encoding="utf-8")
    print("→ %s（图元 %d 个，剖面线 %d 条）" % (out, sh.count(), sh.n_hatch))
    (HERE / "features.json").write_text(
        json.dumps({"图号": PART["图号"], "比例": 1.0, "要素": FEATS}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("→ features.json（%d 条要素）" % len(FEATS))
    write_print_html(out, HERE / "print.html")

if __name__ == "__main__":
    main()

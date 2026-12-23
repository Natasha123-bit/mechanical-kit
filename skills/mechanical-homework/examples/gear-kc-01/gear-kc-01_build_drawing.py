# -*- coding: utf-8 -*-
"""大齿轮零件图 —— A3 横放 1:2，腹板式（m=3、z=100、d_a=306、b=72）。

参数出处（全部照抄，不许另取）：
  《机械设计课设/设计说明书》§4.1.3 表7（几何）、§4.1.5（结构：腹板式、
  D1=80、C=21.6、δ0=8、r=5）、§6 段表（齿轮段 φ50×72、键 14×9×56）、
  §8（键 14×9、t2=3.8 → 毂槽深 53.8）。

图元走 mdkit 的 SemSheet：每个图元带 data-role / data-view / data-feature，
轮廓类图元同时导成 features.json（与 SVG 同一批变量、同一时刻写盘），
交 lib/drawing/charter/check.py 验收（L0 契约 + L1~L3 + common/part），
不再用自己手写的探针当验收。
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.exists(os.path.join(ROOT, "mdkit_paths.py")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
if not os.path.exists(os.path.join(ROOT, "mdkit_paths.py")):
    ROOT = os.environ.get("MDKIT_HOME", os.getcwd())
for _p in (ROOT, os.path.join(ROOT, "lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from mdkit_paths import designer, organization                 # noqa: E402
from lib.drawing.sem import SemSheet, R, G                      # noqa: E402
from draw.gbdraw import L, CIRCLE, RECT, T, ARROW, HATCH, PATH, text_w  # noqa: E402

# ---------------------------------------------------------------- 参数
P = dict(m=3.0, z=100, alpha=20, d=300.0, da=306.0, df=292.5, h_tooth=6.75, b=72.0,
         bore=50.0, key_b=14.0, key_h=9.0, t1=5.5, t2=3.8, key_l=56.0,
         hub_d=80.0, hub_l=72.0, rim_t=8.0, web_t=21.6, r_corner=5.0,
         z_pin=20, a_center=180.0, grade=8)
S = 0.5                                     # 1:2

assert abs(P['d'] - P['m'] * P['z']) < 1e-9
assert abs(P['da'] - (P['d'] + 2 * P['m'])) < 1e-9
assert abs(P['df'] - (P['d'] - 2.5 * P['m'])) < 1e-9
assert abs(P['h_tooth'] - 2.25 * P['m']) < 1e-9
assert abs(P['a_center'] - P['m'] * (P['z'] + P['z_pin']) / 2) < 1e-9
assert P['hub_l'] == P['b'], '轮毂长与齿宽同（说明书 §6 齿轮段 72）'

W, H = 420.0, 297.0                         # A3 横放
FR = (25.0, 10.0, 410.0, 287.0)             # 内图框（粗）
BW = (5.0, 5.0, 410.0, 287.0)               # 幅面线（细）

CY = 152.0                                  # 两视图同高（高平齐）
X0 = 100.0                                  # 主视图左端面
b_s = P['b'] * S
X1 = X0 + b_s
XC = (X0 + X1) / 2
ra = P['da'] / 2 * S
rr = P['d'] / 2 * S
rf = P['df'] / 2 * S
rim_in = (P['df'] / 2 - P['rim_t']) * S     # 轮缘内径 69.125
rim_d = P['df'] - 2 * P['rim_t']            # φ276.5（δ0=8 由它推）
hub_r = P['hub_d'] / 2 * S
bore_r = P['bore'] / 2 * S
key_top = (P['bore'] + P['t2']) / 2 * S     # 毂槽底 13.45
R_F = P['r_corner'] * S                     # 腹板与轮缘/轮毂连接处 R5 → 纸上 2.5
web_t = P['web_t'] * S
WEB0, WEB1 = XC - web_t / 2, XC + web_t / 2
SX = 300.0                                  # 端视图圆心
kw = P['key_b'] / 2 * S
hw = math.sqrt(bore_r ** 2 - kw ** 2)

assert abs(rim_in - 69.125) < 1e-9
assert abs(rim_d - 276.5) < 1e-9
assert abs(hw - 12.0) < 1e-9, 'hw 应为 12.0'

class Sheet(SemSheet):
    """SemSheet + 元素唯一 id + GB 字体（@font-face + 仿宋栈）。"""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._seq = 0

    def _emit(self, e, inherited=None, inherited_name=None, inherited_view=None):
        kind, a = e
        out = super()._emit(e, inherited, inherited_name, inherited_view)
        if kind != "group":
            self._seq += 1
            role = a.get("role", inherited) or "el"
            ident = "%s%03d" % (role, self._seq)
            if out.rstrip().endswith("/>"):
                out = out.rstrip()[:-2].rstrip() + ' id="%s"/>' % ident
            else:
                i = out.index(">")
                out = out[:i] + ' id="%s"' % ident + out[i:]
        return out

    def svg(self):
        s = super().svg()
        s = s.replace(
            ".txt{fill:#000;font-family:'PingFang SC','Heiti SC',sans-serif;}",
            "@font-face{font-family:'GBFang';src:url('fonts/STFANGSO.ttf') format('truetype');}"
            ".txt{fill:#000;font-family:'FangSong','STFangsong','GBFang','华文仿宋',serif;}")
        assert "PingFang" not in s and "sans-serif" not in s
        return s


sh = Sheet(W, H)
sh.title = '大齿轮 零件图 KC-01'
FEATS = []
_N = [0]


def nm(prefix):
    _N[0] += 1
    return '%s.%d' % (prefix, _N[0])


def add(role, elem, view=None, name=None, feat=None, src=None):
    sh.add(R(role, name=name, view=view, feature=feat, src=src, elem=elem))
    return elem


def ln(x1, y1, x2, y2, st='thick', role=None, view='main', name=None, feat=None,
       desc=None, collect=False):
    if role is None:
        if st in ('center', 'thick-center'):
            role = 'centerline'
        elif view == 'main':
            role = 'section-outline'          # 主视图全剖：轮廓属于剖面轮廓
        else:
            role = 'outline'
    add(role, L(x1, y1, x2, y2, st), view=view, name=name, feat=feat)
    if collect and feat:
        FEATS.append(dict(id=feat, 类型='线段', 视图=view, 说明=desc or feat,
                          x1=x1, y1=H - y1, x2=x2, y2=H - y2))


def txt(x, y, s, h=3.5, anchor='middle', rot=None, role='dimension', view='main', name=None):
    add(role, T(x, y, s, h, anchor=anchor, rotate=rot), view=view, name=name)


def cir(cx, cy, r, st='thick', role='outline', view='left', feat=None, desc=None):
    add(role, CIRCLE(cx, cy, r, st), view=view, feat=feat)
    if feat:
        FEATS.append(dict(id=feat, 类型='圆', 视图=view, 说明=desc or feat,
                          cx=cx, cy=H - cy, r=r))


def rect(x, y, w, h, st='thin', role='title-grid', view='title', name='title'):
    add(role, RECT(x, y, w, h, st), view=view, name=name)


def arrow(x1, y1, x2, y2, size=3.0, view='main', name=None):
    add('arrow', ARROW(x1, y1, x2, y2, size), view=view, name=name)


def fillet_pts(x0, yc, sg, side, n=8):
    """腹板面与轮缘内表面之间的 R5 圆角（材料侧增料），返回端点序列。

    side=-1 左（圆心在 x0 - R_F）、+1 右（圆心在 x0 + R_F）；
    yc 是圆角在腹板面上的切点高度。
    """
    cx = x0 + side * R_F
    out = []
    for i in range(n + 1):
        t = math.radians(90.0 * i / n)
        out.append((cx - side * R_F * math.cos(t), yc + sg * R_F * math.sin(t)))
    return out


def fillet_arc(x0, yc, sg, side, view='main', name=None):
    """腹板面与轮缘内表面/轮毂外表面之间的 R5 圆角（真实圆弧）。

    起点在腹板面 (x0, yc)，终点在轮缘内表面/轮毂外表面
    (x0 + side*R_F, yc + sg*R_F)；圆弧半径就是 R_F。
    """
    x1, y1 = x0, yc
    x2, y2 = x0 + side * R_F, yc + sg * R_F
    sweep = 1 if side * sg > 0 else 0
    d = 'M %.4f %.4f A %.4f %.4f 0 0 %d %.4f %.4f' % (
        x1, y1, R_F, R_F, sweep, x2, y2)
    add('section-outline', PATH(d, 'thick'), view=view, name=name)


def hatch(poly, sp=2.6, ang=45.0, view='main', name='hatch'):
    add('hatch', HATCH(poly, sp, ang), view=view, name=name)


def rough(x, y, text, h=2.5, flip=False, view='main', name=None):
    """去除材料符号（GB/T 131）：尖端落表面，短腿封口，长腿带上横线，数值写横线旁。"""
    k = h / 2.5
    H1, H2 = 2.3 * k, 4.0 * k
    sy = -1.0 if flip else 1.0
    dx1, dx2 = H1 * math.tan(math.radians(30)), H2 * math.tan(math.radians(30))
    name = name or nm('ra')
    add('roughness', ('poly', dict(pts=[(x, y), (x - dx1, y + H1 * sy), (x + dx1, y + H1 * sy)],
                                   style='thin', fill='none')), view=view, name=name)
    add('roughness', L(x, y, x + dx2, y + H2 * sy, 'thin'), view=view, name=name)
    w = text_w(text, h)
    add('roughness', L(x + dx2, y + H2 * sy, x + dx2 + w + 2.2 * k, y + H2 * sy, 'thin'),
        view=view, name=name)
    ty = y + (H2 - 1.02 * h) * sy if not flip else y - H2 - 0.5 - h
    add('roughness', T(x + dx2 + 0.7 * k, ty, text, h, anchor='start'), view=view, name=name)


def rough_rest(x, y, text='Ra6.3'):
    """统一注法：大一号（h=3.5）符号 + (√)。"""
    h = 3.5
    k = h / 2.5
    H1, H2 = 2.3 * k, 4.0 * k
    dx1, dx2 = H1 * math.tan(math.radians(30)), H2 * math.tan(math.radians(30))
    add('roughness', ('poly', dict(pts=[(x, y), (x - dx1, y + H1), (x + dx1, y + H1)],
                                   style='thin', fill='none')), name='ra.rest')
    add('roughness', L(x, y, x + dx2, y + H2, 'thin'), name='ra.rest')
    w = text_w(text, h)
    add('roughness', L(x + dx2, y + H2, x + dx2 + w + 2.2 * k, y + H2, 'thin'),
        name='ra.rest')
    add('roughness', T(x + dx2 + 0.98 * k, y + H2 - 1.0 * h, text, h, anchor='start'),
        name='ra.rest')
    add('roughness', T(x + dx2 + w + 2.9 * k, y + H2 - 1.25 * h, '(√)', 5.0, anchor='start'),
        name='ra.rest')


def tol_frame(x, y, cells, h=3.5, pad=1.6, view='main', name='gdt'):
    """公差框格（左上角 x,y；y 向上）。"""
    widths = [max(text_w(c, h) + 2 * pad, h + 2) for c in cells]
    cx = x
    Hh = h + 2.4
    for c, w in zip(cells, widths):
        add('tolerance-frame', RECT(cx, y, w, Hh, 'thin', fill='none'), view=view, name=name)
        role = 'tolerance-symbol' if c in ('↗', '↑', '∥', '⊙') else 'tolerance-frame'
        add(role, T(cx + w / 2, y + Hh / 2, c, h), view=view, name=name)
        cx += w


def leader(points, text='', h=3.0, anchor='start', name=None, view='main'):
    for i in range(len(points) - 1):
        add('leader', L(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], 'thin'),
            view=view, name=name)
    arrow(points[1][0], points[1][1], points[0][0], points[0][1], 2.6, view=view, name=name)
    if text:
        txt(points[-1][0], points[-1][1] + 1.0, text, h, anchor=anchor, role='text', view=view)


# ================================================================ 图框
add('sheet', RECT(BW[0], BW[1], BW[2] - BW[0], BW[3] - BW[1], 'thin'), name='frame.bleed')
add('sheet', RECT(FR[0], FR[1], FR[2] - FR[0], FR[3] - FR[1], 'thick'), name='frame.border')

# ================================================================ 主视图（全剖）
for sg in (1, -1):
    Y = lambda v, sg=sg: CY + sg * v
    tag = '上' if sg > 0 else '下'
    bore_edge = bore_r if sg > 0 else key_top
    ln(X0, Y(ra), X1, Y(ra), feat='tip.%s' % tag, desc='齿顶线（%s）' % tag, collect=True)
    ln(X0, Y(rf), X1, Y(rf), feat='root.%s' % tag, desc='齿根线（%s）' % tag, collect=True)
    ln(X0 - 2.5, Y(rr), X1 + 2.5, Y(rr), 'center', feat='pitch.%s' % tag,
       desc='分度线（%s，两端各伸出 2.5）' % tag)
    # 腹板与轮缘、轮毂连接处 R5（说明书 §4.1.5 / 技术要求第 1 条）：
    # 每个半剖面 4 处，切点都在腹板面上——轮缘侧 ycr、轮毂侧 ych
    ycr = Y(rim_in - R_F)
    ych = Y(hub_r + R_F)
    ln(X0, Y(rim_in), WEB0 - R_F, Y(rim_in), feat='rim.in.%s.L' % tag,
       desc='轮缘内表面（%s左段，止于圆角切点）' % tag, collect=True)
    ln(WEB1 + R_F, Y(rim_in), X1, Y(rim_in), feat='rim.in.%s.R' % tag,
       desc='轮缘内表面（%s右段，止于圆角切点）' % tag, collect=True)
    ln(X0, Y(hub_r), WEB0 - R_F, Y(hub_r), feat='hub.od.%s.L' % tag,
       desc='轮毂外圆（%s左段，止于圆角切点）' % tag, collect=True)
    ln(WEB1 + R_F, Y(hub_r), X1, Y(hub_r), feat='hub.od.%s.R' % tag,
       desc='轮毂外圆（%s右段，止于圆角切点）' % tag, collect=True)
    fLr = fillet_pts(WEB0, ycr, sg, -1)        # 轮缘侧·左（剖面填充边界采样）
    fRr = fillet_pts(WEB1, ycr, sg, +1)        # 轮缘侧·右
    fLh = fillet_pts(WEB0, ych, -sg, -1)       # 轮毂侧·左
    fRh = fillet_pts(WEB1, ych, -sg, +1)       # 轮毂侧·右
    for x0_, yc_, s_, side_, fname in (
            (WEB0, ycr, sg, -1, 'fillet.rim.L'),
            (WEB1, ycr, sg, +1, 'fillet.rim.R'),
            (WEB0, ych, -sg, -1, 'fillet.hub.L'),
            (WEB1, ych, -sg, +1, 'fillet.hub.R')):
        fillet_arc(x0_, yc_, s_, side_, view='main', name='%s.%s' % (fname, tag))
    ln(X0, Y(bore_edge), X0, Y(ra), feat='face.L.%s' % tag,
       desc='左端面竖线（%s：孔口→齿顶贯通，凹腔靠它封口）' % tag, collect=True)
    ln(X1, Y(bore_edge), X1, Y(ra), feat='face.R.%s' % tag,
       desc='右端面竖线（%s：孔口→齿顶贯通，凹腔靠它封口）' % tag, collect=True)
    ln(WEB0, ych, WEB0, ycr, feat='web.L.%s' % tag,
       desc='腹板左面（%s，两端止于圆角切点）' % tag, collect=True)
    ln(WEB1, ych, WEB1, ycr, feat='web.R.%s' % tag,
       desc='腹板右面（%s，两端止于圆角切点）' % tag, collect=True)
    ln(X0, Y(bore_edge), X1, Y(bore_edge), feat='bore.wall.%s' % tag,
       desc='孔壁/槽底母线（%s）' % tag, collect=True)
    # 一个半剖面的材料是连通的（轮毂+腹板+轮缘），凹腔是缺口；
    # 剖面线多边形沿四个圆角走，圆角处才不会留白月牙。
    hatch([(X0, Y(bore_edge)), (X1, Y(bore_edge)), (X1, Y(hub_r)), (WEB1 + R_F, Y(hub_r))]
          + fRh[::-1] + [(WEB1, ych), (WEB1, ycr)] + fRr
          + [(X1, Y(rim_in)), (X1, Y(rf)), (X0, Y(rf)), (X0, Y(rim_in))]
          + fLr[::-1] + [(WEB0, ycr), (WEB0, ych)] + fLh + [(X0, Y(hub_r))],
          name='hatch.%s' % tag)

ln(X0, CY - key_top, X0, CY + bore_r, feat='bore.mouth.L', desc='轴孔口竖线（左）', collect=True)
ln(X1, CY - key_top, X1, CY + bore_r, feat='bore.mouth.R', desc='轴孔口竖线（右）', collect=True)
ln(X0 - 4, CY, X1 + 4, CY, 'center', feat='axis.main', desc='轴线')

# ---- 左侧三个同轴直径（内小外大嵌套）


def phi_dim(xdim, r_, text, name):
    parts = [
        R('extension', elem=L(X0, CY + r_, xdim + 2, CY + r_, 'thin'), view='main', name=name),
        R('extension', elem=L(X0, CY - r_, xdim + 2, CY - r_, 'thin'), view='main', name=name),
        R('dimension', elem=L(xdim, CY - r_, xdim, CY + r_, 'thin'), view='main', name=name),
        R('arrow', elem=ARROW(xdim, CY + r_ - 3, xdim, CY + r_), view='main', name=name),
        R('arrow', elem=ARROW(xdim, CY - r_ + 3, xdim, CY - r_), view='main', name=name),
        R('dimension', elem=T(xdim - 1.0, CY, text, 3.5, rotate=-90), view='main', name=name),
    ]
    sh.add(G('dimension', *parts, name=name, view='main'))


phi_dim(94, rf, '(φ292.5)', 'd_f')
phi_dim(88, rr, 'φ300', 'd')
phi_dim(82, ra, 'φ306 h11', 'd_a')

# ---- 齿宽 72 h11（下方）
sh.add(G('dimension',
         R('extension', elem=L(X0, CY - ra - 2, X0, CY - ra - 17, 'thin'), view='main', name='b'),
         R('extension', elem=L(X1, CY - ra - 2, X1, CY - ra - 17, 'thin'), view='main', name='b'),
         R('dimension', elem=L(X0, CY - ra - 15, X1, CY - ra - 15, 'thin'), view='main', name='b'),
         R('arrow', elem=ARROW(X0 + 3, CY - ra - 15, X0, CY - ra - 15), view='main', name='b'),
         R('arrow', elem=ARROW(X1 - 3, CY - ra - 15, X1, CY - ra - 15), view='main', name='b'),
         R('dimension', elem=T(XC, CY - ra - 13.3, '72 h11', 3.5), view='main', name='b'),
         name='b', view='main'))

# ---- 腹板厚 21.6（上方）
sh.add(G('dimension',
         R('extension', elem=L(WEB0, CY + rim_in - R_F, WEB0, CY + ra + 14, 'thin'), view='main', name='web_t'),
         R('extension', elem=L(WEB1, CY + rim_in - R_F, WEB1, CY + ra + 14, 'thin'), view='main', name='web_t'),
         R('dimension', elem=L(WEB0, CY + ra + 12, WEB1, CY + ra + 12, 'thin'), view='main', name='web_t'),
         R('arrow', elem=ARROW(WEB0 + 2.4, CY + ra + 12, WEB0, CY + ra + 12), view='main', name='web_t'),
         R('arrow', elem=ARROW(WEB1 - 2.4, CY + ra + 12, WEB1, CY + ra + 12), view='main', name='web_t'),
         R('dimension', elem=T(XC, CY + ra + 13.7, '21.6', 3.5), view='main', name='web_t'),
         name='web_t', view='main'))

# ---- 轮毂外径 φ80（右侧竖标）
sh.add(G('dimension',
         R('extension', elem=L(X1 + 2, CY + hub_r, 150, CY + hub_r, 'thin'), view='main', name='hub_d'),
         R('extension', elem=L(X1 + 2, CY - hub_r, 150, CY - hub_r, 'thin'), view='main', name='hub_d'),
         R('dimension', elem=L(146, CY - hub_r, 146, CY + hub_r, 'thin'), view='main', name='hub_d'),
         R('arrow', elem=ARROW(146, CY + hub_r - 3, 146, CY + hub_r), view='main', name='hub_d'),
         R('arrow', elem=ARROW(146, CY - hub_r + 3, 146, CY - hub_r), view='main', name='hub_d'),
         R('dimension', elem=T(144.8, CY, 'φ80', 3.5, rotate=-90), view='main', name='hub_d'),
         name='hub_d', view='main'))

# ---- 轮缘内径 φ276.5：直径要跨轴线（上内表面→下内表面），不是量轮缘那一小段
sh.add(G('dimension',
         R('extension', elem=L(X1 + 2, CY + rim_in, 160, CY + rim_in, 'thin'), view='main', name='rim_d'),
         R('extension', elem=L(X1 + 2, CY - rim_in, 160, CY - rim_in, 'thin'), view='main', name='rim_d'),
         R('dimension', elem=L(157, CY - rim_in, 157, CY + rim_in, 'thin'), view='main', name='rim_d'),
         R('arrow', elem=ARROW(157, CY + rim_in - 3.0, 157, CY + rim_in), view='main', name='rim_d'),
         R('arrow', elem=ARROW(157, CY - rim_in + 3.0, 157, CY - rim_in), view='main', name='rim_d'),
         R('dimension', elem=T(155.8, CY, 'φ276.5', 3.5, rotate=-90), view='main', name='rim_d'),
         name='rim_d', view='main'))

# ---- 齿面 Ra1.6（下侧齿顶线上，符号朝下）
rough(104.0, CY - ra, '齿面 Ra1.6', 2.5, flip=True)

# ---- 端面 Ra3.2（右下端面，引出线）
leader([(X1 + 0.6, 79.0), (152.0, 71.0)], name='ra.face')
rough(152.0, 71.0, 'Ra3.2', 2.5)

# ---- 端面圆跳动 0.030 A
tol_frame(150.0, 236.0, ['↗', '0.030', 'A'], name='gdt.face')
leader([(150.0, 238.6), (X1 + 0.2, CY + ra - 1.2)], name='gdt.face')

# ================================================================ 端视图
cir(SX, CY, ra, feat='tip.circle', desc='齿顶圆 φ306')
cir(SX, CY, rr, 'center', feat='pitch.circle', desc='分度圆 φ300（细点画线）')
cir(SX, CY, rf, 'thin', feat='root.circle', desc='齿根圆 φ292.5（细实线）')
cir(SX, CY, rim_in, feat='rim.circle', desc='轮缘内圆 φ276.5')
cir(SX, CY, hub_r, feat='hub.circle', desc='轮毂外圆 φ80')

a_start = math.atan2(-hw, kw)
a_gap = 2 * (math.pi / 2 - math.atan2(hw, kw))
a_sweep = 2 * math.pi - a_gap
pts = [(SX + bore_r * math.cos(a_start + a_sweep * i / 180),
        CY + bore_r * math.sin(a_start + a_sweep * i / 180)) for i in range(181)]
for i in range(180):
    ln(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], view='left',
       name='bore.arc', feat='bore.arc' if i == 0 else None,
       desc='轴孔 φ50（槽口处断开）' if i == 0 else None, collect=(i == 0))
ln(SX - kw, CY - hw, SX - kw, CY - key_top, view='left', feat='key.slot.L', desc='键槽左壁', collect=True)
ln(SX + kw, CY - hw, SX + kw, CY - key_top, view='left', feat='key.slot.R', desc='键槽右壁', collect=True)
ln(SX - kw, CY - key_top, SX + kw, CY - key_top, view='left', feat='key.slot.bottom',
   desc='键槽槽底', collect=True)
ln(SX - ra - 9, CY, SX + ra + 9, CY, 'center', view='left', feat='axis.left', desc='端视图水平轴线')
ln(SX, CY - ra - 9, SX, CY + ra + 9, 'center', view='left', feat='axis.left.v', desc='端视图竖直轴线')

# ---- φ50 H7 引线
leader([(SX - bore_r * 0.707, CY + bore_r * 0.707), (SX - 36, CY + 30)], name='dim.bore', view='left')
txt(SX - 41.0, CY + 29.2, 'φ50 H7', 3.0, anchor='end', role='dimension', view='left', name='dim.bore')

# ---- 键槽宽 14 JS9（槽下方，箭头外置；数值让开中心线与轮毂圆）
sh.add(G('dimension',
         R('extension', elem=L(SX - kw, CY - key_top, SX - kw, CY - key_top - 7.5, 'thin'), view='left', name='key_b'),
         R('extension', elem=L(SX + kw, CY - key_top, SX + kw, CY - key_top - 7.5, 'thin'), view='left', name='key_b'),
         R('dimension', elem=L(SX - 9, CY - key_top - 5.5, SX + 9, CY - key_top - 5.5, 'thin'), view='left', name='key_b'),
         R('arrow', elem=ARROW(SX - 7.0, CY - key_top - 5.5, SX - kw, CY - key_top - 5.5, 2.6), view='left', name='key_b'),
         R('arrow', elem=ARROW(SX + 7.0, CY - key_top - 5.5, SX + kw, CY - key_top - 5.5, 2.6), view='left', name='key_b'),
         R('dimension', elem=T(SX + 1.6, CY - key_top - 10.8, '14 JS9', 2.8, anchor='start'), view='left', name='key_b'),
         name='key_b', view='left'))

# ---- 毂槽深 53.8 +0.2/0（45° 引线，斜标）
_dy = CY - key_top - 15.5
leader([(SX - kw, CY - key_top), (SX - 19, _dy), (SX - 27, _dy)], name='key_depth', view='left')
txt(SX - 25.4, _dy + 1.4, '53.8', 3.0, anchor='end', role='text', view='left', name='key_depth')
txt(SX - 25.0, _dy + 3.2, '+0.2', 1.9, anchor='start', role='text', view='left', name='key_depth')
txt(SX - 25.0, _dy + 0.4, '0', 1.9, anchor='start', role='text', view='left', name='key_depth')

# ---- 基准 A（孔壁；底边压在孔圆上、顶点朝孔腔）
_a = math.radians(300.0)
_ux, _uy = math.cos(_a), math.sin(_a)                       # 径向外法线
_th = math.asin(1.7 / bore_r)                               # 底边半张角（弦）
def _p(r_, ang):
    return (SX + r_ * math.cos(ang), CY + r_ * math.sin(ang))
_px, _py = _p(bore_r, _a)
_b1, _b2 = _p(bore_r, _a + _th), _p(bore_r, _a - _th)        # 底边两端都在孔圆上
add('datum', ('poly', dict(pts=[_b1, _b2, (SX + (bore_r - 3.0) * _ux, CY + (bore_r - 3.0) * _uy)],
                           style='thin', fill='solid')), view='left', name='datum.A')
_bx, _by = _px - 6.4 * _ux, _py - 6.4 * _uy
add('datum', L(SX + (bore_r - 3.0) * _ux, CY + (bore_r - 3.0) * _uy,
               _bx + 2.2 * _ux, _by + 2.2 * _uy, 'thin'), view='left', name='datum.A')
add('datum', RECT(_bx - 2.2, _by - 2.2, 4.4, 4.4, 'thin'), view='left', name='datum.A')
add('datum', T(_bx, _by - 0.8, 'A', 3.0), view='left', name='datum.A')

# ---- 孔壁 Ra1.6 / 齿顶圆 Ra3.2
leader([(SX + bore_r * math.cos(math.radians(38)), CY + bore_r * math.sin(math.radians(38))),
        (SX + 22.0, CY + 20.0)], name='ra.bore', view='left')
rough(SX + 22.0, CY + 20.0, 'Ra1.6', 2.5, view='left')
leader([(SX + ra * math.cos(math.radians(34)), CY + ra * math.sin(math.radians(34))),
        (SX + 95.0, CY + 53.0)], name='ra.tip', view='left')
rough(SX + 95.0, CY + 53.0, 'Ra3.2', 2.5, view='left')

# ---- 齿顶圆径向圆跳动 0.040 A
tol_frame(279.4, 250.0, ['↗', '0.040', 'A'], view='left', name='gdt.tip')
_yc = CY + math.sqrt(ra ** 2 - 10.0 ** 2)
leader([(290.0, 250.0), (290.0, _yc)], name='gdt.tip', view='left')

# ================================================================ 参数表（贴内框右上）
rows = [('项目', '代号', '数值'),
        ('模数', 'm', '3'), ('齿数', 'z', '100'), ('压力角', 'α', '20°'),
        ('齿顶高系数', 'h*a', '1'), ('顶隙系数', 'c*', '0.25'),
        ('变位系数', 'x', '0'), ('全齿高', 'h', '6.75'),
        ('齿宽', 'b', '72'), ('精度等级', '—', '8 GB/T 10095.1'),
        ('配对齿轮齿数', 'z1', '20'), ('齿轮副中心距', 'a', '180')]
TW, RH = 80.0, 4.8
TX = FR[2] - TW
TY = FR[3] - RH * len(rows)
C1, C2 = 29.0, 13.0
for i, (k, sym, val) in enumerate(rows):
    yy = TY + RH * (len(rows) - 1 - i)
    rect(TX, yy, TW, RH, 'thin', 'table-grid', 'table', name='table')
    ln(TX + C1, yy, TX + C1, yy + RH, 'thin', 'table-grid', 'table', name='table')
    ln(TX + C1 + C2, yy, TX + C1 + C2, yy + RH, 'thin', 'table-grid', 'table', name='table')
    add('table-grid', T(TX + C1 / 2, yy + 1.3, k, 2.3), view='table', name='table')
    add('table-grid', T(TX + C1 + C2 / 2, yy + 1.3, sym, 2.3), view='table', name='table')
    add('table-grid', T(TX + C1 + C2 + (TW - C1 - C2) / 2, yy + 1.3, val, 2.2), view='table',
        name='table')

# ================================================================ 技术要求
tech = ['未注倒角为 C1，未注圆角为 R2；腹板与轮缘、轮毂连接处圆角 R5；去除毛刺。',
        '45 钢调质，217~255 HBW（取 225 HBW），与小齿轮硬度差 30 HBW。',
        '齿轮按 GB/T 10095.1—2008 制造，8 级精度，齿面 Ra1.6，不得有磕碰、烧伤。',
        '未注公差按 GB/T 1804—m，未注粗糙度 Ra6.3。',
        '与轴配合后齿顶圆径向圆跳动不大于 0.040，端面圆跳动不大于 0.030。']
add('text', T(FR[0] + 4, 58.0, '技术要求', 4.0, anchor='start'), view='tech', name='tech.head')
for i, t in enumerate(tech):
    add('text', T(FR[0] + 4, 51.0 - i * 5.6, '%d. %s' % (i + 1, t), 2.6, anchor='start'),
        view='tech', name='tech.%d' % (i + 1))

# ================================================================ 第一角投影符号（8 元素）
_ax = 178.0
for (ax1, ay1, ax2, ay2) in ((0, -4, 13.0, -3), (13.0, -3, 13.0, 3), (13.0, 3, 0, 4), (0, 4, 0, -4)):
    add('projection-symbol', L(_ax + ax1, 22 + ay1, _ax + ax2, 22 + ay2, 'thin'), view='proj', name='proj')
add('projection-symbol', CIRCLE(_ax + 22.0, 22.0, 4.0, 'thin'), view='proj', name='proj')
add('projection-symbol', CIRCLE(_ax + 22.0, 22.0, 2.0, 'thin'), view='proj', name='proj')
add('projection-symbol', L(_ax - 2, 22, _ax + 28, 22, 'center'), view='proj', name='proj')
add('projection-symbol', L(_ax + 22.0, 15.0, _ax + 22.0, 29.0, 'center'), view='proj', name='proj')
add('text', T(_ax + 11.0, 12.0, '第一角投影', 2.2), view='proj', name='proj.label')

# ================================================================ 统一注法（右下、标题栏上方）
rough_rest(384.0, 60.0, 'Ra6.3')

# ================================================================ 标题栏 152×40（四行）
xl, xr, yb, yt = 258.0, 410.0, 10.0, 50.0
yb1, yb2, yb3 = 20.0, 29.5, 39.5
rect(xl, yb, xr - xl, yt - yb, 'thick', 'title-grid', 'title', name='title')
ln(xl, yb1, xr, yb1, 'thin', 'title-grid', 'title', name='title')
ln(xl, yb2, xr, yb2, 'thin', 'title-grid', 'title', name='title')
ln(314, yb3, xr, yb3, 'thin', 'title-grid', 'title', name='title')
for xx in (272, 296, 326):
    ln(xx, yb, xx, yb2, 'thin', 'title-grid', 'title', name='title')
for xx in (346, 368):
    ln(xx, yb1, xx, yb2, 'thin', 'title-grid', 'title', name='title')
for xx in (314, 336, 368):
    ln(xx, yb2, xx, yt, 'thin', 'title-grid', 'title', name='title')


def cell(x1_, x2_, y1_, y2_, s, h, dy=0.0):
    add('title-grid', T((x1_ + x2_) / 2, (y1_ + y2_) / 2 - 0.24 * h + dy, s, h), view='title',
        name='title')


cell(xl, 314, yb2, yt, '大齿轮', 5.0)
cell(314, 336, yb3, yt, '材料', 2.2)
cell(336, 368, yb3, yt, '45', 2.4)
cell(314, 336, yb2, yb3, '比例', 2.2)
cell(336, 368, yb2, yb3, '1:2', 2.8)
cell(368, xr, yb2, yb3, '图号', 2.2)
cell(368, xr, yb3, yt, 'KC-01', 3.2)
cell(xl, 272, yb1, yb2, '制图', 2.2)
cell(272, 296, yb1, yb2, designer(), 2.5)
cell(296, 326, yb1, yb2, '2026.12.23', 2.3)
cell(326, 346, yb1, yb2, '数量', 2.2)
cell(346, 368, yb1, yb2, '1', 2.6)
cell(368, xr, yb1, yb2, '共 1 页  第 1 页', 2.2)
cell(xl, 272, yb, yb1, '审核', 2.2)
cell(326, xr, yb, yb1, organization(), 3.0)

# ================================================================ 出图 + 要素清单
ap = argparse.ArgumentParser()
ap.add_argument('--out', default=None)
args = ap.parse_args()
out = args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), '大齿轮零件图.svg')
sh.write(out)

here = os.path.dirname(os.path.abspath(out))
json.dump({'图号': 'KC-01', '比例': S, '要素': FEATS},
          open(os.path.join(here, 'features.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('wrote %s（%d 图元，%d 条要素）' % (out, sh.count(), len(FEATS)))
if sh.missing:
    print('!! 缺 role 的图元 %d 个：%s' % (len(sh.missing), sh.missing[:5]))

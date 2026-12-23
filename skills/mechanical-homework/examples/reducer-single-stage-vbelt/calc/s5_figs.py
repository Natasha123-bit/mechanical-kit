# -*- coding: utf-8 -*-
"""s5：说明书四张插图（手写 SVG，1 单位 = 1 px，整幅按页宽缩放）。
图1 传动系统简图（单级：两轴一对齿轮）
图2 高速轴结构草图（齿轮轴，走 mech_frame.轴草图）
图3 低速轴结构草图（同上）
图4 低速轴力学模型 (a) 与内力图 (b)：M_H / M_V / M / T
"""
import sys, os, json, math
ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, 'mdkit_paths.py')) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
if not os.path.exists(os.path.join(ROOT, 'mdkit_paths.py')):
    ROOT = os.environ.get('MDKIT_HOME', os.getcwd())
if os.path.join(ROOT, 'draw') not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, 'draw'))
from gbdraw import Sheet
import mech_frame as mf

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(W, 'figs')
os.makedirs(FIG, exist_ok=True)
s1 = json.load(open(os.path.join(C, 's1.json')))
s2 = json.load(open(os.path.join(C, 's2.json')))
s3 = json.load(open(os.path.join(C, 's3.json')))
s4 = json.load(open(os.path.join(C, 's4.json')))
S = '#000'
FONT = 'STFangsong, FangSong, serif'


def head(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT}">')


def T(x, y, s, size=12, anchor='middle', rot=None):
    r = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{S}"{r}>{s}</text>')


def LN(x1, y1, x2, y2, w=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{S}" stroke-width="{w}"{d}/>'


def RC(x, y, w, h, wd=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{S}" '
            f'stroke-width="{wd}"{d}/>')


def ARROW(x1, y1, x2, y2, w=1.4, s=7.0):
    """实心箭头：(x1,y1)→(x2,y2)。"""
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - s * math.cos(ang), y2 - s * math.sin(ang)
    p1 = (x2, y2)
    p2 = (bx - s * 0.42 * math.sin(ang), by + s * 0.42 * math.cos(ang))
    p3 = (bx + s * 0.42 * math.sin(ang), by - s * 0.42 * math.cos(ang))
    return (LN(x1, y1, bx, by, w) +
            f'<polygon points="{p1[0]:.2f},{p1[1]:.2f} {p2[0]:.2f},{p2[1]:.2f} '
            f'{p3[0]:.2f},{p3[1]:.2f}" fill="{S}"/>')


def TRI(x, y, r=6):
    """固定铰支座三角。"""
    return (f'<polygon points="{x},{y} {x - r},{y + r * 1.6} {x + r},{y + r * 1.6}" '
            f'fill="none" stroke="{S}" stroke-width="1.4"/>' + LN(x - r, y + r * 1.6, x + r, y + r * 1.6, 1.4))


# ==================================================== 图1 传动系统简图
def fig1():
    p = [head(900, 700)]
    BX0, BX1, BY0, BY1 = 120, 690, 250, 470
    p.append(RC(BX0, BY0, BX1 - BX0, BY1 - BY0, 2.0))
    X1, X2 = 560, 460
    p.append(LN(X1, 108, X1, BY1))          # 高速轴：上端穿入大带轮，下端止于箱底
    p.append(LN(X2, BY0, X2, BY1 + 30))     # 低速轴：向下伸出接联轴器

    def 轴承(x, y):
        return LN(x - 9, y - 12, x - 9, y + 12, 1.7) + LN(x + 9, y - 12, x + 9, y + 12, 1.7)

    for x in (X1, X2):
        p.append(轴承(x, BY0))
        p.append(轴承(x, BY1))

    def 齿轮(xc, half, yc, hh):
        s = RC(xc - half, yc - hh, 2 * half, 2 * hh, 1.8)
        s += LN(xc - 8, yc - 8, xc + 8, yc + 8, 1.5)
        s += LN(xc - 8, yc + 8, xc + 8, yc - 8, 1.5)
        return s

    YG = 360
    p.append(齿轮(X1, 17, YG, 17))          # 小齿轮 d1=60（示意）
    p.append(齿轮(X2, 83, YG, 19))          # 大齿轮 d2=300（示意），节圆相切于 x=543
    # 带传动
    p.append(RC(X1 - 62, 108, 124, 42, 1.8))
    p.append(LN(X1 - 62, 108, X1 - 62, 150, 1.8))
    MX, MY = 800, 172
    p.append(RC(MX - 40, MY, 80, 106, 1.8))
    p.append(RC(MX - 26, MY - 22, 52, 22, 1.8))
    p.append(RC(MX - 26, MY + 106, 52, 22, 1.8))
    p.append(LN(MX, MY - 34, MX, MY + 140, 0.9, '12,5,2,5'))
    p.append(LN(MX, MY - 22, MX, 108, 1.9))
    p.append(RC(MX - 20, 108, 40, 42, 1.8))
    p.append(LN(MX - 20, 108, X1 + 62, 108, 1.9))
    p.append(LN(MX - 20, 150, X1 + 62, 150, 1.9))
    # 联轴器 + 卷筒
    p.append(RC(X2 - 26, 505, 52, 9, 1.8))
    p.append(RC(X2 - 26, 520, 52, 9, 1.8))
    p.append(LN(X2, 529, X2, 566, 1.9))
    p.append(RC(X2 - 62, 566, 124, 104, 1.8))
    p.append(LN(X2, 566, X2, 672, 0.9, '12,5,2,5'))

    def 标注(no, tx, ty, px, py):
        p.append(T(tx, ty, no, 21))
        p.append(LN(tx + (9 if tx < px else -9), ty - 7, px, py, 1.0))

    标注('1', 872, 152, MX + 40, MY + 40)
    标注('2', 706, 52, 690, 108)
    标注('3', 86, 196, 122, 262)
    标注('4', 214, 512, X2 - 26, 511)
    标注('5', 150, 616, X2 - 62, 618)
    p.append('</svg>')
    open(os.path.join(FIG, 'fig1.svg'), 'w', encoding='utf-8').write('\n'.join(p))


# ==================================================== 图2/图3 轴草图
def fig2():
    seg = s3['高速轴']['段表']
    段表, acc = [], 0.0
    for s in seg:
        x0, x1 = acc, acc + s['L']
        acc = x1
        if s['名称'] == '齿轮段':
            段表.append((x0, x1, s2['几何']['df1'], 'gear', (s2['几何']['da1'], s2['几何']['df1'])))
        else:
            段表.append((x0, x1, s['d'], 'cyl', ''))
    k = 0.55
    sh = Sheet(acc * k + 54, 84)
    bc = s3['高速轴']['轴承中心']
    mf.轴草图(sh, 段表, x0=20, y0=40, 比例=k, 齿顶圆=True, 字高=4.4, 标注字号=3.2,
              件号=[(bc[0], '左轴承 6207'), (bc[1], '右轴承 6207')])
    sh.write(os.path.join(FIG, 'fig2.svg'))


def fig3():
    seg = s3['低速轴']['段表']
    段表, acc = [], 0.0
    for s in seg:
        x0, x1 = acc, acc + s['L']
        acc = x1
        段表.append((x0, x1, s['d'], 'cyl', ''))
    k = 0.5
    sh = Sheet(acc * k + 62, 80)
    bc = s3['低速轴']['轴承中心']
    mf.轴草图(sh, 段表, x0=22, y0=42, 比例=k, 字高=4.4, 标注字号=3.2,
              件号=[(bc[0], '右轴承 6209'), (bc[1], '左轴承 6209')])
    sh.write(os.path.join(FIG, 'fig3.svg'))


# ==================================================== 图4(a) 力学模型（窄栏 55 mm，字号≥11）
def fig4a():
    d = s3['低速轴强度']
    L, a = d['L'], d['a']
    k = 1.45
    cw, ch = 250, 200
    xA = 26.0
    xB = xA + L * k
    xG = xA + a * k
    yB = 122.0
    p = [head(cw, ch)]
    p.append(LN(xA - 10, yB, xB + 10, yB, 1.6))
    TRI(xA, yB + 2, 6).replace('', '')
    p.append(f'<polygon points="{xA},{yB+2} {xA-6},{yB+11} {xA+6},{yB+11}" fill="none" stroke="{S}" stroke-width="1.2"/>')
    p.append(f'<polygon points="{xB},{yB+2} {xB-6},{yB+11} {xB+6},{yB+11}" fill="none" stroke="{S}" stroke-width="1.2"/>')
    p.append(LN(xA - 6, yB + 11, xA + 6, yB + 11, 1.2))
    p.append(LN(xB - 6, yB + 11, xB + 6, yB + 11, 1.2))
    p.append(T(xA - 13, yB + 8, 'A', 12))
    p.append(T(xA + 12, yB + 44, '接联轴器', 9, 'start'))
    p.append(T(xB + 13, yB + 8, 'B', 12))
    # 载荷
    p.append(ARROW(xG - 7, 70, xG - 7, yB - 3, 1.2, 5))
    p.append(ARROW(xG + 7, 70, xG + 7, yB - 3, 1.2, 5))
    p.append(T(xG - 7, 64, 'F<ts' + 'pan font-size="8" dy="3">t</ts' + 'pan>', 12))
    p.append(T(xG + 7, 64, 'F<ts' + 'pan font-size="8" dy="3">r</ts' + 'pan>', 12))
    # 支反力
    p.append(ARROW(xA, yB + 56, xA, yB + 13, 1.2, 5))
    p.append(ARROW(xB, yB + 56, xB, yB + 13, 1.2, 5))
    p.append(T(xA, yB + 68, 'R<ts' + 'pan font-size="8" dy="3">A</ts' + 'pan>', 12))
    p.append(T(xB, yB + 68, 'R<ts' + 'pan font-size="8" dy="3">B</ts' + 'pan>', 12))
    # 尺寸
    ydL = 48.0
    p.append(LN(xA, yB - 3, xA, ydL + 4, 0.7)); p.append(LN(xB, yB - 3, xB, ydL + 4, 0.7))
    p.append(ARROW(xA, ydL, xB, ydL, 0.8, 4)); p.append(ARROW(xB, ydL, xA, ydL, 0.8, 4))
    p.append(T(xA + (xB - xA) * 0.68, ydL - 4, f'L={L:.0f}', 11))
    ydA = 26.0
    p.append(LN(xA, ydL - 6, xA, ydA + 4, 0.7)); p.append(LN(xG, 70, xG, ydA + 4, 0.7))
    p.append(ARROW(xA, ydA, xG, ydA, 0.8, 4)); p.append(ARROW(xG, ydA, xA, ydA, 0.8, 4))
    p.append(T(xA + (xG - xA) * 0.42, ydA - 4, f'a={a:.0f}', 11))
    p.append('</svg>')
    open(os.path.join(FIG, 'fig4a.svg'), 'w', encoding='utf-8').write('\n'.join(p))


# ==================================================== 图4(b) 内力图（窄栏）
def fig4b():
    d = s3['低速轴强度']
    L, a = d['L'], d['a']
    MH, MV, M, Tq = d['MH'], d['MV'], d['M'], d['T']
    k = 1.35
    cw = 250
    x0 = 46.0
    x1 = x0 + L * k
    xg = x0 + a * k
    sM = 34.0 / M
    p = [head(cw, 252)]

    def tri(yb, val, lab):
        h = val * sM
        n = 44
        for i in range(1, n):
            xx = x0 + (x1 - x0) * i / n
            hh = val * (1 - abs(xx - xg) / (xg - x0)) * sM
            p.append(LN(xx, yb, xx, yb - hh, 0.4))
        p.append(f'<polygon points="{x0},{yb} {xg},{yb-h:.2f} {x1},{yb}" fill="none" stroke="{S}" stroke-width="1.3"/>')
        p.append(LN(x0, yb, x1, yb, 1.3))
        p.append(T(x0 - 4, yb + 4, lab, 12, 'end'))
        p.append(T(xg, yb - h - 5, f'{val/1000:.1f}', 11))
        p.append(LN(x0, yb, x0, yb + 6, 0.7)); p.append(LN(x1, yb, x1, yb + 6, 0.7))
        p.append(LN(xg, yb, xg, yb + 6, 0.7))

    tri(58.0, MH, 'M<ts' + 'pan font-size="8" dy="3">H</ts' + 'pan>')
    tri(122.0, MV, 'M<ts' + 'pan font-size="8" dy="3">V</ts' + 'pan>')
    tri(186.0, M, 'M')

    # 转矩图（另比例）：转矩自齿轮截面传至联轴器端（图左，即段Ⅰ侧），
    # 齿轮左侧到远端轴承之间无转矩，故 T 图只覆盖 x0~xg 半跨
    y4 = 244.0
    hT = 12.0
    p.append(RC(x0, y4 - hT, xg - x0, hT, 1.3))
    for i in range(1, 24):
        xx = x0 + (xg - x0) * i / 24
        p.append(LN(xx, y4, xx, y4 - hT, 0.4))
    p.append(LN(x0, y4, x1, y4, 1.3))
    p.append(LN(xg, y4 - hT - 3, xg, y4 + 5, 1.3))
    p.append(T(x0 - 4, y4 + 4, 'T', 12, 'end'))
    p.append(T((x0 + xg) / 2, y4 - hT - 5, f'{Tq/1000:.0f}', 11))
    p.append('</svg>')
    open(os.path.join(FIG, 'fig4b.svg'), 'w', encoding='utf-8').write('\n'.join(p))


fig1(); fig2(); fig3(); fig4a(); fig4b()
print('ok', sorted(os.listdir(FIG)))

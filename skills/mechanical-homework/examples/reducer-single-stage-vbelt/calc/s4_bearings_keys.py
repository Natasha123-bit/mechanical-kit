# -*- coding: utf-8 -*-
"""s4：轴承寿命、键校核、联轴器、箱体结构尺寸、润滑与密封。输入 s1~s3，输出 s4.json。"""
import sys, os, json, math
ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, 'mdkit_paths.py')) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
if not os.path.exists(os.path.join(ROOT, 'mdkit_paths.py')):
    ROOT = os.environ.get('MDKIT_HOME', os.getcwd())
for _p in (ROOT, os.path.join(ROOT, 'lib'), os.path.join(ROOT, 'lib', 'design'),
           os.path.join(ROOT, 'lib', 'handbook')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import bearing_r_ch06 as br
import key_ch06 as k6
import key_ch04 as k4
import coupling_ch08 as cp
import reducer_ch11 as rd
import lube_seal_ch07 as ls

W = os.path.dirname(os.path.abspath(__file__))
s1 = json.load(open(os.path.join(W, 's1.json')))
s2 = json.load(open(os.path.join(W, 's2.json')))
s3 = json.load(open(os.path.join(W, 's3.json')))
o = {}

TA = [x for x in s1['各轴'] if x['轴'] == 'Ⅰ'][0]
TB = [x for x in s1['各轴'] if x['轴'] == 'Ⅱ'][0]
n1, n2 = TA['n'], TB['n']
T1, T2 = TA['T'], TB['T']

# ---------------- 1. 轴承 ----------------
_D = {'6206': 30.0, '6207': 35.0, '6209': 45.0}

def 轴承(code):
    for r in br.表6_1_6200['data']:
        if r[0] == _D[code]:
            return dict(型号=code, d=r[0], D=r[1], B=r[2], Cr=r[7], C0r=r[8],
                        脂润滑=r[9], 油润滑=r[10])
    raise KeyError(code)

b_hi, b_lo = 轴承('6207'), 轴承('6209')
fd = 1.1          # 表13-6 无冲击或轻微冲击 1.0~1.2，取 1.1
Lh_req = 300 * 16 * 3
R1, R2 = s3['高速轴强度']['R1'], s3['高速轴强度']['R2']
P_hi = fd * max(R1, R2)
L10_hi = (10 ** 6 / (60 * n1)) * (b_hi['Cr'] * 1000 / P_hi) ** 3
R_lo = max(s3['低速轴强度']['FrA'], s3['低速轴强度']['FrB'])
P_lo = fd * R_lo
L10_lo = (10 ** 6 / (60 * n2)) * (b_lo['Cr'] * 1000 / P_lo) ** 3
# 对照：若高速轴用 6206
b206 = 轴承('6206')
L10_206 = (10 ** 6 / (60 * n1)) * (b206['Cr'] * 1000 / P_hi) ** 3
o['轴承'] = dict(fd=fd, Lh_req=Lh_req,
                高速轴=dict(**b_hi, Fr=R1, Fr2=R2, P=P_hi, L10h=L10_hi, dn=b_hi['d'] * n1,
                           静强度比=(b_hi['C0r'] * 1000) / (R1)),
                低速轴=dict(**b_lo, Fr=R_lo, P=P_lo, L10h=L10_lo, dn=b_lo['d'] * n2,
                           静强度比=(b_lo['C0r'] * 1000) / R_lo),
                对照6206=dict(**b206, P=P_hi, L10h=L10_206))

# ---------------- 2. 键 ----------------
keys = []
for tag, d, b, h, t, L, T in (
        ('高速轴—大带轮', 30.0, 8, 7, 4.0, 40, T1),
        ('低速轴—大齿轮', 50.0, 14, 9, 5.5, 63, T2),
        ('低速轴—联轴器', 40.0, 12, 8, 5.0, 80, T2)):
    l = L - b
    sp = 4 * T * 1000 / (d * h * l)
    keys.append(dict(位置=tag, d=d, b=b, h=h, t=t, t1=None, L=L, l=l, T=T, σp=sp,
                     标注=f'键 {b}×{h}×{L} GB/T 1096',
                     选型={kk: vv for kk, vv in k4.平键选型(d, 键长=L).items() if kk in ('b','h','t','t1','键长','键标记')}))
o['键'] = dict(表13_2_许用=k6.表6_2_许用挤压应力['data'], 许用=100.0, 列表=keys,
              公式='σ_p = 4T/(d·h·l)，A 型键工作长度 l = L − b（式6-1）')

# ---------------- 3. 联轴器 ----------------
KA_cp = 1.3
Tca = KA_cp * T2
sel = cp.弹性柱销联轴器(Tca)
o['联轴器'] = dict(KA=KA_cp, T=T2, Tca=Tca, 型号=sel['型号'], Tn=sel['公称转矩/(N·m)'],
                  许用转速=sel['许用转速/(r/min)'], 轴孔档=sel['各档明细'],
                  表号=sel['表号'], 页=sel['页'], 标准='GB/T 5014—2017',
                  轴孔=(40, 40), 孔长=112, 孔型='Y')

# ---------------- 4. 箱体 ----------------
a = s2['几何']['a']
box = rd.箱体结构尺寸(a=a, 形式='齿轮', 级数=1)
凸台20, 凸台16 = rd.凸台凸缘尺寸('M20'), rd.凸台凸缘尺寸('M16')
o['箱体'] = dict(a=a, 材料='HT200（铸造）', 结构='剖分式（沿轴线水平剖分）',
                δ=box['δ'], δ1=box['δ1'], b=box['b'], b1=box['b1'], b2=box['b2'],
                df=box['df'], df取='M20', 地脚数=box['n'],
                d1=box['d1螺栓'], d1取='M16', d2范围=box['d2范围'], d2取='M10',
                d3范围=box['d3范围'], d3取='M8', d4取='M6',
                销范围=box['d销范围'], 销取='M8',
                C1_20=凸台20['C1min'], C2_20=凸台20['C2min'],
                C1_16=凸台16['C1min'], C2_16=凸台16['C2min'],
                l1=(凸台16['C1min'] + 凸台16['C2min'] + 8),
                Δ1=5, Δ2=10, 肋厚=box['m'],
                凸台高=None, 轴承盖=dict(高速=rd.轴承盖尺寸(72), 低速=rd.轴承盖尺寸(85)),
                视孔盖=rd.视孔盖尺寸(a), 通气器=rd.通气器尺寸('通气罩', 18),
                内壁间距=s3['尺寸链']['L_w'])

# ---------------- 5. 润滑与密封 ----------------
v_g = s2['校核']['v']
dn_hi = b_hi['d'] * n1
dn_lo = b_lo['d'] * n2
o['润滑'] = dict(v_齿轮=v_g, σH=s2['校核']['σH'],
                 齿轮方式='浸油润滑（v<12 m/s；油面浸至大齿轮 1~2 个齿高且≥10 mm，不超过 1/3 齿高）',
                 油牌号='L-AN100 全损耗系统用油（GB/T 443—1989）',
                 油量=None,
                 轴承方式='脂润滑（dn 远小于 2×10⁵，且 v=0.93 m/s 时飞溅供油不足）',
                 润滑脂='ZL-3 锂基润滑脂（GB/T 7324）',
                 密封='毡圈油封（v<5 m/s）：高速轴毡圈 35、低速轴毡圈 45；轴承内侧设挡油环；剖分面涂 609 密封胶',
                 dn=(dn_hi, dn_lo))

json.dump(o, open(os.path.join(W, 's4.json'), 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(o, ensure_ascii=False, indent=1, default=str))

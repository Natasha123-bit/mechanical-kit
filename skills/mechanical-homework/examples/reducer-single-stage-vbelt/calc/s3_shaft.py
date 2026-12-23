# -*- coding: utf-8 -*-
"""s3：轴结构（尺寸链 → 段表）+ 低速轴/高速轴强度。输入 s1/s2.json，输出 s3.json。
尺寸链口径：按手册表 11-1 与常规装配关系，内壁 0 点起算，向外为正。
"""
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
import shaft_ch15 as sh
import reducer_ch11 as rd

W = os.path.dirname(os.path.abspath(__file__))
s1 = json.load(open(os.path.join(W, 's1.json')))
s2 = json.load(open(os.path.join(W, 's2.json')))
o = {}

# ---------------- 0. 已知 ----------------
b1, b2 = s2['几何']['b1'], s2['几何']['b2']          # 65 / 60
d1, d2 = s2['几何']['d1'], s2['几何']['d2']
da2 = s2['几何']['da2']
a_g = s2['几何']['a']
Ft, Fr = s2['校核']['Ft'], s2['校核']['Fr']
T1 = [x for x in s1['各轴'] if x['轴'] == 'Ⅰ'][0]['T'] * 1000.0
T2 = [x for x in s1['各轴'] if x['轴'] == 'Ⅱ'][0]['T'] * 1000.0
n1, n2 = s1['传动比']['n1'], s1['传动比']['n2']
Fp = s1['V带']['Fp']

# ---------------- 1. 箱体与跨距 ----------------
delta = 8.0            # 箱座/箱盖壁厚（表11-1，a=180）
Delta1 = 5.0           # 轴承内端面至箱体内壁距离
Delta2 = 10.0          # 齿轮端面至箱体内壁距离
l1 = 50.0              # 外箱壁至轴承座端面距离（C1+C2+(5~10)=22+20+8）
盖厚 = 10.0            # 凸缘式轴承盖凸缘厚（表11-10，D 70~100 档 b=10）
L_w = b1 + 2 * Delta2  # 内壁间距，由较宽的齿轮（小齿轮 b1）控制
B_hi, B_lo = 17.0, 19.0   # 6207 / 6209 宽度
L_hi = L_w + 2 * (Delta1 + B_hi / 2)
L_lo = L_w + 2 * (Delta1 + B_lo / 2)
o['尺寸链'] = dict(delta=delta, Delta1=Delta1, Delta2=Delta2, l1=l1, 盖厚=盖厚, L_w=L_w,
                  B_hi=B_hi, B_lo=B_lo, L_hi=L_hi, L_lo=L_lo,
                  说明='跨距 L = L_w + 2(Δ1 + B/2)；齿轮居中 → 力学模型 a = b = L/2')

# ---------------- 2. 高速轴段表 ----------------
g_带轮 = 48.0          # 大带轮轮毂宽
间隙_带 = 15.0          # 带轮内端面至轴承盖外端面
L2_hi = (delta + l1 + 盖厚 + 间隙_带) - (Delta1 + B_hi)   # 密封段：带轮内端面 → 左轴承外端面
seg_hi = [
    ('Ⅰ', '带轮段', 30.0, g_带轮, '与大带轮 φ30 配合，键 8×7×40；轴端挡圈 GB/T 891 贴轴端面压紧轮毂（M6 螺钉）'),
    ('Ⅱ', '密封段', 35.0, L2_hi, '毡圈 35 密封，穿过凸缘式透盖'),
    ('Ⅲ', '左轴承段', 35.0, B_hi, '深沟球轴承 6207（35×72×17）'),
    ('Ⅳ', '轴肩', 42.0, 15.0, '轴承内圈轴向定位'),
    ('Ⅴ', '齿轮段', None, b1, '小齿轮 m=3、z=20，d_a 66 / d_f 52.5，与轴一体'),
    ('Ⅵ', '轴肩', 42.0, 15.0, '右轴承内圈轴向定位'),
    ('Ⅶ', '右轴承段', 35.0, B_hi, '深沟球轴承 6207'),
    ('Ⅷ', '轴端', 30.0, 6.0, '缩入闷盖内腔 6 mm（盖凸台 b=8~10，不碰盖底）；闷盖压紧轴承外圈'),
]
# 轴肩长按装配链：齿轮端面距内壁 Δ2，轴承内端面距内壁 Δ1（外移）→ 轴肩长 = Δ2 + Δ1
肩长 = Delta2 + Delta1
seg_hi[3] = ('Ⅳ', '轴肩', 42.0, 肩长, '轴承内圈轴向定位，兼作齿轮左端面定位')
seg_hi = [(t, n, (s2['几何']['da1'] if d is None else d), L, note) for (t, n, d, L, note) in seg_hi]
L_hi_total = sum(x[3] for x in seg_hi)
# 轴承中心（自轴端 0 计）
xL_hi = seg_hi[0][3] + seg_hi[1][3] + B_hi / 2
xR_hi = L_hi_total - seg_hi[7][3] - B_hi / 2
o['高速轴'] = dict(段表=[dict(段=t, 名称=n, d=d, L=round(L, 1), 说明=note) for t, n, d, L, note in seg_hi],
                  总长=L_hi_total, 跨距=xR_hi - xL_hi, 轴承中心=(xL_hi, xR_hi),
                  带轮中心=seg_hi[0][3] / 2, 悬臂=xL_hi - seg_hi[0][3] / 2,
                  齿轮中心=xL_hi + (xR_hi - xL_hi) / 2,
                  材料='45 钢调质 255HBW（齿轮轴，与小齿轮同料）')

# ---------------- 3. 低速轴段表 ----------------
g_联 = 100.0           # LX3 Y 型轴孔长 112；轴伸取 100（轴端缩入孔内 12 mm）
间隙_联 = 10.0
L2_lo = (delta + l1 + 盖厚 + 间隙_联) - (Delta1 + B_lo)
套筒 = Delta2 + Delta1 - 0.0
seg_lo = [
    ('Ⅰ', '联轴器段', 40.0, g_联, '与 LX3 Y 型轴孔 φ40 配合，键 12×8×80；轴向由 φ45 轴肩定位（轴端缩入孔内 12 mm）'),
    ('Ⅱ', '密封段', 45.0, L2_lo, '毡圈 45 密封，穿过凸缘式透盖'),
    ('Ⅲ', '右轴承段', 45.0, B_lo, '深沟球轴承 6209（45×85×19）'),
    ('Ⅳ', '套筒段', 45.0, (L_w + 2 * Delta1 - b2) / 2, '套筒 φ45/φ54×17.5，顶住齿轮右端面与右轴承内圈'),
    ('Ⅴ', '齿轮段', 50.0, b2, '与大齿轮 φ50 H7/r6 配合，键 14×9×63'),
    # 齿轮孔 φ50：轴肩单边须 ≥3 mm 才能避开孔口 C1 与轴肩 R0.5；6209 的 da min=52 是下限，
    # 上限受内圈外径（约 57.5）约束，故取单级 φ56×17.5：齿轮侧净 1.5 mm、轴承侧 56<57.5 不碰内圈外缘
    ('Ⅵ', '轴肩', 56.0, (L_w + 2 * Delta1 - b2) / 2, '齿轮左端面与 6209 内圈轴向定位：单边 3 mm（净 1.5），R0.5'),
    ('Ⅶ', '左轴承段', 45.0, B_lo, '深沟球轴承 6209'),
    ('Ⅷ', '轴端', 42.0, 6.0, '缩入闷盖内腔 6 mm；闷盖压紧轴承外圈'),
]
L_lo_total = sum(x[3] for x in seg_lo)
xR_lo = seg_lo[0][3] + seg_lo[1][3] + B_lo / 2
xL_lo = L_lo_total - seg_lo[7][3] - B_lo / 2
o['低速轴'] = dict(段表=[dict(段=t, 名称=n, d=d, L=round(L, 1), 说明=note) for t, n, d, L, note in seg_lo],
                  总长=L_lo_total, 跨距=xL_lo - xR_lo, 轴承中心=(xR_lo, xL_lo),
                  联轴器中心=g_联 - 112.0 / 2, 悬臂=xR_lo - (g_联 - 112.0 / 2),
                  齿轮中心=(xL_lo + xR_lo) / 2, 材料='45 钢调质')

# ---------------- 4. 最小轴径校核（式15-2） ----------------
A0_45, A0_40Cr = sh.查表15_3_A0('45', 取='较小'), 97.0
P1 = [x for x in s1['各轴'] if x['轴'] == 'Ⅰ'][0]['P']
P2 = [x for x in s1['各轴'] if x['轴'] == 'Ⅱ'][0]['P']
d_hi = A0_45 * (P1 / n1) ** (1 / 3) * 1.05
d_lo = A0_45 * (P2 / n2) ** (1 / 3) * 1.05
o['最小轴径'] = dict(A0_45=A0_45,
                   高速轴=dict(计算=d_hi, 取=30.0, 说明='外伸端受带轮悬臂弯矩控制，结构取 φ30'),
                   低速轴=dict(计算=d_lo, 取=40.0, 说明='按联轴器标准轴孔取 φ40'),
                   表15_1_40Cr=sh.查表15_1_材料('40Cr', '调质', 毛坯直径=100.0),
                   表15_1_45=sh.查表15_1_材料('45', '调质', 毛坯直径=100.0))

# ---------------- 5. 低速轴内力与强度 ----------------
L, aa = o['低速轴']['跨距'], o['低速轴']['跨距'] / 2
bb = L - aa
RAH = Ft * bb / L
RBH = Ft - RAH
RAV = Fr * bb / L
RBV = Fr - RAV
MH = RAH * aa
MV = RAV * aa
M = math.hypot(MH, MV)
d_gear = 50.0
bk, tk = 14.0, 5.5
W_ = math.pi * d_gear ** 3 / 32 - bk * tk * (d_gear - tk) ** 2 / (2 * d_gear)
alpha = 0.6
sigma_ca = math.hypot(M, alpha * T2) / W_
o['低速轴强度'] = dict(L=L, a=aa, b=bb, Ft=Ft, Fr=Fr, RAH=RAH, RBH=RBH, RAV=RAV, RBV=RBV,
                     FrA=math.hypot(RAH, RAV), FrB=math.hypot(RBH, RBV),
                     MH=MH, MV=MV, M=M, T=T2, d=50.0, b_key=bk, t_key=tk, W=W_,
                     alpha=alpha, sigma_ca=sigma_ca, sigma_allow=60.0,
                     安全系数=60.0 / sigma_ca)
# 联轴器段（φ40，仅转矩）
d_cp = 40.0
W_cp = math.pi * d_cp ** 3 / 32 - 12 * 5.0 * (d_cp - 5.0) ** 2 / (2 * d_cp)
o['低速轴强度']['联轴器段'] = dict(d=d_cp, W=W_cp, sigma_ca=alpha * T2 / W_cp)

# ---------------- 6. 高速轴内力（供轴承） ----------------
Lh_, a_arm = o['高速轴']['跨距'], o['高速轴']['悬臂']
xh = Lh_ / 2
R1v = Fp * (Lh_ + a_arm) / Lh_ + Fr / 2
R2v = Fr / 2 - Fp * a_arm / Lh_
R1h = R2h = Ft / 2
R1, R2 = math.hypot(R1v, R1h), math.hypot(R2v, R2h)
Mh_gear = math.hypot(R1v * xh, R1h * xh)
Mh_bear = Fp * a_arm
W35 = math.pi * 35 ** 3 / 32
W52 = math.pi * (s2['几何']['df1']) ** 3 / 32
o['高速轴强度'] = dict(L=Lh_, a_arm=a_arm, Fp=Fp, Ft=Ft, Fr=Fr,
                     R1v=R1v, R2v=R2v, R1h=R1h, R1=R1, R2=R2,
                     M_齿轮=Mh_gear, M_轴承=Mh_bear,
                     sigma_轴承=math.hypot(Mh_bear, alpha * T1) / W35,
                     sigma_齿轮=math.hypot(Mh_gear, alpha * T1) / W52,
                     W35=W35, W52=W52, sigma_allow=70.0)

json.dump(o, open(os.path.join(W, 's3.json'), 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(o, ensure_ascii=False, indent=1, default=str))

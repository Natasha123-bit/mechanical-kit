# -*- coding: utf-8 -*-
"""s2：一级直齿圆柱齿轮传动（箱体内）——接触强度设计、弯曲强度校核、几何与结构。
输入 s1.json（T1、n1、i），输出 s2.json。公式与表值全部调 mdkit。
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
import gear_ch10 as g
import reducer_ch11 as rd

W = os.path.dirname(os.path.abspath(__file__))
s1 = json.load(open(os.path.join(W, 's1.json')))
T1 = [a for a in s1['各轴'] if a['轴'] == 'Ⅰ'][0]['T'] * 1000.0     # N·mm
n1 = s1['传动比']['n1']
u = s1['传动比']['i_gear']
Lh = 300 * 16 * 10

o = {}
o['输入'] = dict(T1_Nmm=T1, n1=n1, u=u, Lh=Lh, 精度=8, 齿型='直齿')

# ---------- 1. 材料与许用应力 ----------
o['材料'] = dict(
    小齿轮=dict(牌号='45', 热处理='调质', 硬度='217~255 HBW（取 255）', HBS=255.0,
             σB=g.表10_1_材料['45调质'][0], σS=g.表10_1_材料['45调质'][1]),
    大齿轮=dict(牌号='45', 热处理='调质', 硬度='217~255 HBW（取 225）', HBS=225.0,
             σB=g.表10_1_材料['45调质'][0], σS=g.表10_1_材料['45调质'][1]))
N1, N2 = 60 * n1 * 1 * Lh, 60 * (n1 / u) * 1 * Lh
KHN1, KHN2 = g.查图10_19_KHN(N1, 曲线=1), g.查图10_19_KHN(N2, 曲线=1)
KFN1, KFN2 = g.查图10_18_KFN(N1, 曲线=1), g.查图10_18_KFN(N2, 曲线=1)
# 图10-21c（接触）与图10-20c（弯曲）的取值口径：
#   1) 图10-21c 库内只有 240(45钢)/280(40Cr) 两个锚点连成的直线，定义域 240~280，225 不能外推；
#      大齿轮 225 HBW 沿用 240 的锚点值 550 MPa（图 10-21c 上 45 钢调质曲线在 200~250 HBW 段接近水平）。
#   2) 图10-20c 分“调质碳钢/调质合金钢”两带，45 钢属碳钢带（ML 线 σ=0.4H+224，印刷域 100~250）。
#      小齿轮 255 HBW 超出碳钢带印刷域 5 HBW，按 ML 线外推取 326 MPa（若走库默认 >250 会误判到合金带得 478）。
sHlim1 = g.查图10_21_sigmaHlim('调质钢', 255.0)      # 568.75（库值，240~280 域内插值）
sHlim2 = 550.0                                      # 沿用 240 HBW 锚点，不外推
sFlim1 = 0.4 * 255.0 + 224.0                        # 326.0（碳钢带 ML 线，外推 5 HBW）
sFlim2 = g.查图10_20_sigmaFlim('调质碳钢', 225.0)     # 314.0（库值，碳钢带域内）
SH, SF = 1.0, 1.4
sH1, sH2 = g.eq10_14(KHN1, sHlim1, SH), g.eq10_14(KHN2, sHlim2, SH)
sF1a, sF2a = g.eq10_14(KFN1, sFlim1, SF), g.eq10_14(KFN2, sFlim2, SF)
o['许用应力'] = dict(N1=N1, N2=N2, KHN=(KHN1, KHN2), KFN=(KFN1, KFN2),
                 σHlim=(sHlim1, sHlim2), σFlim=(sFlim1, sFlim2), SH=SH, SF=SF,
                 σH=(sH1, sH2), σH_取=min(sH1, sH2), σF=(sF1a, sF2a))

# ---------- 2. 按接触强度试算 ----------
KA = g.查表10_2_KA('均匀平稳', '电动机、均匀运转的蒸汽机、燃气轮机')
ZE = g.查表10_6_ZE('锻钢', '锻钢')
ZH = g.区域系数直齿(math.radians(20.0))
phi_d = 1.2
Zeps0 = 0.88
Kt = 1.3
d1t = g.eq10_11(Kt, T1, phi_d, u, ZH, ZE, Zeps0, min(sH1, sH2))
v_t = math.pi * d1t * n1 / 60000.0
b_t = phi_d * d1t
Ft_t = 2 * T1 / d1t
Kv = g.查图10_8_Kv(v_t, 8)
KHb = g.查表10_4_KHb('对称', 8, '软齿面', b=b_t, phi_d=phi_d)
KHa = g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, KA * Ft_t / b_t, 用于='接触')
KFa = g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, KA * Ft_t / b_t, 用于='弯曲')
KH = g.eq10_2(KA, Kv, KHa, KHb)
Z1_GUESS = 20                               # 试算阶段齿数未定，按 z1=20 估 b/h；试算值不进入最终校核
bh_t = b_t / (2.25 * (d1t / Z1_GUESS))      # 齿宽/齿高（h=2.25m），弯曲用
KFb = g.查图10_13_KFb(KHb, bh_t)            # 图10-13：K_Fβ 由 K_Hβ 与 b/h 查，不是直接取 K_Hβ
KF = g.eq10_2(KA, Kv, KFa, KFb)
o['试算'] = dict(KA=KA, ZE=ZE, ZH=ZH, phi_d=phi_d, Zeps0=Zeps0, Kt=Kt, d1t=d1t,
                v_t=v_t, b_t=b_t, Ft_t=Ft_t, Kv=Kv, KHb=KHb, KHa=KHa, KFa=KFa, KH=KH, KF=KF,
                KA_Ft_b=KA * Ft_t / b_t, bt=+0.0)
o['试算']['b/h'] = bh_t
o['试算']['KFb'] = KFb

# ---------- 3. 修正与几何 ----------
d1c = g.eq10_12(d1t, KH, Kt)
m_calc = d1c / 20.0
m = g.圆整标准模数(m_calc)
z1 = Z1_GUESS
z2 = round(z1 * u)
u_act = z2 / z1
d1, d2 = m * z1, m * z2
a = (d1 + d2) / 2.0
b2 = phi_d * d1
b1 = b2 + 5
ha, c = 1.0, 0.25
da1, da2 = d1 + 2 * ha * m, d2 + 2 * ha * m
df1, df2 = d1 - 2 * (ha + c) * m, d2 - 2 * (ha + c) * m
aa1 = g.齿顶圆压力角_直齿(z1, math.radians(20.0))
aa2 = g.齿顶圆压力角_直齿(z2, math.radians(20.0))
eps_a = g.端面重合度(z1, z2, math.radians(20.0), aa1, aa2)
Zeps = g.eq10_9(eps_a)
o['几何'] = dict(d1c=d1c, m_calc=m_calc, m=m, z1=z1, z2=z2, u_act=u_act,
                d1=d1, d2=d2, a=a, b1=b1, b2=b2, da1=da1, da2=da2,
                df1=df1, df2=df2, h=2.25 * m, p=math.pi * m,
                eps_a=eps_a, Zeps=Zeps, alpha_a1=math.degrees(aa1))

# ---------- 4. 校核 ----------
v = math.pi * d1 * n1 / 60000.0
Ft = 2 * T1 / d1
Cab = KA * Ft / b2
KHa2 = g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, Cab, 用于='接触')
KFa2 = g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, Cab, 用于='弯曲')
KH2 = g.eq10_2(KA, Kv, KHa2, KHb)
bh = b2 / (2.25 * m)                        # 校核用实际 b2 与 m
KFb2 = g.查图10_13_KFb(KHb, bh)
KF2 = g.eq10_2(KA, Kv, KFa2, KFb2)
sH = g.eq10_10(ZH, ZE, Zeps, KH2, T1, phi_d, d1, u_act)
YFa1, YSa1 = g.查表10_5_YFa_YSa(z1)
YFa2, YSa2 = g.查表10_5_YFa_YSa(z2)
Yeps = g.eq10_5(eps_a)
sF1 = g.eq10_6(KF2, T1, YFa1, YSa1, Yeps, phi_d, m, z1)
sF2 = g.eq10_6(KF2, T1, YFa2, YSa2, Yeps, phi_d, m, z1)
Frc = g.eq10_3(T1, d1, math.radians(20.0))
o['校核'] = dict(v=v, Ft=Ft, Fr=Frc.F_r, Fn=Frc.F_n, Cab=Cab, KHa=KHa2, KFa=KFa2,
                KHb=KHb, KFb=KFb2, bh=bh, KH=KH2, KF=KF2, σH=sH, σH_许=min(sH1, sH2),
                余量=(min(sH1, sH2) - sH) / min(sH1, sH2) * 100,
                YFa=(YFa1, YFa2), YSa=(YSa1, YSa2), Yeps=Yeps,
                σF=(sF1, sF2), σF_许=(sF1a, sF2a),
                弯曲余量=((sF1a - sF1) / sF1a * 100, (sF2a - sF2) / sF2a * 100))
o['许用值'] = dict(mn_req=g.eq10_20(KF2, T1, Yeps, 1.0, 0.0, phi_d, z1, YFa1, YSa1, sF1a) if False else None)

# ---------- 5. 结构与精度 ----------
d_轴_高速 = 30.0
e = (df1 - d_轴_高速) / 2 - 3.3
from_model = 't2=3.3（φ30 键 8×7 的毂槽深）'
o['结构'] = dict(小齿轮='齿轮轴（与高速轴做成一体，45 钢调质 255HBW）',
                e=e, 判据_2p5m=2.5 * m, 齿轮轴=bool(e <= 2.5 * m),
                大齿轮=rd.圆柱齿轮结构尺寸('腹板式', 50, da2, m, B=b2),
                大齿轮孔=50.0, 大齿轮键='键 14×9×63 GB/T 1096',
                精度等级=8, 精度标准='GB/T 10095.1—2008',
                表面粗糙度=dict(齿面='Ra1.6', 齿顶圆='Ra3.2', 轮毂孔='Ra1.6', 端面='Ra3.2'))

json.dump(o, open(os.path.join(W, 's2.json'), 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(o, ensure_ascii=False, indent=1, default=str))
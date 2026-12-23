# -*- coding: utf-8 -*-
"""设计前置参数（第 0 步，定稿版）：原始数据 → 电动机比选 → 总传动比与分配 → 各轴 P/n/T
→ 寿命制度 → 齿型/材料/精度 → V 带初定 → 齿轮预估 → 联轴器 → 轴径与轴承初选 → 箱体 → 润滑 → 键。

本步只定「开工前必须先定、后面全篇都要引用的量」；强度设计的正式计算在第 4 节重做，
本脚本里齿轮/带传动的结果是「预选值」，用来证明分配方案走得通、并给出预计尺寸。
表值与公式一律调 mdkit，不自造。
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
import belt_ch08 as belt
import motor_ch12 as motor
import gear_ch10 as g
import shaft_ch15 as sh
import coupling_ch08 as cp
import reducer_ch11 as rd
import key_ch04 as k4

R = {}
rad = math.radians
k9550 = 9.549e6
T_Nm = lambda P, n: k9550 * P / n / 1000.0

# ================= 1. 工作机 =================
F, v_out, D = 2400.0, 1.1, 350.0
T_w = F * D / 2000.0
n_w = 60 * 1000 * v_out / (math.pi * D)
P_w = F * v_out / 1000.0
R['工作机'] = dict(F=F, v=v_out, D=D, T_w=T_w, n_w=n_w, P_w=P_w)

# ================= 2. 效率与所需功率 =================
eta = dict(带=0.96, 齿轮=0.97, 轴承=0.99, 联轴器=0.99, 卷筒=0.96)
eta_total = eta['带'] * eta['齿轮'] * eta['轴承'] ** 2 * eta['联轴器'] * eta['卷筒']
P_d = P_w / eta_total
R['效率'] = dict(**eta, 总=eta_total, P_d=P_d, 容量储备系数_4kW=4.0 / P_d)

# ================= 3. 齿轮材料/许用应力（两方案共用） =================
t1, t2 = motor.表12_1_三系列技术数据, motor.表12_2_底脚无凸缘尺寸
HBS1, HBS2 = 255.0, 225.0   # 45 钢调质：小齿轮取上限 255，大齿轮 225（差 30）
S_H, S_F = 1.0, 1.4
KA = g.查表10_2_KA('均匀平稳', '电动机、均匀运转的蒸汽机、燃气轮机')
ZE = g.查表10_6_ZE('锻钢', '锻钢')
ZH = g.区域系数直齿(rad(20.0))
phi_d = 1.2


def 齿轮初算(T1_Nm, n1, u_nom, z1, Lh, 说明='', m_fix=None):
    """直齿软齿面预选：式10-11 试算 → 式10-12 修正 → 标准模数 → 式10-10/10-6 校核。"""
    T1 = T1_Nm * 1000.0
    KHN1 = g.查图10_19_KHN(60 * n1 * 1 * Lh, 曲线=1)
    KHN2 = g.查图10_19_KHN(60 * n1 / u_nom * 1 * Lh, 曲线=1)
    KFN1 = g.查图10_18_KFN(60 * n1 * 1 * Lh, 曲线=1)
    KFN2 = g.查图10_18_KFN(60 * n1 / u_nom * 1 * Lh, 曲线=1)
    # 图10-21c 库内只有 240/280 两锚点、域 240~280，225 沿用 240 锚点 550；
    # 图10-20c 45 钢属碳钢曲线（100~250），255 处沿 ML 线 σ=0.4H+224 取值 326。
    sHlim1 = g.查图10_21_sigmaHlim('调质钢', HBS1)
    sHlim2 = 550.0
    sFlim1 = 0.4 * HBS1 + 224.0
    sFlim2 = g.查图10_20_sigmaFlim('调质碳钢', HBS2)
    sH_all = min(g.eq10_14(KHN1, sHlim1, S_H), g.eq10_14(KHN2, sHlim2, S_H))
    sF_all1 = g.eq10_14(KFN1, sFlim1, S_F)
    sF_all2 = g.eq10_14(KFN2, sFlim2, S_F)
    d1t = g.eq10_11(1.3, T1, phi_d, u_nom, ZH, ZE, 0.88, sH_all)
    v_t = math.pi * d1t * n1 / 60000.0
    Kv = g.查图10_8_Kv(v_t, 8)
    b_t = phi_d * d1t
    KHb = g.查表10_4_KHb('对称', 8, '软齿面', b=b_t, phi_d=phi_d)
    Ft_t = 2 * T1 / d1t
    KHa = g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, KA * Ft_t / b_t, 用于='接触')
    KFa = g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, KA * Ft_t / b_t, 用于='弯曲')
    d1c = g.eq10_12(d1t, g.eq10_2(KA, Kv, KHa, KHb), 1.3)
    m_calc = d1c / z1
    m_n = m_fix if m_fix else g.圆整标准模数(m_calc)   # m_fix：圆整后若接触校核不过，按标准模数上跳一档
    z2 = round(z1 * u_nom)
    u = z2 / z1
    d1, d2 = m_n * z1, m_n * z2
    a = (d1 + d2) / 2.0
    b2, b1 = phi_d * d1, phi_d * d1 + 5
    aa1, aa2 = g.齿顶圆压力角_直齿(z1, rad(20.0)), g.齿顶圆压力角_直齿(z2, rad(20.0))
    eps_a = g.端面重合度(z1, z2, rad(20.0), aa1, aa2)
    Zeps = g.eq10_9(eps_a)
    v = math.pi * d1 * n1 / 60000.0
    Ft = 2 * T1 / d1
    Kab = KA * Ft / b2
    KH2 = g.eq10_2(KA, Kv, g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, Kab, 用于='接触'), KHb)
    KFb2 = g.查图10_13_KFb(KHb, b2 / (2.25 * m_n))   # 图10-13：弯曲用 K_Fβ，不是 K_Hβ
    KF2 = g.eq10_2(KA, Kv, g.查表10_3_Kα('非硬齿面', '直齿圆柱齿轮', 8, Kab, 用于='弯曲'), KFb2)
    sH = g.eq10_10(ZH, ZE, Zeps, KH2, T1, phi_d, d1, u)
    YFa1, YSa1 = g.查表10_5_YFa_YSa(z1)
    YFa2, YSa2 = g.查表10_5_YFa_YSa(z2)
    Yeps = g.eq10_5(eps_a)
    sF1 = g.eq10_6(KF2, T1, YFa1, YSa1, Yeps, phi_d, m_n, z1)
    sF2 = g.eq10_6(KF2, T1, YFa2, YSa2, Yeps, phi_d, m_n, z1)
    Frc = g.eq10_3(T1, d1, rad(20.0))
    return dict(说明=说明, T1=T1_Nm, n1=n1, u_nom=u_nom, z1=z1, z2=z2, u=u,
                sigmaHlim=(sHlim1, sHlim2), sigmaFlim=(round(sFlim1, 1), round(sFlim2, 1)),
                KHN=(round(KHN1, 3), round(KHN2, 3)), KFN=(round(KFN1, 3), round(KFN2, 3)),
                sH_allow=sH_all, sF_allow=(sF_all1, sF_all2),
                KA=KA, ZE=ZE, ZH=ZH, Kv=round(Kv, 4), KHb=round(KHb, 4),
                KH=round(KH2, 4), KF=round(KF2, 4), d1t=d1t, v_t=v_t, d1c=d1c, m_calc=m_calc,
                m=m_n, d1=d1, d2=d2, a=a, b1=b1, b2=b2,
                da1=d1 + 2 * m_n, da2=d2 + 2 * m_n,
                df1=d1 - 2.5 * m_n, df2=d2 - 2.5 * m_n,
                eps_a=round(eps_a, 4), Z_eps=round(Zeps, 4), Ft=round(Ft, 1), Fr=round(Frc.F_r, 1),
                sigmaH=round(sH, 1), 接触余量=round((sH_all - sH) / sH_all * 100, 1),
                YFa=(YFa1, YFa2), YSa=(YSa1, YSa2), Y_eps=round(Yeps, 4),
                sigmaF=(round(sF1, 1), round(sF2, 1)),
                弯曲余量=(round((sF_all1 - sF1) / sF_all1 * 100, 1), round((sF_all2 - sF2) / sF_all2 * 100, 1)),
                e_齿根到轴槽=round((d1 - 2.5 * m_n - 30.0) / 2 - 3.3, 2))


def 带初算(n_m, dd1, i_nom):
    KA_b = belt.查表8_8_工作情况系数KA('载荷变动小', '空、轻载启动', 16)
    Pca = belt.eq8_21(KA_b, 4.0)
    dd2 = belt.查表8_9_取标准直径('A', dd1 * i_nom * 0.99)
    v = math.pi * dd1 * n_m / 60000.0
    a0 = 450.0
    Ld0 = belt.eq8_22(a0, dd1, dd2)
    Ld, KL = belt.选表8_2_基准长度('A', Ld0)
    a = belt.eq8_23(a0, Ld, Ld0)
    alpha1 = belt.eq8_25(dd1, dd2, a)
    Kalpha = belt.查表8_6_包角修正系数(alpha1)
    P0 = belt.查表8_4_单根基本额定功率P0('A', dd1, n_m)
    dP0 = belt.查表8_5_额定功率增量ΔP0('A', dd2 / dd1, n_m)
    Pr = belt.eq8_19(P0, dP0, Kalpha, KL)
    z_calc = belt.eq8_26(Pca, Pr)
    z = belt.根数圆整(z_calc)
    q = belt.查表8_3_单位长度质量('A')
    F0 = belt.eq8_27(Kalpha, Pca, z, v, q)
    Fp = belt.eq8_31(z, F0, rad(alpha1))          # 式8-31 吃弧度
    return dict(带型='A', KA=KA_b, Pca=Pca, dd1=dd1, dd2=dd2, i=dd2 / (dd1 * 0.99),
                v=v, a0=a0, Ld0=Ld0, Ld=Ld, KL=KL, a=a, alpha1=alpha1, Kalpha=round(Kalpha, 4),
                P0=P0, dP0=dP0, Pr=round(Pr, 4), z_calc=round(z_calc, 3), z=z, q=q,
                F0=round(F0, 1), Fp=round(Fp, 1),
                中心距范围=(round(a - 0.015 * Ld, 1), round(a + 0.03 * Ld, 1)))


Lh = 300 * 16 * 10                      # 10 年、两班制、300 天/年
Lh_bearing = 300 * 16 * 3               # 大修期 3 年

# ================= 4. 电动机比选（两个方案各把带 + 齿轮算一遍） =================
plans = []
for pol, frame, n_m, i_belt_nom, dd1, u_gear, z1 in (
        (4, '112M', 1440.0, 4.0, 100.0, 6.0, 20),
        (6, '132M', 960.0, 3.2, 125.0, 5.0, 20)):
    mo = motor.y系列机座号选型(t1, 4.0, 极数=pol, 系列='YE3')
    ins = motor.y系列安装尺寸_底脚无凸缘(t2, frame, 极数=pol)
    bt = 带初算(n_m, dd1, i_belt_nom)
    n1 = n_m / bt['i']
    P1 = P_d * eta['带']
    gd = 齿轮初算(T_Nm(P1, n1), n1, u_gear, z1, Lh)
    if gd['接触余量'] < 0:      # 圆整模数过小导致接触不合格 → 上跳一档模数重算（课程设计常规做法）
        gd = 齿轮初算(T_Nm(P1, n1), n1, u_gear, z1, Lh, 说明='模数上跳一档',
                      m_fix=min(x for x in g.标准模数_第一系列 if x > gd['m'] + 1e-9))
    n2 = n1 / gd['u']
    plans.append(dict(
        极数=pol, 型号='YE3-' + mo['型号'], 机座号=frame, P=4.0, 同步转速=mo['同步转速/(r/min)'],
        n_m=n_m, 效率=float(mo['效率/%']), cos=float(mo['功率因数cosψ']),
        i_total=n_m / n_w, i_带=round(bt['i'], 3), i_齿=round(gd['u'], 3),
        n1=round(n1, 1), n2=round(n2, 2),
        带=bt, 齿轮=gd, 安装=dict(D=float(ins['D']), E=float(ins['E']), H=float(ins['H']),
                                A=float(ins['A']), B=float(ins['B']), K=float(ins['K'])),
        增速=round((math.pi * D * n2 / 60000.0 - v_out) / v_out * 100, 2)))
R['电动机比选'] = plans

SEL = plans[1]                                   # 选定 6 极
R['选定方案'] = dict(型号=SEL['型号'], 极数=SEL['极数'], 理由='两级传动比均在区间中部，齿根弯曲余量大')

# ================= 5. 传动比与各轴参数（选定方案） =================
bt, gd = SEL['带'], SEL['齿轮']
i_belt_act, i_gear = bt['i'], gd['u']
n1, n2 = SEL['n1'], SEL['n2']
P0 = P_d
P1 = P0 * eta['带']
P2 = P1 * eta['轴承'] * eta['齿轮']
P3 = P2 * eta['轴承'] * eta['联轴器']
P_out = P3 * eta['卷筒']
R['传动比'] = dict(i_total_nom=SEL['i_total'], i_带_nom=3.2, i_带_act=round(i_belt_act, 3),
                  i_齿=i_gear, i_total_act=round(i_belt_act * i_gear, 3),
                  误差_i=round((i_belt_act * i_gear - SEL['i_total']) / SEL['i_total'] * 100, 2),
                  n1=n1, n2=n2, v_act=round(math.pi * D * n2 / 60000.0, 4),
                  误差_v=SEL['增速'])
R['各轴'] = dict(
    电动机轴=dict(名称='0 轴（电动机轴）', P=round(P0, 3), n=SEL['n_m'], T=round(T_Nm(P0, SEL['n_m']), 2)),
    高速轴=dict(名称='Ⅰ 轴（减速器高速轴）', P=round(P1, 3), n=n1, T=round(T_Nm(P1, n1), 2)),
    低速轴=dict(名称='Ⅱ 轴（减速器低速轴）', P=round(P2, 3), n=n2, T=round(T_Nm(P2, n2), 2)),
    卷筒轴=dict(名称='Ⅲ 轴（卷筒轴）', P=round(P3, 3), n=n2, T=round(T_Nm(P3, n2), 2)),
    输出=dict(P=round(P_out, 4), 校核_Pw=P_w, 相对误差=round((P_out - P_w) / P_w * 100, 3)))
R['寿命'] = dict(班制_h=16, 年工作日=300, Lh=Lh, Lh_轴承=Lh_bearing,
                 N1=60 * n1 * 1 * Lh, N2=60 * n2 * 1 * Lh)
R['齿轮'] = gd
R['V带'] = bt

# ================= 6. 联轴器 =================
T2 = T_Nm(P2, n2)
KA_cp = 1.3
Tca = KA_cp * T2
cp_sel = cp.弹性柱销联轴器(Tca)
R['联轴器'] = dict(KA=KA_cp, T2=round(T2, 1), Tca=round(Tca, 1), 型号=cp_sel['型号'],
                   Tn=cp_sel['公称转矩/(N·m)'], 许用转速=cp_sel['许用转速/(r/min)'],
                   可选轴孔=[d['轴孔直径 d_1、d_2、d_z /mm'] for d in cp_sel['各档明细']],
                   表号=cp_sel['表号'], 页=cp_sel['页'])

# ================= 7. 轴径估算与轴承初选 =================
A0 = 103.0                                  # 表15-3，45 钢，取较小值（减速器轴弯矩较大）
A0_40Cr = 97.0
d1_min = A0_40Cr * (P1 / n1) ** (1 / 3) * 1.05     # 齿轮轴整轴 40Cr
d2_min = A0 * (P2 / n2) ** (1 / 3) * 1.05
R['轴径估算'] = dict(A0_45=A0, A0_40Cr=A0_40Cr, A0表值=sh.查表15_3_A0('45', 取='范围')['范围'],
                    d_高速轴_扭转估算=round(d1_min, 1), 取_高速轴外伸=30,
                    d_低速轴_扭转估算=round(d2_min, 1), 取_低速轴外伸=40,
                    说明='高速轴由带轮悬臂压轴力（Fp≈1.3 kN，悬臂≈100 mm）控制，结构取 φ30/φ35，非扭转估算值',
                    轴承=dict(高速轴='6207（d35×D72×B17，Cr=25.5 kN）',
                              低速轴='6209（d45×D85×B19，Cr=31.5 kN）'))

# ================= 8. 箱体 =================
box = rd.箱体结构尺寸(a=gd['a'], 形式='齿轮', 级数=1)
R['箱体'] = dict(a=gd['a'], δ=box['δ'], δ1=box['δ1'], b=box['b'], b1=box['b1'], b2=box['b2'],
                 df=round(box['df'], 2), 地脚数=box['n'], d1=round(box['d1螺栓'], 2),
                 d2范围=box['d2范围'], d3范围=box['d3范围'], 销范围=box['d销范围'],
                 Δ1最小=box['Δ1最小'], Δ2最小=box['Δ2最小'], 肋厚=box['m'])

# ================= 9. 润滑 =================
R['润滑'] = dict(齿轮v=round(gd['v_t'], 3), 齿轮方式='浸油润滑（v<12 m/s；油面浸至大齿轮 1~2 个齿高，≥10 mm）',
                 油牌号='L-AN100', 轴承方式='脂润滑（dn=%d ≪ 2×10⁵）' % (30 * n1), 润滑脂='ZL-3 锂基润滑脂',
                 密封='低速轴毡圈油封，轴承内侧挡油环')

# ================= 10. 键 =================
R['键'] = {t: {k: v for k, v in k4.平键选型(d, 键长=L).items() if k in ('b', 'h', 't', 't1', '键长', '键标记')}
           for t, d, L in (('高速轴—带轮', 30.0, 40.0),
                           ('低速轴—大齿轮', 50.0, 63.0), ('低速轴—联轴器', 40.0, 80.0))}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 's0_params.json')
with open(out, 'w') as f:
    json.dump(R, f, ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in R.items() if k not in ('电动机比选',)}, ensure_ascii=False, indent=1, default=str))
print('\n===== 比选 ====')
for p in plans:
    print({k: p[k] for k in ('极数', '型号', 'n_m', 'i_total', 'i_带', 'i_齿', 'n1', 'n2', '增速')})
    print('  带:', {k: p['带'][k] for k in ('dd1', 'dd2', 'v', 'a', 'alpha1', 'z', 'Fp')})
    print('  齿:', {k: p['齿轮'][k] for k in ('m', 'z1', 'z2', 'a', 'b2', 'sigmaH', 'sH_allow', 'sigmaF', 'sF_allow', '接触余量')})

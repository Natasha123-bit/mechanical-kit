# -*- coding: utf-8 -*-
"""s1：工作机 → 总效率 → 电动机 → 传动比 → 各轴 P/n/T → V 带传动（箱体外）。
表值/公式全部调 mdkit。输出 s1.json 供 s2~s5 与说明书取数。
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
import system_ch14 as sys14
import std_data_ch01 as sd

R = {}
rad = math.radians
K9550 = 9.549e6
Tof = lambda P, n: K9550 * P / n / 1000.0      # N·m

# ---------------- 1. 工作机 ----------------
F, v, D = 2400.0, 1.1, 350.0
n_w = 60 * 1000 * v / (math.pi * D)
P_w = F * v / 1000.0
T_w = F * D / 2000.0
R['工作机'] = dict(F=F, v=v, D=D, n_w=n_w, P_w=P_w, T_w=T_w)

# ---------------- 2. 效率（表1-5） ----------------
eta = dict(带=0.96, 齿轮=0.97, 轴承=0.99, 联轴器=0.99, 卷筒=0.96)
eta_total = sys14.总效率([eta['带'], eta['齿轮'], eta['轴承'], eta['轴承'], eta['联轴器'], eta['卷筒']])
P_d = P_w / eta_total
R['效率'] = dict(表值依据='表1-5：V带0.96、8级精度齿轮(油润滑)0.97、球轴承0.99/对、弹性联轴器0.99、卷筒0.96(手册常用值)',
                 **eta, 总=eta_total, P_d=P_d)

# ---------------- 3. 电动机 ----------------
t1, t2 = motor.表12_1_三系列技术数据, motor.表12_2_底脚无凸缘尺寸
mo = motor.y系列机座号选型(t1, 4.0, 极数=6, 系列='YE3')
ins = motor.y系列安装尺寸_底脚无凸缘(t2, '132M', 极数=6)
n_m = 960.0
R['电动机'] = dict(型号='YE3-' + mo['型号'], 机座号='132M', P_ed=4.0, n_m=n_m,
                  同步转速=mo['同步转速/(r/min)'], 效率=float(mo['效率/%']),
                  cos=float(mo['功率因数cosψ']), 接法=mo['接法'],
                  安装={k: ins[k] for k in ('A', 'B', 'C', 'K', 'H', 'D', 'E', 'F', 'G', 'AB')},
                  容量储备=4.0 / P_d)

# ---------------- 4. 传动比 ----------------
i_total_nom = n_m / n_w
dd1 = 125.0
dd2 = belt.查表8_9_取标准直径('A', dd1 * 3.2 * 0.99)
eps = 0.01
i_belt = dd2 / (dd1 * (1 - eps))
z1, z2 = 20, 100
i_gear = z2 / z1
i_total = i_belt * i_gear
n1 = n_m / i_belt
n2 = n1 / i_gear
v_act = math.pi * D * n2 / 60000.0
R['传动比'] = dict(i_total_nom=i_total_nom, i_belt_nom=3.2, i_belt=i_belt, i_gear=i_gear,
                  i_total=i_total, 误差=(i_total - i_total_nom) / i_total_nom * 100,
                  n1=n1, n2=n2, v_act=v_act, 误差_v=(v_act - v) / v * 100)

# ---------------- 5. 各轴 ----------------
P0 = P_d
P1 = P0 * eta['带']
P2 = P1 * eta['轴承'] * eta['齿轮']
P3 = P2 * eta['轴承'] * eta['联轴器']
P_out = P3 * eta['卷筒']
R['各轴'] = [dict(轴='0', 名称='电动机轴', P=P0, n=n_m, T=Tof(P0, n_m), i=None, eta=None),
             dict(轴='Ⅰ', 名称='高速轴', P=P1, n=n1, T=Tof(P1, n1), i=i_belt, eta=eta['带']),
             dict(轴='Ⅱ', 名称='低速轴', P=P2, n=n2, T=Tof(P2, n2), i=i_gear, eta=eta['轴承'] * eta['齿轮']),
             dict(轴='Ⅲ', 名称='卷筒轴', P=P3, n=n2, T=Tof(P3, n2), i=1.0, eta=eta['轴承'] * eta['联轴器'])]
R['闭合校核'] = dict(P_out=P_out, P_w=P_w, 误差=(P_out - P_w) / P_w * 100)

# ---------------- 6. V 带（A 型） ----------------
KA = belt.查表8_8_工作情况系数KA('载荷变动小', '空、轻载启动', 16)
Pca = belt.eq8_21(KA, R['电动机']['P_ed'])
v_b = math.pi * dd1 * n_m / 60000.0
a0 = 450.0
Ld0 = belt.eq8_22(a0, dd1, dd2)
Ld, KL = belt.选表8_2_基准长度('A', Ld0)
a = belt.eq8_23(a0, Ld, Ld0)
a_range = belt.eq8_24(a, Ld)
alpha1 = belt.eq8_25(dd1, dd2, a)
Kalpha = belt.查表8_6_包角修正系数(alpha1)
P0b = belt.查表8_4_单根基本额定功率P0('A', dd1, n_m)
dP0 = belt.查表8_5_额定功率增量ΔP0('A', dd2 / dd1, n_m)
Pr = belt.eq8_19(P0b, dP0, Kalpha, KL)
z_calc = belt.eq8_26(Pca, Pr)
z = belt.根数圆整(z_calc)
q = belt.查表8_3_单位长度质量('A')
F0 = belt.eq8_27(Kalpha, Pca, z, v_b, q)
Fp = belt.eq8_31(z, F0, rad(alpha1))
dF0 = belt.查表8_10_初拉力增量ΔF0('A')
F0_test = belt.eq8_28(F0, dF0) if hasattr(belt, 'eq8_28') else None
截面 = belt.查表8_1_截面尺寸('A')
槽 = belt.查表8_11_轮槽截面尺寸('A')
R['V带'] = dict(KA=KA, Pca=Pca, 带型='A', 截面=截面, dd1=dd1, dd2=dd2, i=i_belt,
                v=v_b, a0=a0, Ld0=Ld0, Ld=Ld, KL=KL, a=a, 中心距范围=a_range,
                alpha1=alpha1, Kalpha=Kalpha, P0=P0b, dP0=dP0, Pr=Pr, z_calc=z_calc, z=z,
                q=q, F0=F0, dF0=dF0, Fp=Fp, 测定力=F0_test, 轮槽=槽,
                大带轮宽=(z - 1) * 15 + 2 * 9 if z else None,
                带速上限=25.0,
                带轮结构=dict(小='实心式（电机轴 φ38，d_d1=125）', 大='腹板式（孔 φ30，轮缘宽 48）'))

# 带轮 轮毂/结构尺寸（手册 表 8-11 轮槽 + 常规结构）
R['V带']['小带轮'] = dict(d_d=dd1, 孔=38.0, 轮缘宽=(z - 1) * 15 + 2 * 9, 型式='实心式')
R['V带']['大带轮'] = dict(d_d=dd2, 孔=30.0, 轮缘宽=(z - 1) * 15 + 2 * 9, 型式='腹板式',
                        D1=None, 轮毂长=48)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 's1.json')
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1, default=str)
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))

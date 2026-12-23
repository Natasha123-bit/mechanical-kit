#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11-3 普通圆柱蜗杆传动设计 —— 全部数值走 worm_ch11 公式库，输出 calc.json。"""
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in (HERE, *HERE.parents) if (p / "mdkit_paths.py").exists()),
            Path(os.environ.get("MDKIT_HOME", Path.cwd())))
sys.path.insert(0, str(ROOT / "lib" / "design"))
import worm_ch11 as w  # noqa: E402

# ---------------- 已知 ----------------
P1 = 5.0          # kW
n1 = 960.0        # r/min
i_req = 23.0
days, hours, years = 300, 8, 7
Lh = days * hours * years          # 16800 h
j = 1

# ---------------- 选型与材料 ----------------
z1 = 2
z2 = int(round(i_req * z1))
n2 = n1 / i_req
i = z2 / z1
u = w.齿数比(z1, z2)
assert z2 == 46 and 29 <= z2 <= 61

# ---------------- 接触强度设计 ----------------
eta0 = 0.80
T2_trial = w.蜗轮转矩(P1, n1, i, eta0)
KA = w.查表11_5_KA("I")           # 电动机驱动、载荷平稳（工作类型 I）
Kbeta = 1.0                        # 载荷平稳
Kv = 1.05                         # v2<3 m/s，取 1.0~1.1 中值偏上
K = w.载荷系数(KA, Kbeta, Kv)

N = w.应力循环次数(j, n2, Lh)
KHN = w.寿命系数接触(N)
sH_prime = w.查表11_7_σH基本("ZCuSn10P1", "金属模铸造", True)
sH_allow = w.许用接触应力(KHN, sH_prime)
m2d1_req = w.eq11_10(K, T2_trial, z2, sH_allow)
m, d1 = w.查表11_1_按m2d1(m2d1_req, z1)
row = w.查表11_1_基本参数(m, d1, z1)
q = row["q"]
gamma = w.导程角(z1, q)
gamma_deg = w.度(gamma)

# ---------------- 几何尺寸 ----------------
d2 = w.蜗轮分度圆直径(m, z2)
a = w.中心距(d1, d2)
da1 = w.蜗杆齿顶圆直径(d1, m)
df1 = w.蜗杆齿根圆直径(d1, m)
da2 = w.蜗轮喉圆直径(d2, m)
df2 = w.蜗轮齿根圆直径(d2, m)
rg2 = w.蜗轮咽喉母圆半径(a, da2)
pa = w.轴向齿距(m)
pz = math.pi * m * z1
b2_limit = 0.75 * da1
b2 = 50.0
assert b2 <= b2_limit

# ---------------- 弯曲校核 ----------------
zv2 = w.当量齿数(z2, gamma)
YFa2 = w.查表11_8_YFa2(zv2)
Ybeta = w.螺旋角影响系数(gamma_deg)
KFN = w.寿命系数弯曲(N)
sF_prime = w.查表11_9_σF基本("ZCuSn10P1", "金属模铸造", "单侧")
sF_allow = w.许用弯曲应力(KFN, sF_prime)
sigmaF_trial = w.eq11_11(K, T2_trial, d1, d2, m, YFa2, Ybeta)

# ---------------- 效率迭代 ----------------
vs = w.eq11_20(d1, n1, gamma)
fv, phiv_deg = w.查表11_18_fv_phiv(vs, "锡青铜", "≥45HRC")
phiv = w.弧度(phiv_deg)
eta = w.eq11_18a(gamma, phiv, 0.95)
T2 = w.蜗轮转矩(P1, n1, i, eta)
sigmaH = w.eq11_9(K, T2, d1, m, z2)
sigmaF = w.eq11_11(K, T2, d1, d2, m, YFa2, Ybeta)
m2d1_req_final = w.eq11_10(K, T2, z2, sH_allow)
assert sigmaH <= sH_allow and sigmaF <= sF_allow
assert row["m2d1"] >= m2d1_req_final

# ---------------- 热平衡 ----------------
ta, t0_max, alpha_d = 20.0, 80.0, 15.0
Ps = 1000.0 * P1 * (1 - eta)                    # W
S_req = w.eq11_22(P1, eta, alpha_d, t0_max, ta)
S_box = 0.60                                     # 按箱体外形粗估（未加散热片）
t0_nat = w.eq11_21(ta, P1, eta, alpha_d, S_box)
alpha_fan = 25.0
t0_fan = w.eq11_21(ta, P1, eta, alpha_fan, S_box)
assert t0_fan < t0_max

# ---------------- 受力 ----------------
T1 = 9.55e6 * P1 / n1
Ft1 = w.eq11_5(T1, d1)
Fa2 = Ft1
Ft2 = w.eq11_6(T2, d2)
Fa1 = Ft2
Fr1 = w.eq11_7(Ft2, math.radians(20.0))
Fr2 = Fr1
Fn = w.eq11_8(T2, d2, math.radians(20.0), gamma)

# ---------------- 蜗轮结构（齿圈式） ----------------
P2 = P1 * eta
C_shaft = 112.0
dmin = C_shaft * (P2 / n2) ** (1 / 3)
dkey = dmin * 1.05
bore = 55.0
key_b, key_h, key_t1, key_t2 = 16.0, 10.0, 5.0, 4.3   # GB/T 1095: 50<d<=58
key_depth = bore + key_t2
rim_bore = 250.0
C_rim = (df2 - rim_bore) / 2
land = 10.0
hub_d, hub_L, web_t = 90.0, 55.0, 16.0
hole_d, hole_n, hole_pc = 40.0, 6, 170.0
core_rim_in = rim_bore / 2 - land
hole_R = hole_pc / 2
hole_clr_in = hole_R - hole_d / 2 - hub_d / 2
hole_clr_out = core_rim_in - (hole_R + hole_d / 2)
screw = "4×M8"
screw_pc = 245.0
key_wall = (hub_d - key_depth) / 2
web_ok = web_t < b2
hub_ok = hub_L >= b2

out = {
    "题目": "11-3 普通圆柱蜗杆传动设计",
    "已知": {"P1_kW": P1, "n1_rpm": n1, "i": i_req, "Lh_h": Lh,
             "days": days, "hours_per_day": hours, "years": years,
             "worm": "20Cr 渗碳淬火 ≥58 HRC", "wheel": "ZCuSn10P1 金属模铸造"},
    "类型": "ZI 渐开线蜗杆；8 GB/T 10089—2018",
    "P1": P1, "n1": n1, "Lh": Lh, "z1": z1, "z2": z2, "i": i, "u": u, "n2": n2,
    "eta0": eta0, "T2_trial": T2_trial, "KA": KA, "Kbeta": Kbeta, "Kv": Kv, "K": K,
    "N": N, "KHN": KHN, "sH_prime": sH_prime, "sH_allow": sH_allow,
    "m2d1_req": m2d1_req, "m": m, "d1": d1, "q": q, "m2d1_std": row["m2d1"],
    "gamma_deg": gamma_deg, "gamma_str": row["gamma"],
    "d2": d2, "a": a, "da1": da1, "df1": df1, "da2": da2, "df2": df2, "rg2": rg2,
    "pa": pa, "pz": pz, "b2_limit": b2_limit, "b2": b2,
    "zv2": zv2, "YFa2": YFa2, "Ybeta": Ybeta, "KFN": KFN,
    "sF_prime": sF_prime, "sF_allow": sF_allow, "sigmaF_trial": sigmaF_trial,
    "vs": vs, "fv": fv, "phiv_deg": phiv_deg, "eta": eta, "T2": T2,
    "sigmaH": sigmaH, "sigmaH_ratio": sigmaH / sH_allow,
    "sigmaF": sigmaF, "sigmaF_ratio": sigmaF / sF_allow,
    "m2d1_req_final": m2d1_req_final,
    "thermal": {"ta": ta, "t0_max": t0_max, "alpha_d": alpha_d, "Ps_W": Ps,
                "S_req_m2": S_req, "S_box_m2": S_box, "t0_nat_C": t0_nat,
                "alpha_fan": alpha_fan, "t0_fan_C": t0_fan},
    "forces": {"T1": T1, "Ft1": Ft1, "Fa2": Fa2, "Ft2": Ft2, "Fa1": Fa1,
               "Fr1": Fr1, "Fr2": Fr2, "Fn": Fn},
    "structure": {"type": "齿圈式（ZCuSn10P1 齿圈 + HT150 轮芯）",
                  "rim_bore": rim_bore, "rim_fit": "φ250 H7/r6", "C_rim": C_rim,
                  "land": land, "hub_d": hub_d, "hub_L": hub_L, "web_t": web_t,
                  "bore": bore, "bore_fit": "φ55 H7", "key_b": key_b, "key_h": key_h,
                  "key_t1": key_t1, "key_t2": key_t2, "key_depth": key_depth,
                  "key_wall": key_wall, "hole_d": hole_d, "hole_n": hole_n,
                  "hole_pc": hole_pc, "hole_clr_in": hole_clr_in,
                  "hole_clr_out": hole_clr_out, "screw": screw, "screw_pc": screw_pc,
                  "P2_kW": P2, "dmin": dmin, "dkey": dkey,
                  "web_ok": web_ok, "hub_ok": hub_ok, "protrusion": (hub_L - b2) / 2},
    # ---- 图检计算书契约（charter/calc.schema.md） ----
    "零件": {"名称": "蜗轮", "图号": "11-3-02", "比例": "1:2.5",
             "材料": "ZCuSn10P1（齿圈）/HT150（轮芯）"},
    "输入": {
        "几何": {"齿廓类型": "渐开线", "m": m, "z": z2, "alpha": 20.0,
                 "ha_star": 1.0, "c_star": 0.2, "x": 0.0, "b": b2},
        "结构": {"形式": "齿圈式", "bore": bore, "hub_d": hub_d, "hub_l": hub_L,
                 "rim_t": C_rim, "web_t": web_t, "hole_d": hole_d, "hole_n": hole_n,
                 "hole_phase_deg": 30.0, "rim_bore": rim_bore, "land": land},
        "精度": {"grade": 8, "grade_txt": "8 GB/T 10089—2018", "ra_tooth": 1.6,
                 "齿顶圆公差带": "h11", "轴孔公差带": "H7",
                 "键槽": "16 JS9 / 59.3 +0.2/0"},
    },
    "派生": {"d": d2, "da": da2, "df": df2, "h": 2.2 * m, "rim_d": rim_bore,
             "hole_Rc": hole_R / 1.0, "key_depth": key_depth,
             "hole_clr_in": hole_clr_in, "hole_clr_out": hole_clr_out,
             "protrusion": (hub_L - b2) / 2},
    "键": {"蜗轮毂": {"位置": "蜗轮毂", "d": bore, "b": key_b, "h": key_h,
                      "t1": key_t1, "t2": key_t2, "L": hub_L,
                      "标记": "键 16×10×50 GB/T 1096", "键槽": "59.3 +0.2/0"}},
    "材料45": {"材料": "ZCuSn10P1", "热处理": "金属模铸造",
               "轮芯": "HT150", "配合": "φ250 H7/r6 过盈压装"},
    "表值出处": {
        "K_A": "表11-5 工作类型 I（均匀、无冲击）K_A=1.0",
        "σH′": "表11-7 10-1 锡青铜/金属模铸造/>45HRC = 268 MPa",
        "m,d1": "表11-1 z1=2，m²d1=2500.5≥2086.4 的最小标准行：m=6.3, d1=63",
        "YFa2": "表11-8 按 zv2=48.79 内插",
        "σF′": "表11-9 10-1 锡青铜/金属模铸造/单侧 = 56 MPa",
        "fv,φv": "表11-18 按 vs=3.229 m/s 插值",
        "键": "GB/T 1095—2003 50<d≤58：b=16, h=10, t1=5.0, t2=4.3",
    },
}
(HERE / "calc.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("m", "d1", "z2", "d2", "a", "da2", "df2", "eta",
                                      "sigmaH", "sH_allow", "sigmaF", "sF_allow",
                                      "m2d1_req_final", "m2d1_std")}, ensure_ascii=False, indent=2))
print("S_req=%.4f m2, t0_nat=%.2f C, t0_fan=%.2f C" % (S_req, t0_nat, t0_fan))

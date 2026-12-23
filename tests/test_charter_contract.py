#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""charter 契约回归：C8 碎线判据、齿轮「不适用」状态、P-13 键宽契约。

纯函数/规则级测试，不依赖浏览器与本地字体。
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib.drawing.charter.check_contract import audit             # noqa: E402
from lib.drawing.charter.check_rules import PART_NA, make_ctx, run  # noqa: E402
from lib.drawing.charter.part.gear import p13                    # noqa: E402

FIX = ROOT / "lib" / "drawing" / "charter" / "fixtures"


def _audit_status(rows):
    res, _stat = audit(rows)
    return {r[0]: (r[3], r[4]) for r in res}


def test_c8_only_outline_roles():
    """C8 只对轮廓类角色生效：61 条 hatch 不触发，61 条 outline 仍触发。"""
    hatch_rows = [("line", {"data-role": "hatch", "data-name": "h"}) for _ in range(61)]
    st, ev = _audit_status(hatch_rows)["C8"]
    assert st == "通过", (st, ev)

    outline_rows = [("line", {"data-role": "outline", "data-name": "o"}) for _ in range(61)]
    st, ev = _audit_status(outline_rows)["C8"]
    assert st == "警示" and "outline: line×61" in ev, (st, ev)


def test_gear_na_rules():
    """--part gear 时 L1-06/L1-11/L2-14 显式判「不适用」并带理由。"""
    rows = run(FIX / "齿轮零件图.svg", FIX / "齿轮_calc.json", "CS1-01", None,
               FIX / "齿轮_features.json", part="gear")
    got = {r[0]: (r[4], r[5]) for r in rows}
    for rid, reason in PART_NA["gear"].items():
        assert got[rid] == ("不适用", reason), (rid, got[rid])
    plain = {r[0]: r[4] for r in run(
        FIX / "齿轮零件图.svg", FIX / "齿轮_calc.json", "CS1-01", None,
        FIX / "齿轮_features.json")}
    for rid in PART_NA["gear"]:
        assert plain[rid] == "未检查", (rid, plain[rid])


def _p13_status(svg_text, calc):
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        svg = tmp / "t.svg"
        svg.write_text(svg_text, encoding="utf-8")
        calc_path = tmp / "calc.json"
        calc_path.write_text(json.dumps(calc, ensure_ascii=False), encoding="utf-8")
        ctx = make_ctx(svg, calc_path)
        return p13(ctx)


def _svg(texts):
    body = "".join(
        '<text x="10" y="%d" class="txt" data-role="dimension" data-name="d">%s</text>'
        % (10 + i * 10, t) for i, t in enumerate(texts))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" '
            'viewBox="0 0 420 297">%s</svg>' % body)


def test_p13_key_width_contract():
    """P-13 线性集纳入 键.*.b：标了通过、标错不通过、漏标警示。"""
    calc = {
        "输入": {"几何": {"b": 72.0}, "结构": {"hub_l": 72.0, "web_t": 21.6}},
        "派生": {"d": 300.0},
        "键": {"低速轴—大齿轮": {"b": 14.0}, "说明": "顶层标量应被忽略"},
    }
    st, ev = _p13_status(_svg(["φ300", "14 JS9", "72 h11", "21.6"]), calc)
    assert st == "通过", (st, ev)

    st, ev = _p13_status(_svg(["φ300", "15 JS9", "72 h11", "21.6"]), calc)
    assert st == "不通过" and "15" in ev, (st, ev)

    st, ev = _p13_status(_svg(["φ300", "72 h11", "21.6"]), calc)
    assert st == "警示" and "键.低速轴—大齿轮.b" in ev, (st, ev)


def test_p12_bore_prefix_compat():
    """P-12 把 bore.* 前缀也识别为孔特征，同时保留 fixture 的 bore/hole 旧名。"""
    from lib.drawing.charter.part.gear import p12
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        svg = tmp / "t.svg"
        svg.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="100mm">'
            '<line x1="0" y1="5" x2="10" y2="5" class="thin" data-role="hatch" data-name="h"/>'
            '<line x1="0" y1="0" x2="0" y2="10" class="thick" '
            'data-role="section-outline" data-name="s"/>'
            '</svg>', encoding="utf-8")
        ctx = make_ctx(svg)
        ctx.bounds = {"boxes": [
            {"role": "section-outline", "xmin": 0, "ymin": 0, "xmax": 10, "ymax": 10},
            {"role": "section-outline", "feature": "bore.wall.上",
             "xmin": 4, "ymin": 4, "xmax": 6, "ymax": 6},
        ]}
        st, ev = p12(ctx)
        assert st == "不通过" and "bore.wall.上" in ev, (st, ev)
        ctx.bounds["boxes"][1]["feature"] = "bore"          # fixture 旧名仍兼容
        st, ev = p12(ctx)
        assert st == "不通过" and "bore" in ev, (st, ev)


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print("  ✓ %s" % fn.__name__)
    print("\n%d/%d charter 契约测试通过" % (len(tests), len(tests)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

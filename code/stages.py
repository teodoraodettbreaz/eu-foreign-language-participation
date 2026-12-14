"""Pair-level vertex method (optional rebuild) and summary statistics (default)."""

import numpy as np
import pandas as pd
from common import KEY, RESULTS, equal, save
from linear import Studies, holm


def components(d):
    """Compute extrema of every contrast jointly, not by subtracting separate ranges."""
    gl, gu, vl, vu = [d[k].to_numpy() for k in ["jgl", "jgu", "jvl", "jvu"]]
    eg, ev = d.eg.to_numpy(), d.ev.to_numpy()
    assert (eg > 0).all() and (ev > 0).all()
    vertex = []
    for jg, jv in [(gl, vl), (gl, vu), (gu, vl), (gu, vu)]:
        qg, qv = jg / eg, jv / ev
        assert np.all((qg >= -1e-10) & (qv >= -1e-10) & (qg <= 1 + 1e-10) & (qv <= 1 + 1e-10))
        # 1: English participation first. 2: joint study conditional on English first.
        a1 = (eg - ev) * qv
        b1 = eg * (qg - qv)
        a2 = (eg - ev) * qg
        b2 = ev * (qg - qv)
        A = 0.5 * (a1 + a2)
        B = 0.5 * (b1 + b2)
        equal(a1 + b1, jg - jv)
        equal(a2 + b2, jg - jv)
        equal(A + B, jg - jv)
        equal(B - A, ev * qg - eg * qv)
        vertex.append(
            dict(
                gap=jg - jv,
                english_g=eg,
                english_v=ev,
                english_gap=eg - ev,
                conditional_g=qg,
                conditional_v=qv,
                conditional_gap=qg - qv,
                coverage=A,
                joint_stage=B,
                excess=B - A,
                coverage_first=a1,
                joint_second=b1,
                coverage_second=a2,
                joint_first=b2,
                excess_E_first=b1 - a1,
                excess_Q_first=b2 - a2,
            )
        )
    z = d[KEY].copy()
    for field in vertex[0]:
        arr = np.stack([v[field] for v in vertex]) * 100
        z[field + "_lo"] = arr.min(axis=0)
        z[field + "_hi"] = arr.max(axis=0)
    equal(z.gap_lo, d.lo)
    equal(z.gap_hi, d.hi)
    return z


def run():
    z = pd.read_csv(RESULTS / "stages.csv")
    s = Studies("stages")

    def avg(label, b, x, eq=False):
        return s.calc(label, b, x + "_lo", x + "_hi", equal_country=eq, meta={"component": x})

    for field in [c[:-3] for c in z.columns if c.endswith("_lo")]:
        key = "H3" if field == "excess" else field
        avg(key, z, field)
        if field in ("coverage", "joint_stage", "excess"):
            avg(key + "_country", z, field, True)
    for g in sorted(z.geo.unique()):
        avg("H3_drop_" + g, z[z.geo != g], "excess")
    res = s.save().set_index("spec")
    parts = ["english_gap", "conditional_gap", "coverage", "joint_stage"]
    tab = res.loc[parts].copy()
    tab["holm4"] = holm(tab.p_zero)
    save(tab.reset_index(), "four_components.csv")

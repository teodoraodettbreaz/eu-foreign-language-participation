"""S5B. Check the field hierarchy and standardise at annual pooled shares."""

import numpy as np
import pandas as pd
from common import DATA, KEY, RESULTS, equal
from linear import Studies, weight_matrix

FINE = ["F041", "F1013", "F1015"]
TOP = ["F%02d" % i for i in range(11)] + ["UNK"]


def build(d, f):
    assert (f.isced11 == "ED35").all() and (f.unit == "NR").all() and (f.sex == "T").all()
    t = f[f.status.eq("")].pivot(index=KEY, columns="iscedf13", values="value")
    assert not (t < 0).any().any()
    t["sum_error"] = t[TOP].sum(axis=1, min_count=len(TOP)) - t.TOTAL
    parents = ["F04", "F10", "F041", "F101"]
    for k in parents:
        cols = [c for c in t.columns if c.startswith(k) and len(c) == len(k) + 1]
        t["error_" + k] = t[cols].sum(axis=1, min_count=len(cols)) - t[k]
    t = t[
        [
            "TOTAL",
            *TOP,
            "F041",
            "F0416",
            "F101",
            "F1013",
            "F1015",
            "sum_error",
            *["error_" + k for k in parents],
        ]
    ].reset_index()
    a = d.merge(t, on=KEY, validate="1:1", how="left")
    a["enrol_total_error"] = a.TOTAL - a.ED35
    a["lang_total_error"] = a.TOTAL - a.N_v
    a["candidate"] = a[["TOTAL", *FINE]].notna().all(axis=1) & a.TOTAL.gt(0)
    a["broad_ok"] = (
        a.TOTAL.gt(0)
        & a.sum_error.abs().lt(1.0e-6)
        & a.enrol_total_error.abs().lt(1.0e-6)
        & a.voc_good
    )
    a["detail_ok"] = (
        a.candidate & a.broad_ok & a[["error_" + k for k in parents]].abs().lt(1.0e-6).all(axis=1)
    )
    for k in FINE:
        a["share_" + k] = 10 * a[k] / a.TOTAL
    return a[
        KEY
        + [
            "TOTAL",
            *FINE,
            "sum_error",
            *["error_" + k for k in parents],
            "enrol_total_error",
            "candidate",
            "broad_ok",
            "detail_ok",
            *["share_" + k for k in FINE],
        ]
    ]


def standardized(z, cols):
    # Fixed effect for each year. Target composition = weighted mean of the contemporaneous enrolments.
    annual = z.groupby("time")
    total = annual.TOTAL.sum()
    r = annual[cols].sum().div(total, axis=0)
    ref = r.mul(annual.size(), axis=0).sum() / len(z) * 10
    controls = ["share_" + c for c in cols]
    w = weight_matrix(z, controls=controls, standardize={"share_" + c: ref[c] for c in cols})
    equal(w.sum(), 1)
    for c in cols:
        equal(w @ z["share_" + c].to_numpy(), ref[c])
    return w


def run():
    a = pd.read_csv(DATA / "fields.csv").query("detail_ok")
    z = a.merge(pd.read_csv(RESULTS / "stages.csv"), on=KEY, validate="1:1")
    assert len(z) == 101 and z.geo.nunique() == 17
    s = Studies("fields")
    for var in ("coverage", "joint_stage", "excess"):
        args = [z, var + "_lo", var + "_hi"]
        s.calc("fine_" + var + "_raw", *args)
        s.calc("fine_" + var, *args, custom=lambda x: standardized(x, FINE))
    s.calc(
        "fine_excess_shift",
        z,
        "excess_lo",
        "excess_hi",
        custom=lambda x: standardized(x, FINE) - np.ones(len(x)) / len(x),
    )
    s.save()

"""S1 coverage, support and sample diagnostics."""

import numpy as np
import pandas as pd
from bounds import unit
from common import save
from magnitude import RATIO, estimates
from scipy.stats import t
from simultaneous import K, p_at


def balanced(d):
    choices = []
    for start in range(2014, 2021):
        for end in range(start + 4, 2025):
            tmp = d[d.time.between(start, end)]
            count = end - start + 1
            ids = tmp.groupby("geo").size()
            members = sorted(ids[ids == count].index)
            choices.append(
                dict(
                    start=start,
                    end=end,
                    years=count,
                    G=len(members),
                    n=count * len(members),
                    countries=",".join(members),
                )
            )
    rank = pd.DataFrame(choices).sort_values(
        ["n", "years", "start"], ascending=[False, False, True]
    )
    r = rank.iloc[0]
    print("Maximal 5+ years balanced subset", r.to_dict())
    return d[d.geo.isin(r.countries.split(",")) & d.time.between(r.start, r.end)]


def diag_row(dd, spec):
    r, _, _ = estimates(dd, "main")
    k = np.log(RATIO) / unit
    s = pd.Series(r["slope10"])
    lo, hi = (
        np.exp(unit * dd.z_wdi.groupby(dd.time).min()),
        np.exp(unit * dd.z_wdi.groupby(dd.time).max()),
    )
    q75 = pd.Series(r["at75"])
    q100 = pd.Series(r["at100"])
    tol = 20.0
    g = t.ppf(1 - 0.05 / (2 * K), s.G - 1)
    pneg = p_at(s, -tol / k)
    p75 = p_at(q75, 0)
    p100 = p_at(q100, 0)
    return dict(
        spec=spec,
        n=len(dd),
        G=dd.geo.nunique(),
        periods=dd.time.nunique(),
        support_years=((lo <= 0.75) & (hi >= 1)).sum(),
        step_lo=s.lo,
        step_hi=s.hi,
        step_p=s.p,
        lo=k * s.lo,
        hi=k * s.hi,
        outer95_lo=k * s.ci95_lo,
        outer95_hi=k * s.ci95_hi,
        simultaneous_lo=k * (s.lo - g * s.se_lo),
        simultaneous_hi=k * (s.hi + g * s.se_hi),
        at75_lo=q75.lo,
        at75_hi=q75.hi,
        at100_lo=q100.lo,
        at100_hi=q100.hi,
        p_at75=p75,
        p_at100=p100,
        p_neg20=pneg,
        p_joint=max(p75, p100, pneg),
        p_joint_x92=min(1, K * max(p75, p100, pneg)),
    )


def diagnostics(q):
    d = q[q.eligible].copy()
    bas = d.copy()
    bas["lo"] = bas.initial_lo
    bas["hi"] = bas.initial_hi
    ba = balanced(d)
    z = d.z_wdi - d.groupby("time").z_wdi.transform("mean")
    contrib = pd.DataFrame({"geo": d.geo, "weight": z**2 / (z**2).sum()}).groupby("geo").sum()
    lev = contrib.weight.to_dict()
    results = []
    for test, frame in [
        ("main", d),
        ("original_E_and_counts", bas),
        ("relax_notes", q[q.arith_ok]),
        ("balanced_max", ba),
    ]:
        results.append(diag_row(frame, test))
    for g in sorted(d.geo.unique()):
        results.append(dict(removed_leverage=lev[g], **diag_row(d[d.geo != g], "delete_" + g)))
    report = pd.DataFrame(results)
    save(report, "applicability.csv")
    print(
        report.sort_values("p_joint", ascending=False)
        .head(7)[["spec", "n", "G", "lo", "hi", "p_joint", "p_joint_x92", "support_years"]]
        .to_string(index=False)
    )
    print("Maximum X leverage:", contrib.weight.nlargest(3).to_dict())

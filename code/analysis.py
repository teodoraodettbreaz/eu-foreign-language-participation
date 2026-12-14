"""Re-estimate the reported statistics conditional on the fixed pair-level bounds."""

import curves
import diagnose
import diagnostics
import economy
import fields
import institution
import numpy as np
import pandas as pd
import primary
import stages
from common import DATA, KEY, OUT, ROOT, UNIT, matched, panel, save
from magnitude import POINTS, RATIO, SPECS, estimates
from scipy.stats import t
from simultaneous import K, p_at


def income(d):
    points, weights, support, rows = [], [], [], {}
    for spec in SPECS:
        fit, a, _ = estimates(d, spec)
        var = dict(preterm3="z_pre3", estat_pps="z_pps").get(spec, "z_wdi")
        for yr, b in d.groupby("time"):
            v = np.exp(b[var].to_numpy() * UNIT)
            support.append(
                dict(
                    spec=spec,
                    time=yr,
                    n=len(b),
                    min=v.min(),
                    max=v.max(),
                    below75=(v < 0.75).sum(),
                    between=((v >= 0.75) & (v <= 1)).sum(),
                    above100=(v > 1).sum(),
                    both_in_range=v.min() <= 0.75 and v.max() >= 1,
                )
            )
        for j, name in enumerate(POINTS):
            points.append(dict(spec=spec, parameter=name, **fit[name]))
            weights.append(
                pd.DataFrame(
                    dict(
                        spec=spec,
                        parameter=name,
                        geo=d.geo,
                        time=d.time,
                        weight=a[j],
                        low_term=np.minimum(a[j] * d.lo, a[j] * d.hi),
                        high_term=np.maximum(a[j] * d.lo, a[j] * d.hi),
                    )
                )
            )
        for name, par, k, null in [
            ("difference", "slope10", np.log(RATIO) / UNIT, -20),
            ("step10", "slope10", 1, 0),
            ("at75", "at75", 1, 0),
            ("at100", "at100", 1, 0),
        ]:
            s = pd.Series(fit[par])
            row = {x: k * s[x] for x in ["lo", "hi", "se_lo", "se_hi"]}
            p = p_at(s, null / k)
            row.update(
                n=s.n, G=s.G, first=d.time.min(), last=d.time.max(), p_raw=p, p_adj=min(1, K * p)
            )
            for level in (90, 95):
                crit = t.ppf(1 - (1 - level / 100) / (2 * K), s.G - 1)
                row[f"ci{level}_lo"] = k * (s.lo - crit * s.se_lo)
                row[f"ci{level}_hi"] = k * (s.hi + crit * s.se_hi)
            if name == "difference":
                plus = p_at(s, 20 / k)
                row.update(p_raw_plus20=plus, p_adj_plus20=min(1, K * plus))
            rows[name + "_" + spec] = row
        rows["difference_" + spec]["p_bundle"] = max(
            rows[x + "_" + spec]["p_adj"] for x in ["difference", "at75", "at100"]
        )
    save(pd.DataFrame(points), "fit_endpoints.csv")
    save(pd.concat(weights), "income_weights.csv")
    save(pd.DataFrame(support), "income_support.csv")
    return rows


def read(name):
    return pd.read_csv(OUT / (name + ".csv"))


def collect(rows, m):
    joint = read("joint_evidence").set_index("hypothesis")
    parts = read("four_components").set_index("spec")
    deleted = []
    for src in ["within", "institutions", "support", "stages", "fields"]:
        tab = read(src)
        for _, r in tab.iterrows():
            key = r.spec
            if "_drop_" in key:
                h, geo = key.split("_drop_")
                w = read(src + "_weights")
                w = w[w.spec.eq(h)]
                share = w.weight[w.geo.eq(geo)].pow(2).sum() / w.weight.pow(2).sum()
                deleted.append(
                    dict(hypothesis=h, deleted=geo, raw_p=r.p_zero, weight_fraction=share, **r)
                )
                continue
            row = dict(r)
            row["p_raw"] = r.p_zero
            if key.startswith("H1"):
                row.update(
                    p_raw=r.p_tost,
                    p_against_zero=r.p_zero,
                    p_bundle=joint.loc[key[:3], "holm_extended"],
                )
            if key in joint.index:
                row["p_adj"] = joint.loc[key, "holm_main"]
            if key in ["H2", "H3"]:
                row.update(
                    p_bundle=joint.loc[key, "holm_extended"],
                    p_bundle_original=joint.loc[key, "holm_conjunction"],
                )
            if key in parts.index:
                row["p_adj"] = parts.loc[key, "holm4"]
            if "_level" in key:
                group = m[m.mandate.eq(int(key[-1]))]
                if "exact" in key:
                    group = group[group.exact]
                row.update(group_n=len(group), group_G=group.geo.nunique())
            rows[key] = row
    save(
        pd.DataFrame(deleted)[
            [
                "hypothesis",
                "deleted",
                "n",
                "G",
                "lo",
                "hi",
                "ci90_lo",
                "ci90_hi",
                "ci95_lo",
                "ci95_hi",
                "raw_p",
                "weight_fraction",
            ]
        ],
        "leave_country_out.csv",
    )


def compare(name, keys):
    ref = pd.read_csv(ROOT / "results" / (name + ".csv")).set_index(keys).sort_index()
    new = read(name).set_index(keys).sort_index()
    pd.testing.assert_frame_equal(new[ref.columns], ref, check_dtype=False, rtol=0, atol=1e-7)
    print(f"{name}   {len(ref)} rows checked")


def run():
    q = pd.read_csv(DATA / "audit.csv")
    d = panel()
    m = matched()
    p = q.pivot(index="geo", columns="time", values="inclusion")
    counts = (p == "main").sum(axis=1)
    save(
        p.loc[counts.sort_values(ascending=False, kind="stable").index].reset_index(),
        "coverage_grid.csv",
    )
    rows = income(d)
    diagnostics.diagnostics(q)
    economy.run()
    institution.run()
    stages.run()
    fields.run()
    primary.run()
    diagnose.extended()
    diagnose.support()
    collect(rows, m)
    bg = d.query("geo == 'BG' and time == 2024").iloc[0]
    for low, high in [("L_new_g", "U_new_g"), ("L_new_v", "U_new_v"), ("lo", "hi")]:
        rows["BG2024_" + low] = dict(n=1, G=1, first=2024, last=2024, lo=bg[low], hi=bg[high])
    # Reuse only the labels and ordering of the archived inventory.
    schema = pd.read_csv(ROOT / "results/estimates.csv").set_index("id")
    assert set(schema.index) == set(rows)
    result = schema.loc[:, :"ci_type"].join(
        pd.DataFrame.from_dict(rows, orient="index").reindex(columns=schema.loc[:, "n":].columns)
    )
    save(
        result.reset_index()[pd.read_csv(ROOT / "results/estimates.csv", nrows=0).columns],
        "estimates.csv",
    )
    save(curves.fitted_envelope(d, read("estimates"), read("income_weights")), "gdp_envelope.csv")
    save(curves.ecdf_envelope(m), "policy_ecdf.csv")
    for name, keys in [
        ("estimates", "id"),
        ("coverage_grid", "geo"),
        ("income_support", ["spec", "time"]),
        ("income_weights", ["spec", "parameter", *KEY]),
        ("applicability", "spec"),
        ("joint_evidence", "hypothesis"),
        ("leave_country_out", ["hypothesis", "deleted"]),
        ("policy_ecdf", ["mandate", "x"]),
        ("gdp_envelope", "gdp_percent"),
    ]:
        compare(name, keys)

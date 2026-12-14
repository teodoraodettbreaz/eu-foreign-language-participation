"""Contemporaneous GDP support and extended Holm family."""

import numpy as np
import pandas as pd
from common import KEY, OUT, matched, save
from linear import Studies, holm


def support():
    a = matched().reset_index(drop=True)
    for i, r in a.iterrows():
        other = a[(a.time == r.time) & (a.mandate != r.mandate)]
        a.loc[i, "opposite_min"] = other.gdp.min()
        a.loc[i, "opposite_max"] = other.gdp.max()
        a.loc[i, "nearest_percent"] = np.expm1(np.min(abs(np.log(r.gdp / other.gdp)))) * 100
    a["overlap"] = (a.gdp >= a.opposite_min) & (a.gdp <= a.opposite_max)
    a["close"] = a.nearest_percent.le(10)
    save(
        a[KEY + ["overlap", "close", "nearest_percent", "opposite_min", "opposite_max"]],
        "income_overlap.csv",
    )
    s = Studies("support")
    for key, z in [("overlap", a[a.overlap]), ("close", a[a.close])]:
        s.calc(key + "_mandate", z, controls=["wdi", "mandate"], target="mandate")
    s.save()


def extended():
    # These extra two diagnostics were specified separately. Never use them in place of the original checks.
    z = pd.read_csv(OUT / "primary.csv")
    more = {"H1a": ("within", "H1a_no_break", "p_tost"), "H3": ("fields", "fine_excess", "p_zero")}
    y = pd.read_csv(OUT / "primary_specs.csv")
    for key, (source, label, crit) in more.items():
        q = pd.read_csv(OUT / (source + ".csv"))
        row = q[q.spec.eq(label)].iloc[0].to_dict()
        assert row["lo"] > 0 if crit == "p_zero" else row["lo"] > -5 and row["hi"] < 5
        z.loc[z.hypothesis == key, "extra"] = row[crit]
        y = pd.concat(
            [
                y,
                pd.DataFrame(
                    [dict(row, hypothesis=key, source=source, phase=3, criterion=crit, p=row[crit])]
                ),
            ],
            ignore_index=True,
        )
    z["extended"] = z[["conjunction", "extra"]].max(axis=1)
    z["holm_extended"] = holm(z.extended)
    save(z, "joint_evidence.csv")
    save(y.sort_values(["hypothesis", "phase", "spec"]), "extended_specs.csv")

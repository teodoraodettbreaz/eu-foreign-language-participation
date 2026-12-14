"""Holm for four prespecified main tests. Also require a conjunction over fixed specification checks."""

import numpy as np
import pandas as pd
from common import OUT, save
from linear import holm

SPEC = {
    "H1a": ("within", "p_tost", [["H1a_wdi"], ["H1a_country"]]),
    "H1b": ("institutions", "p_tost", [["H1b_pre3"], ["H1b_country"]]),
    "H2": ("institutions", "p_zero", [["H2_exact"], ["H2_country"]]),
    "H3": ("stages", "p_zero", [["H3_country"], ["excess_E_first", "excess_Q_first"]]),
}


def run():
    rows = []
    summary = []
    for name, (source, key, checks) in SPEC.items():
        d = pd.read_csv(OUT / (source + ".csv")).set_index("spec")
        ps = []
        for phase, variants in enumerate([[name], *checks]):
            vmax = 0
            for v in variants:
                a = d.loc[v].to_dict()
                p = a[key]
                assert np.isfinite(p)
                if key == "p_zero" and a["lo"] <= 0:
                    p = 1.0
                if key == "p_tost" and not (a["lo"] > -5 and a["hi"] < 5):
                    p = 1.0
                vmax = max(vmax, p)
                rows.append(
                    dict(
                        hypothesis=name, phase=phase, source=source, spec=v, criterion=key, p=p, **a
                    )
                )
            ps.append(vmax)
        summary.append(
            dict(hypothesis=name, main=ps[0], robust1=ps[1], robust2=ps[2], conjunction=max(ps))
        )
    z = pd.DataFrame(summary)
    for col in ["main", "robust1", "robust2", "conjunction"]:
        z["holm_" + col] = holm(z[col])
    save(z, "primary.csv")
    table = pd.DataFrame(rows).merge(
        z[["hypothesis", "holm_main", "holm_conjunction"]], on="hypothesis", validate="m:1"
    )
    table.loc[table.phase.ne(0), "holm_main"] = np.nan
    save(table, "primary_specs.csv")

"""Figure 1a and 2b. Combine weights before bounding, or count CDF endpoints."""

import numpy as np
import pandas as pd


def fitted_envelope(panel, inventory, weights):
    weights = weights.query("spec == 'main' and parameter in ['at75', 'at100']")
    wide = weights.pivot(index=["geo", "time"], columns="parameter", values="weight")
    paired = panel.set_index(["geo", "time"]).join(wide, validate="one_to_one")
    start, end = paired.at75.to_numpy(), paired.at100.to_numpy()
    slope = end - start
    knots = np.divide(-start, slope, out=np.full_like(start, np.nan), where=slope != 0)
    alpha = np.unique(np.r_[np.linspace(0, 1, 161), knots[(knots > 0) & (knots < 1)]])
    w = start + alpha[:, None] * slope
    a, b = w * paired.lo.to_numpy(), w * paired.hi.to_numpy()
    endpoints = inventory.set_index("id").loc[["at75_main", "at100_main"]]
    ci = endpoints[["ci95_lo", "ci95_hi"]].to_numpy()
    curve = pd.DataFrame(
        dict(
            gdp_percent=75 * np.exp(alpha * np.log(100 / 75)),
            log_weight=alpha,
            lo=np.minimum(a, b).sum(1),
            hi=np.maximum(a, b).sum(1),
            ci95_lo=(1 - alpha) * ci[0, 0] + alpha * ci[1, 0],
            ci95_hi=(1 - alpha) * ci[0, 1] + alpha * ci[1, 1],
        )
    )
    np.testing.assert_allclose(
        curve[["lo", "hi"]].iloc[[0, -1]], endpoints[["lo", "hi"]], atol=1e-10
    )
    assert ((curve.ci95_lo > 0) & (curve.ci95_lo < curve.lo) & (curve.hi < curve.ci95_hi)).all()
    return curve


def ecdf_envelope(matched):
    result = []
    for group, tab in matched.groupby("mandate"):
        x = np.unique(np.r_[-100, tab.lo, tab.hi, 100])
        n = len(tab)
        flo = np.searchsorted(np.sort(tab.hi), x, side="right") / n * 100
        fhi = np.searchsorted(np.sort(tab.lo), x, side="right") / n * 100
        result.append(
            pd.DataFrame(
                dict(
                    mandate=group,
                    x=x,
                    flo=flo,
                    fhi=fhi,
                    n=n,
                    G=tab.geo.nunique(),
                    exact=tab.exact.sum(),
                )
            )
        )
    return pd.concat(result, ignore_index=True)

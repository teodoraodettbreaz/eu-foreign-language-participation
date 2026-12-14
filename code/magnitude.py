"""Economic contrasts on a common assignment of latent joint enrolments."""

import numpy as np
from bounds import dummies, summary, support, unit, weight

RATIO = 4 / 3
Q75 = np.log(0.75) / unit
POINTS = ["slope10", "at75", "at100"]
SPECS = ["main", "preterm3", "equal_country", "estat_pps"]


def linear_weights(z, year, w):
    D = dummies(year)
    X = np.column_stack([z, D])
    slope = weight(X, 0, w)
    mean = w / w.sum()
    # X first column is log GDP relative to a year-specific EU reference in log(1.1) units.
    # At 100%, use the equally (or WLS) weighted average of year intercepts.
    at100 = mean - (z @ mean) * slope
    at75 = at100 + Q75 * slope
    A = np.row_stack([slope, at75, at100])
    assert np.allclose(
        A @ X,
        np.row_stack([np.r_[1, np.zeros(D.shape[1])], np.r_[Q75, mean @ D], np.r_[0, mean @ D]]),
        atol=1e-10,
    )
    return A


def estimates(d, spec, replicates=True):
    z = d[dict(preterm3="z_pre3", estat_pps="z_pps").get(spec, "z_wdi")].to_numpy()
    w = (
        1 / d.groupby("geo").time.transform("size").to_numpy()
        if spec == "equal_country"
        else np.ones(len(d))
    )
    geo, year, lo, hi = (d[x].to_numpy() for x in ["geo", "time", "lo", "hi"])
    groups = np.unique(geo)

    def calc(idx):
        A = linear_weights(z[idx], year[idx], w[idx])
        return np.array([support(a, lo[idx], hi[idx]) for a in A]), A

    theta, A = calc(np.ones(len(d), dtype=bool))
    if not replicates:
        return theta, A
    rep = np.array([calc(geo != g)[0] for g in groups])
    r = {name: summary(len(d), theta[i], rep[:, i, :]) for i, name in enumerate(POINTS)}
    return r, A, rep

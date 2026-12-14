"""Linear contrasts for partially observed outcomes, with cluster delete-one inference."""

import numpy as np
import pandas as pd
from common import KEY, save
from scipy.stats import t


class Unidentified(Exception):
    pass


def holm(p):
    p = np.array(p, dtype=float)
    assert np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()
    order = np.argsort(p, kind="stable")
    r = np.empty_like(p)
    r[order] = np.minimum(1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1)))
    return r


def band(w, lo, hi):
    # The same unknown observation has a single weight even when used twice.
    assert np.isfinite(w + lo + hi).all() and np.all(lo <= hi + 1e-8)
    return np.array([w @ np.where(w >= 0, lo, hi), w @ np.where(w >= 0, hi, lo)])


def infer(theta, rep, margin=5.0):
    g = len(rep)
    df = g - 1
    l, h = theta
    sl, sh = np.sqrt((g - 1) / g * ((rep - rep.mean(axis=0)) ** 2).sum(axis=0))
    if min(sl, sh) < 1e-12:
        raise Unidentified("At least one cluster standard error is numerically zero")
    p0 = min(1, 2 * t.sf(l / sl, df), 2 * t.cdf(h / sh, df))
    r = dict(
        G=g,
        lo=l,
        hi=h,
        se_lo=sl,
        se_hi=sh,
        p_zero=p0,
        min_delete_lo=min(rep[:, 0]),
        max_delete_hi=max(rep[:, 1]),
    )
    for c in [90, 95]:
        k = t.ppf(0.5 + c / 200, df)
        r.update({f"ci{c}_lo": l - k * sl, f"ci{c}_hi": h + k * sh})
    if margin is not None:
        pm = t.sf((l + margin) / sl, df)
        pp = t.cdf((h - margin) / sh, df)
        r.update(
            margin=margin,
            p_lower=pm,
            p_upper=pp,
            p_tost=max(pm, pp),
            min_margin05=max(-r["ci90_lo"], r["ci90_hi"]),
        )
    return r


def weight_matrix(
    d,
    controls=(),
    year=True,
    country=False,
    equal_country=False,
    target=None,
    constant=None,
    standardize=None,
    extra_weights=None,
):
    if isinstance(controls, str):
        controls = [controls]
    covariates = d[list(controls)].to_numpy(float)
    X = [covariates, np.ones((len(d), 1))]
    if year:
        X.append(pd.get_dummies(d.time, drop_first=True, dtype=float).to_numpy())
    if country:
        X.append(pd.get_dummies(d.geo, drop_first=True, dtype=float).to_numpy())
    X = np.column_stack(X)
    weights = np.ones(len(d))
    if equal_country:
        weights /= d.groupby("geo").time.transform("size").to_numpy()
    if extra_weights is not None:
        weights *= d[extra_weights].to_numpy()
    assert np.all(weights > 0) and np.isfinite(X).all()
    # Only the estimability of the requested contrast is required (sparse FE).
    s = np.sqrt(weights)
    pinv = np.linalg.pinv(X * s[:, None], rcond=1e-11) * s
    if constant is not None:
        assert target is None and standardize is None
        z = weights / weights.sum() * constant
        return z
    if standardize is not None:
        a = np.average(X, axis=0, weights=weights)
        for k, val in standardize.items():
            a[list(controls).index(k)] = val
    else:
        a = np.zeros(X.shape[1])
        if target == "intercept":
            a[len(controls)] = 1
        else:
            a[list(controls).index(target)] = 1
    z = a @ pinv
    if not np.allclose(z @ X, a, rtol=1e-7, atol=1e-7):
        raise Unidentified(f"Rank loss for {target} in {controls}")
    return z


class Studies:
    def __init__(self, name):
        self.name = name
        self.rows = []
        self.deleted = []
        self.weights = []

    def calc(
        self,
        label,
        d,
        lo="lo",
        hi="hi",
        scale=1.0,
        margin=None,
        controls=(),
        target=None,
        year=True,
        country=False,
        equal_country=False,
        standardize=None,
        extra_weights=None,
        meta=None,
        record=True,
        custom=None,
    ):
        if record:
            assert label not in [r["spec"] for r in self.rows]
        if isinstance(controls, str):
            controls = [controls]
        if isinstance(lo, str):
            low = d[lo].to_numpy(float)
        else:
            low = np.asarray(lo, float)
        if isinstance(hi, str):
            high = d[hi].to_numpy(float)
        else:
            high = np.asarray(hi, float)
        use = d.copy()
        use["_lo"] = low
        use["_hi"] = high
        use = use.dropna(
            subset=["_lo", "_hi", *controls, *([extra_weights] if extra_weights else [])]
        ).sort_values(KEY)
        if country:
            use = use[use.groupby("geo").time.transform("size") >= 2]
        use = use.reset_index(drop=True)
        assert not use.duplicated(KEY).any()
        groups = sorted(use.geo.unique())
        if len(groups) < 4:
            raise Unidentified("Fewer than four independent countries")

        def fit(z):
            if custom is not None:
                w = custom(z)
            elif target is None and standardize is None:
                w = weight_matrix(
                    z,
                    equal_country=equal_country,
                    constant=1,
                    year=False,
                    extra_weights=extra_weights,
                )
            else:
                w = weight_matrix(
                    z,
                    controls,
                    year,
                    country,
                    equal_country,
                    target,
                    None,
                    standardize,
                    extra_weights,
                )
            w = w * scale
            return band(w, z._lo.to_numpy(), z._hi.to_numpy()), w

        theta, w = fit(use)
        rep = np.row_stack([fit(use[use.geo.ne(g)])[0] for g in groups])
        n = len(use)
        info = dict(
            spec=label,
            n=n,
            n_levels=len(use),
            first=int(use.time.min()),
            last=int(use.time.max()),
            **infer(theta, rep, margin),
            scale=scale,
            controls="+".join(controls),
            target=target
            if target is not None
            else ("standard" if standardize is not None else "mean"),
            years_fe=year and bool(controls),
            countries_fe=country,
            weighting="country" if equal_country else "observation",
            **(meta or {}),
        )
        if record:
            self.deleted.append(
                pd.DataFrame(dict(spec=label, drop=groups, lo=rep[:, 0], hi=rep[:, 1]))
            )
            W = use[KEY].copy()
            W.insert(0, "spec", label)
            W["weight"] = w
            W["outcome_L"] = use._lo
            W["outcome_U"] = use._hi
            self.weights.append(W)
            self.rows.append(info)
        return info

    def save(self):
        assert self.rows
        for subset, suffix in [(self.weights, "weights"), (self.deleted, "deletions")]:
            save(pd.concat(subset, ignore_index=True), self.name + "_" + suffix + ".csv")
        return save(pd.DataFrame(self.rows), self.name + ".csv")

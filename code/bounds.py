"""Interval linear projections with country delete-one inference, conditional on observed support."""

import numpy as np
import pandas as pd
from scipy.stats import t

unit = np.log(1.1)


def weight(X, j, wts=None):
    if wts is None:
        wts = np.ones(len(X))
    sqw = np.sqrt(wts)
    Z = X * sqw[:, None]
    if np.linalg.matrix_rank(Z) < Z.shape[1]:
        raise ValueError("rank-deficient")
    return np.linalg.pinv(Z, rcond=1e-12)[j, :] * sqw


def support(a, low, high):
    return np.array(
        [np.sum(np.where(a >= 0, low, high) * a), np.sum(np.where(a >= 0, high, low) * a)]
    )


def p_info(ests, se, df):
    L, U = ests
    pL = t.sf(L / se[0], df) if se[0] > 1e-12 else 1.0
    pU = t.cdf(U / se[1], df) if se[1] > 1e-12 else 1.0
    return dict(
        lo=L,
        hi=U,
        se_lo=se[0],
        se_hi=se[1],
        ci95_lo=L - t.ppf(0.975, df) * se[0],
        ci95_hi=U + t.ppf(0.975, df) * se[1],
        ci90_lo=L - t.ppf(0.95, df) * se[0],
        ci90_hi=U + t.ppf(0.95, df) * se[1],
        p_lo=pL,
        p_hi=pU,
        p=min(1.0, 2 * min(pL, pU)),
    )


def summary(n_obs, theta, rep):
    g = len(rep)
    se = np.sqrt((g - 1) / g * ((rep - rep.mean(axis=0)) ** 2).sum(axis=0))
    return dict(
        n=n_obs,
        G=g,
        **p_info(theta, se, g - 1),
        drop_min_L=rep[:, 0].min(),
        drop_max_U=rep[:, 1].max(),
        drop_min_U=rep[:, 1].min(),
        drop_max_L=rep[:, 0].max(),
    )


def dummies(s):
    return pd.get_dummies(s, dtype=float).to_numpy()

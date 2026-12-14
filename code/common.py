"""Paths for run.py. Source tables are read-only. Every output goes under build/."""

import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = ROOT / "build"
OUT = BUILD / "stats"
REBUILT = BUILD / "rebuilt"
SOURCE = REBUILT if os.environ.get("USE_REBUILT") == "1" else ROOT
DATA = SOURCE / "data"
RESULTS = SOURCE / "results"
RAW = Path(os.environ.get("RAW_INPUT", "external-input")).resolve()
KEY = ["geo", "time"]
UNIT = np.log(1.1)


def save(z, name):
    z.to_csv(OUT / name, index=False, float_format="%.15g", lineterminator="\n")
    return z


def equal(x, y, tol=1e-8):
    np.testing.assert_allclose(x, y, atol=tol, rtol=1e-11, equal_nan=True)


def panel():
    d = pd.read_csv(DATA / "audit.csv").query("eligible").reset_index(drop=True)
    assert len(d) == 135 and d.geo.nunique() == 22 and not d.duplicated(KEY).any()
    v = pd.read_csv(DATA / "clv_volume.csv")[["geo", "year", "clv"]]
    d = d.merge(v, on=["geo", "year"], validate="1:1")
    assert len(d) == 135
    g = pd.read_csv(DATA / "gdp.csv").sort_values(["geo", "year"])
    changes = g.groupby("geo").gdp.transform(lambda x: np.log(x).diff())
    d["typical_log"] = changes[g.year.between(2012, 2022)].abs().median()
    d["vol"] = np.log(d.clv) / UNIT
    d["wdi"] = np.log(d.gdp) / UNIT
    d["wdi3"] = d.x3avg / UNIT
    return d


def matched():
    return panel().merge(pd.read_csv(DATA / "matched_pairs.csv"), on=KEY, validate="1:1")

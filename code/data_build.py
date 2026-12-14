"""Decode original JSON-stat, check margins, pair programmes and link pre-term GDP."""

import itertools
import json

import numpy as np
import openpyxl as xl
import pandas as pd
from acquire import DATA, EU, MAPPING, RAW

YEARS = list(range(2014, 2025))
TRACKS = ["ED34", "ED35"]
TOL = 0.0500001  # Eurostat PC has one decimal digit


def save(df, path, index=False):
    df.to_csv(path, index=index, float_format="%.15g", lineterminator="\n")


def estat(name, geos=EU):
    z = json.loads((RAW / name).read_bytes())
    dims = z["id"]
    axes = []
    for k, s in zip(dims, z["size"]):
        idx = z["dimension"][k]["category"]["index"]
        assert sorted(idx.values()) == list(range(s))
        axes.append(sorted(idx, key=idx.get))
    records = []

    def get(x, i, missing):
        return x[i] if isinstance(x, list) else x.get(str(i), missing)

    for i, row in enumerate(itertools.product(*axes)):
        if geos is None or row[dims.index("geo")] in geos:
            records.append([*row, get(z["value"], i, None), get(z.get("status", {}), i, "")])
    a = pd.DataFrame(records, columns=dims + ["value", "status"])
    a["time"] = a.time.astype(int)
    assert not a.duplicated(dims).any()
    return a


def bank(name, ind="NY.GDP.PCAP.PP.KD", mapping=MAPPING):
    meta, raw = json.loads((RAW / name).read_bytes())
    assert len(raw) == meta["total"] and int(meta["pages"]) == 1
    rev = {v: k for k, v in mapping.items()}
    pts = []
    for j in raw:
        assert j["indicator"]["id"] == ind
        iso = j["countryiso3code"]
        if iso not in rev:
            continue
        country = rev[iso]
        assert j["country"]["id"] == ("GR" if country == "EL" else country)
        pts.append(
            [
                country,
                iso,
                j["country"]["id"],
                j["country"]["value"],
                int(j["date"]),
                j["value"],
                j.get("obs_status"),
            ]
        )
    g = pd.DataFrame(
        pts, columns=["geo", "iso3", "wb_iso2", "country", "year", "gdp", "wdi_status"]
    )
    assert not g.duplicated(["geo", "year"]).any()
    return g.sort_values(["geo", "year"])


def footnotes():
    x = xl.load_workbook(RAW / "language_footnotes.xlsx", read_only=True, data_only=True)
    s = x["Footnotes"]
    it = s.iter_rows(min_row=7, values_only=True)
    head = next(it)
    rows = []
    for i, r in enumerate(it, start=8):
        f, u, a, isc, l, n, c, t, desc, tag = r
        if (
            c in EU + ["BE_FRA", "BE_VLA", "*"]
            and tag in ["educ_uoe_lang01", "educ_uoe_lang02"]
            and u in ("NR", "*", "PC")
            and isc in ("ED34", "ED35", "ED3", "*")
            and l in ("ENG", "*")
            and a in ("TOTAL", "*")
        ):
            rows.append([i, *r])
    save(pd.DataFrame(rows, columns=["excel_row"] + list(head)), DATA / "language_comments.csv")


def note_risk(c, t):
    # Programme-level methodological footnotes, not exclusions chosen from estimates.
    exclusions = []
    if c == "DE" and t >= 2019:
        exclusions.append("DE_ancient")
    if c == "EE" and t in (2018, 2019, 2021, 2022, 2023, 2024):
        exclusions.append("EE_undercoverage")
    if c == "IT" and t in (2020, 2023, 2024):
        exclusions.append("IT_unknown")
    if c == "BE" and 2021 <= t <= 2023:
        exclusions.append("BE_FRA_bundle")
    if c == "FR" and t >= 2023:
        exclusions.append("FR_independent")
    if c == "HU" and 2018 <= t <= 2021:
        exclusions.append("HU_break")
    if c == "EL" and t == 2015:
        exclusions.append("EL_public")
    return ",".join(exclusions)


def inputs():
    e = estat("lang01_english.json")
    d = estat("lang02_number.json")
    k = estat("enrs04_vet.json")
    assert (e.language == "ENG").all() and (d.age == "TOTAL").all()
    assert all(a.freq.eq("A").all() for a in [e, d, k])
    e["metric"] = "E"
    d["metric"] = d["n_lang"].map(dict(TOTAL="N", GE1="A", GE2="M") | {"0": "Z", "1": "S"})
    assert d.metric.notna().all()
    long = pd.concat([e, d], ignore_index=True).sort_values(
        ["geo", "time", "isced11", "metric", "unit"]
    )
    df = long[long.isced11.isin(TRACKS)].pivot(
        index=["geo", "time", "isced11"], columns=["metric", "unit"], values=["value", "status"]
    )
    df.columns = [
        m + ("" if u == "NR" else "_pc") + ("" if k == "value" else "_flag")
        for k, m, u in df.columns
    ]
    df = df.reset_index()
    for col in df:
        if col.endswith("_flag"):
            df[col] = df[col].fillna("")
        elif col not in ("geo", "isced11"):
            df[col] = pd.to_numeric(df[col])
    df["flag"] = df.filter(regex="_flag$").apply(lambda r: "".join(sorted(set("".join(r)))), axis=1)
    df = df[df.time.isin(YEARS)].copy()
    assert len(df) == len(EU) * len(YEARS) * 2 and len(set(df.geo)) == len(EU)
    vals = ["E", "N", "A", "M", "S", "Z"]
    df["missing"] = df[vals].isna().any(axis=1)
    df["nonpositive_total"] = df.N.le(0)
    df["negative_part"] = df[vals].lt(0).any(axis=1)
    # Counts may be published in tenths. Check in integer tenths to avoid
    # binary artefacts (e.g. 2.3e-10), never round away real 0.1 discrepancies.
    tenths = df[vals] * 10
    assert np.nanmax(np.abs(tenths - tenths.round())) < 1.0e-7
    exact = tenths.round()
    df["not_partitioned"] = ~df.missing & (
        (exact.Z + exact.A != exact.N) | (exact.S + exact.M != exact.A)
    )
    df["E_gt_A"] = df.E > df.A
    df["pc_unavailable"] = df.E_pc.isna()
    df["pc_max_err"] = pd.DataFrame(
        {m: (df[m] * 100 / df.N - df[m + "_pc"]).abs() for m in vals}
    ).max(axis=1)
    df["pc_mismatch"] = df.pc_max_err.gt(TOL)
    df["pc_err_english"] = (100 * df.E / df.N - df.E_pc).abs()
    hard = [
        "missing",
        "nonpositive_total",
        "negative_part",
        "not_partitioned",
        "E_gt_A",
        "pc_unavailable",
        "pc_mismatch",
    ]
    df["arith_ok"] = ~df[hard].any(axis=1)
    df["reasons"] = df.apply(lambda r: ",".join(k for k in hard if r[k]), axis=1)
    df["note"] = df.apply(lambda r: note_risk(r.geo, r.time), axis=1)
    df["no_flags"] = df.flag.eq("")
    df["eligible"] = df.arith_ok & ~df.flag.str.contains("[bdmu]") & df.note.eq("")
    df["L"] = (100 * np.maximum(0, df.E - df.S) / df.N).where(df.arith_ok)
    df["U"] = (100 * np.minimum(df.E, df.M) / df.N).where(df.arith_ok)

    v = df[df.arith_ok]
    assert ((v.U >= v.L) & (v.U <= 100) & (v.L >= 0)).all()
    assert np.allclose(v.L, 100 * np.maximum(0, v.E + v.M - v.A) / v.N)
    save(df, DATA / "track_audit.csv")
    a, b = [df.loc[df.isced11.eq(lev)].drop(columns="isced11") for lev in TRACKS]
    q = a.merge(b, on=["geo", "time"], validate="1:1", suffixes=("_g", "_v"))
    for z in ["arith_ok", "eligible", "no_flags"]:
        q[z] = q[z + "_g"] & q[z + "_v"]
    q["lo"] = q.L_g - q.U_v
    q["hi"] = q.U_g - q.L_v
    q["width"] = q.hi - q.lo
    q["reason"] = q.apply(
        lambda r: " | ".join(
            x
            for x in (
                r.reasons_g,
                r.reasons_v,
                ("flag:" + r.flag_g if r.flag_g else ""),
                ("flag:" + r.flag_v if r.flag_v else ""),
                r.note_g,
            )
            if x
        ),
        axis=1,
    )
    g = bank("wdi_gdp.json")
    assert len(g) == len(EU) * 15 and g.gdp.gt(0).all()
    save(g, DATA / "gdp.csv")
    q["year"] = q.time - 2
    q = q.merge(g, on=["geo", "year"], how="left", validate="1:1")
    assert q.gdp.notna().all() and not q.duplicated(["geo", "time"]).any()
    q["x"] = np.log(q.gdp)
    gtab = g.set_index(["geo", "year"]).gdp
    for L in range(5):
        q[f"x{L}"] = np.log(gtab.reindex(list(zip(q.geo, q.time - L))).to_numpy())
    assert np.allclose(q.x, q.x2)
    q["x3avg"] = q[["x2", "x3", "x4"]].mean(axis=1, skipna=False)
    q["balanced"] = q.groupby("geo")["eligible"].transform("sum").eq(len(YEARS))
    q["inclusion"] = np.select(
        [~q.arith_ok, ~q.eligible], ["arithmetic", "definition_or_break"], default="main"
    )
    save(k, DATA / "programme_long.csv")
    save(q.sort_values(["geo", "time"]), DATA / "country_year_audit.csv")

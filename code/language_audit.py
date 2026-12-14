"""Tighter joint feasibility of reported language enrolments and distribution of course counts."""

import numpy as np
import pandas as pd
from data_build import DATA, TRACKS, estat, save
from gdp_link import full_data

KEY = ["geo", "time", "isced11"]


def tighten():
    lang = estat("lang01_all.json")
    mean = estat("lang03_mean.json")
    assert lang.unit.eq("NR").all() and mean.unit.eq("NR").all()
    vals = lang.pivot(index=KEY, columns="language", values="value")
    stats = lang.pivot(index=KEY, columns="language", values="status")
    codes = [c for c in vals if c != "TOTAL"]
    named = [c for c in codes if c not in ["OTH", "UNK"]]
    assert len(named) == 28
    # The sum of observed non-missing entries is only a lower bound if components are missing.
    t = pd.read_csv(DATA / "track_audit.csv").set_index(KEY)
    assert t.index.is_unique and t.index.equals(vals.index)
    assert np.allclose(t.E, vals.ENG, equal_nan=True)
    assert np.allclose(t.E_pc[t.arith_ok], (100 * t.E / t.N)[t.arith_ok], rtol=0, atol=0.050001)
    w = t[["E", "N", "S", "A", "M", "Z", "arith_ok", "eligible", "L", "U"]].copy()
    w["total_count"] = vals.TOTAL
    w["total_flag"] = stats.TOTAL
    w["reported_mean"] = mean.set_index(KEY).value
    w["mean_flag"] = mean.set_index(KEY).status
    w["missing_detail"] = vals[codes].isna().sum(axis=1)
    w["avg_abs_error"] = (w.reported_mean - w.total_count / w.N).abs()
    # Keep the source's precision; reported fractional pupil counts are never rounded to whole numbers.
    ix = 10 * vals
    assert (ix - ix.round()).abs().max().max() < 1.0e-6
    ix = ix.round()
    components = ix[codes].sum(axis=1, min_count=1)
    total = ix.TOTAL
    n = (10 * t[["E", "N", "A", "S", "M"]]).round()
    w["total_minus_published"] = (total - components) / 10
    w["total_minus_minimum"] = (total - n.A - n.M) / 10
    usable = ix[named].where(stats[named].eq(""))
    others = usable.drop(columns="ENG")
    # At most M pupils can study each distinct language as part of a multi-language bundle.
    # Each required single-language slot belongs to at most one named language.
    excess = others.sub(n.M, axis=0).clip(lower=0)
    floor = excess.sum(axis=1)
    w["other_singles_min"] = floor / 10
    w["named_reliable"] = usable.notna().sum(axis=1)
    w["pooled_count"] = (total - n.E - others.sum(axis=1)) / 10
    w["single_headroom"] = (n.S - (n.E - n.M).clip(lower=0) - floor) / 10
    w["T_missing"] = total.isna()
    w["T_under"] = w.total_minus_minimum.lt(0)
    w["T_excess_if_all_single"] = n.M.eq(0) & total.ne(n.A)
    w["T_parts_conflict"] = (total < components) | (
        w.missing_detail.eq(0) & total.notna() & (total != components)
    )
    w["single_conflict"] = w.single_headroom.lt(0)
    w["bad_mean"] = w.reported_mean.isna() | w.avg_abs_error.gt(0.0500001)
    w["extra_flag"] = w.total_flag.str.contains("[bdmu]") | w.mean_flag.str.contains("[bdmu]")
    w["negative"] = vals.lt(0).any(axis=1)
    checks = [
        "T_missing",
        "T_under",
        "T_excess_if_all_single",
        "T_parts_conflict",
        "single_conflict",
        "bad_mean",
        "negative",
    ]
    w["checks_ok"] = ~w[checks].any(axis=1)
    w["arith_strict"] = w.arith_ok & w.checks_ok
    w["usable"] = w.eligible & w.checks_ok & ~w.extra_flag
    w["extra_reason"] = w.apply(
        lambda r: ",".join(c for c in checks + ["extra_flag"] if r[c]), axis=1
    )
    w["L_new"] = (100 * np.maximum(0, n.E - n.S + floor) / (10 * t.N)).where(w.arith_strict)
    w["U_new"] = t.U.where(w.arith_strict)
    w["gain"] = w.L_new - w.L
    assert (
        (w.loc[w.arith_strict, "gain"] >= -1e-10)
        & (w.loc[w.arith_strict, "U_new"] >= w.loc[w.arith_strict, "L_new"] - 1e-10)
    ).all()
    a = pd.concat([usable / 10, w.pooled_count], axis=1)
    a.columns.name = None
    save(a.reset_index(), DATA / "named_counts.csv")
    save(w.reset_index(), DATA / "language_audit.csv")
    fields = [
        "usable",
        "arith_strict",
        "T_under",
        "T_parts_conflict",
        "single_conflict",
        "bad_mean",
        "extra_flag",
        "extra_reason",
        "L_new",
        "U_new",
        "gain",
        "other_singles_min",
        "total_count",
    ]
    q = full_data()
    q["initial"] = q.eligible
    q["initial_arith"] = q.arith_ok
    for isc, suf in zip(TRACKS, ["g", "v"]):
        temp = (
            w.loc[pd.IndexSlice[:, :, isc], fields]
            .droplevel("isced11")
            .add_suffix("_" + suf)
            .reset_index()
        )
        q = q.merge(temp, on=["geo", "time"], how="left", validate="1:1")
    q["eligible"] = q.usable_g & q.usable_v
    q["arith_ok"] = q.arith_strict_g & q.arith_strict_v
    q["balanced"] = q.groupby("geo").eligible.transform("sum").eq(11)
    q["extra_reason"] = q.apply(
        lambda r: "|".join(
            [k + ":" + r["extra_reason_" + k] for k in ["g", "v"] if r["extra_reason_" + k]]
        ),
        axis=1,
    )
    q["initial_lo"] = q.lo
    q["initial_hi"] = q.hi
    q["lo"] = q.L_new_g - q.U_new_v
    q["hi"] = q.U_new_g - q.L_new_v
    q["initial_width"] = q.width
    q["width"] = q.hi - q.lo
    q["initial_reason"] = q.reason
    q["stage1_inclusion"] = q.inclusion
    q["inclusion"] = np.select(
        [~q.initial_arith, ~q.initial, ~q.eligible],
        ["arithmetic", "definition_or_break", "additional_conflict"],
        default="main",
    )
    q["reason"] = q.apply(
        lambda r: " | ".join(x for x in [r.initial_reason, r.extra_reason] if pd.notna(x) and x),
        axis=1,
    )
    save(q, DATA / "verified_audit.csv")
    d = q[q.eligible].copy()
    assert d.width.ge(-1e-9).all() and (d.width <= d.initial_width + 1e-9).all()

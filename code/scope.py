"""Questionnaire screen and country-year pairing."""

import re
import subprocess

import pandas as pd
from acquire import EU, RAW
from data_build import DATA, save


def annex_codes():
    # Q2.2 compares the scope to ENRL. No = a different population, not necessarily a timing error.
    notes = []
    for f in sorted(RAW.glob("??_uoe*.pdf")):
        c = f.name[:2].upper()
        s = " ".join(
            subprocess.check_output(["pdftotext", "-layout", str(f), "-"]).decode().split()
        )
        m = re.search(r"2\.2\s*-\s*Apart.*?\(Yes/No\)\s*(Yes|No)\b", s, re.I)
        status = m.group(1).title() if m else "unparsed"
        cumulative = bool(
            re.search(r"(leavers|graduates).{0,100}any time during the years", s, re.I)
        )
        notes.append(dict(geo=c, file=f.name, same_as_enrl=status, cumulative=cumulative))
    b = pd.DataFrame(notes)
    assert set(b.geo) == set(EU) and set(b[b.cumulative].geo) == {"SE"}
    save(b, DATA / "questionnaire_scope.csv")
    return b.groupby("geo").cumulative.max()


def build():
    tag = annex_codes()
    q = pd.read_csv(DATA / "verified_audit.csv")
    programmes = pd.read_csv(DATA / "programme_long.csv")
    z = programmes.pivot(index=["geo", "time"], columns="isced11", values="value").reset_index()
    q = q.merge(z, on=["geo", "time"], validate="1:1", how="left")
    q["scope_g"] = q.N_g / q.ED34
    q["scope_v"] = q.N_v / q.ED35
    q["cumulative"] = q.geo.map(tag)
    q["verified"] = q.eligible
    q["verified_arith"] = q.arith_ok
    q["eligible"] = q.verified & ~q.cumulative
    q["arith_ok"] = q.verified_arith & ~q.cumulative
    q["balanced"] = q.groupby("geo").eligible.transform("sum").eq(11)
    q.loc[q.verified & q.cumulative, "inclusion"] = "different_time_unit"
    q["reason"] = q.apply(
        lambda r: " | ".join(
            x
            for x in [r.reason, "SE_graduates_multiple_years" if r.cumulative else ""]
            if pd.notna(x) and x
        ),
        axis=1,
    )
    columns = "geo time year eligible arith_ok inclusion reason cumulative ED34 ED35".split()
    for track in ("g", "v"):
        columns += [
            k + "_" + track for k in "N E A S M Z total_count other_singles_min L_new U_new".split()
        ]
    columns += (
        "initial_lo initial_hi lo hi gdp x3avg wdi_eu wdi_eu3 pps eu_pps z_wdi z_pre3 z_pps".split()
    )
    save(q[columns], DATA / "audit.csv")

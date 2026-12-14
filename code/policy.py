"""Match four Eurydice snapshots. Transcriptions verified against maps and text."""

import subprocess

import numpy as np
import pandas as pd
from acquire import DATA, EU
from common import KEY
from common import RAW as SOURCE
from data_build import save

RAW = SOURCE / "deepening"

# Education ministry reports on the minimum across representative VET programmes with access to tertiary education.
# The categories come from the explanatory text and the maps. The wording checks below are independent parser guards.
reports = {
    2016: (
        "mobility2016.pdf",
        (21, 22, 23, 24),
        "2.3",
        "AT BG CY CZ EE FR LV NL SI",
        "DE DK ES NL",
        "LU PL RO FI",
        "BE HU SK",
    ),
    2019: (
        "mobility2019.pdf",
        (29, 30),
        "2.3",
        "AT BG CY CZ EE FR LV NL SI SK",
        "DE DK ES NL EE",
        "LU PL RO",
        "BE HU FI",
    ),
    2022: (
        "../eurydice2023_ba.pdf",
        (48, 49, 50, 51),
        "B5/B6",
        "AT BG CZ EE EL FR HU LV NL SI SK",
        "DE DK EE ES",
        "BG CY LU RO PL",
        "BE FI SE",
    ),
    2023: (
        "mobility2023.pdf",
        (29, 30, 31),
        "2.3",
        "AT BG CZ EE EL FR HU LV NL SI SK",
        "DE DK EE ES",
        "BG CY LU RO PL",
        "BE FI SE",
    ),
}
anchors = {
    2016: [
        "in Austria, Slovenia and Turkey",
        "Bulgaria, the Czech Republic, Estonia, France, Cyprus, Latvia",
        "Slovakia and Finland",
        "the Netherlands",
        "Germany, Spain and the Netherlands",
    ],
    2019: [
        "Austria, Slovenia, Slovakia",
        "Bulgaria, Czechia, Estonia, France, Cyprus, Latvia",
        "Denmark, Germany, Estonia, Spain, the Netherlands",
        "Luxembourg, Poland, Romania, Finland",
    ],
    2022: [
        "Czechia, Estonia, Greece, France, Latvia, the Netherlands",
        "In Hungary, Austria, Slovenia, Slovakia",
        "Denmark, Italy, Cyprus, Lithuania, Luxembourg, Portugal, Romania",
        "in Bulgaria all VET students",
        "In Denmark, Germany, Spain",
        "following a reform introduced in 2018",
        "In Poland",
    ],
    2023: [
        "Czechia, Estonia, Greece, France, Latvia, the Netherlands",
        "Hungary, Austria, Slovenia, Slovakia",
        "Cyprus, Luxembourg, Poland, Romania",
        "In Bulgaria",
        "In Estonia",
        "not centrally regulated",
    ],
}


def page(f, n):
    return " ".join(
        subprocess.check_output(
            ["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(RAW / f), "-"]
        )
        .decode()
        .split()
    )


def code():
    evidence = []
    rec = []
    for t, (f, pages, fig, d2, d1, both, unknown) in reports.items():
        trans = {p: page(f, p) for p in pages}
        for term in anchors[t]:
            m = [p for p, s in trans.items() if term in s]
            assert m, (t, term)
            evidence.append(dict(snapshot=t, file=f, pdfpage=m[0], figure=fig, anchor=term))
        for c in EU:
            note = ""
            if c == "BE":
                note = "communities_differ"
            if c == "FI" and t >= 2019:
                note = "2018_flexible_duration"
            if c == "SK" and t == 2016:
                note = "transition_disagreement"
            if not note and c in unknown.split():
                note = "no_in_scope_pathway"
            assert bool(note) == (c in unknown.split())
            two, one, common = [int(c in s.split()) if not note else np.nan for s in (d2, d1, both)]
            status = (
                "unclassified"
                if note
                else (
                    "both_shorter_vet"
                    if common and two
                    else "both_required"
                    if common
                    else "longer_general"
                    if two
                    else "no_second_requirement_in_both"
                )
            )
            # g_req, v_req describe a universal minimum at some point in upper secondary only.
            # For mixed or uncertain schedules keep only the comparison of durations.
            g = float(two or common) if not note else np.nan
            v = common
            if (t in [2016, 2019] and c in ["BG", "CY", "NL"]) or (c == "DK"):
                g = v = np.nan
            rec.append(
                dict(
                    geo=c,
                    snapshot=t,
                    file=f,
                    chart=fig,
                    pdfpages="-".join(map(str, [min(pages), max(pages)])),
                    mandate=two,
                    one_shorter=one,
                    category=status,
                    req2_general=g,
                    req2_vet=v,
                    exclusion=note,
                )
            )
    # Conflicting 2016 classifications for Slovakia are retained as a sensitivity check.
    a = page("key2017.pdf", 44)
    assert "In Austria, Slovenia, Slovakia and Turkey" in a
    evidence.append(
        dict(
            snapshot=2016,
            file="key2017.pdf",
            pdfpage=44,
            figure="B8",
            anchor="In Austria, Slovenia, Slovakia and Turkey",
        )
    )
    save(pd.DataFrame(evidence), DATA / "policy_sources.csv")
    p = pd.DataFrame(rec)
    assert not p.duplicated(["geo", "snapshot"]).any() and len(p) == 100
    save(p, DATA / "policy_rules.csv")
    return p


def match(d, rules):
    a = d[KEY].copy()
    a["snapshot"] = [min(reports.keys(), key=lambda s: (abs(t - s), s)) for t in a.time]
    a["distance"] = (a.snapshot - a.time).abs()
    a = a.merge(rules, on=["geo", "snapshot"], validate="m:1")
    a.loc[a.distance > 1, "exclusion"] = "no_nearby_report"
    a.loc[a.distance > 1, ["mandate", "one_shorter", "req2_general", "req2_vet"]] = np.nan
    a["exact"] = a.distance == 0
    a["policy_ok"] = a.mandate.notna()
    matched = a.loc[a.policy_ok, KEY + ["snapshot", "exact", "mandate"]]
    assert len(matched) == 108 and matched.exact.sum() == 43
    save(matched, DATA / "matched_pairs.csv")

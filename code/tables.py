"""Display rows in manuscript order, with table-specific units and precision."""

import pandas as pd
from common import BUILD
from magnitude import SPECS

ECON = ["difference", "at75", "at100", "step10"]
ORDER = {
    "1": ["difference_main", "at75_main", "at100_main", "H2", "H3"],
    "S1": [f"{var}_{spec}" for spec in SPECS for var in ECON],
    "S2A": ["main", "original_E_and_counts", "relax_notes", "balanced_max"],
    "S2B": ["H1a", "H1a_wdi", "H1a_country", "H1a_no_break", "H1b", "H1b_pre3", "H1b_country"],
    "S3": [
        spec + tail
        for spec in ["H2", "H2_exact", "H2_country"]
        for tail in ["_level1", "_level0", ""]
    ]
    + ["overlap_mandate", "close_mandate"],
    "S4": [
        "english_g",
        "english_v",
        "conditional_g",
        "conditional_v",
        "gap",
        "english_gap",
        "conditional_gap",
        "coverage",
        "joint_stage",
        "H3",
    ],
    "S5": [
        "coverage_country",
        "joint_stage_country",
        "H3_country",
        "coverage_first",
        "joint_second",
        "excess_E_first",
        "coverage_second",
        "joint_first",
        "excess_Q_first",
        "fine_coverage_raw",
        "fine_joint_stage_raw",
        "fine_excess_raw",
        "fine_coverage",
        "fine_joint_stage",
        "fine_excess",
        "fine_excess_shift",
    ],
}


def interval(low, high, digits=2):
    return f"[{low:.{digits}f}, {high:.{digits}f}]"


def raw_p(p, table):
    if table == "1" and p < 1e-4:
        return f"{p:.7f}"
    if p < 1e-4:
        return f"{p:.2e}"
    if table in ["1", "S1"] and p < 0.001:
        return f"{p:.6f}"
    return f"{p:.4f}"


def display(table, key, r):
    if table == "S2A":
        return dict(
            id=key,
            n=int(r.n),
            G=int(r.G),
            estimate=interval(r.lo, r.hi),
            ci95=interval(r.outer95_lo, r.outer95_hi),
            p_neg20=f"{r.p_neg20:.6f}",
            scaled_joint=f"{r.p_joint_x92:.4f}",
        )
    row = dict(id=key, label=r.label, outcome=r.outcome, unit=r.unit)
    if table in ("1", "S2B", "S3"):
        row.update(n=int(r.n), G=int(r.G))
    digits = 3 if key in ("english_gap", "conditional_gap") else 2
    row["estimate"] = f"{r.lo:.{digits}f}" if r.lo == r.hi else interval(r.lo, r.hi, digits)
    row["SE"] = f"{r.se_lo:.2f}/{r.se_hi:.2f}"
    if table in ("S2B", "S5"):
        row["ci90"] = (
            "—" if table == "S5" and not key.startswith("fine_") else interval(r.ci90_lo, r.ci90_hi)
        )
    if table != "S2B":
        row["ci95"] = interval(r.ci95_lo, r.ci95_hi, digits)
    if table == "1":
        row["null"] = -20 if key == "difference_main" else 0
    row["p_raw"] = "—" if r.unit == "%" else raw_p(r.p_raw, table)
    if table in ("1", "S1", "S2B", "S4"):
        row["p_adj"] = "—" if pd.isna(r.p_adj) else f"{r.p_adj:.4f}"
    return row


def run(folder):
    out = BUILD / "tables"
    out.mkdir(exist_ok=True, parents=True)
    stats = pd.read_csv(folder / "estimates.csv").set_index("id")
    app = pd.read_csv(folder / "applicability.csv").set_index("spec")
    for table, keys in ORDER.items():
        src = app if table == "S2A" else stats
        rows = [display(table, key, src.loc[key]) for key in keys]
        pd.DataFrame(rows).to_csv(out / f"table{table}.csv", index=False)
        print(table, len(rows))

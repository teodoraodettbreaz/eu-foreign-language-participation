"""S2B. Within-country GDP changes on the median log-change scale."""

import pandas as pd
from common import DATA, UNIT, panel
from linear import Studies


def run():
    s = Studies("within")
    d = panel()
    factor = d.typical_log.iloc[0] / UNIT
    assert d.typical_log.nunique() == 1
    for name, col, eq in [
        ("H1a", "vol", False),
        ("H1a_wdi", "wdi", False),
        ("H1a_country", "vol", True),
    ]:
        s.calc(
            name,
            d,
            controls=[col],
            country=True,
            target=col,
            scale=factor,
            margin=5,
            equal_country=eq,
        )
    breaks = pd.read_csv(DATA / "clv_volume.csv")
    cross = set()
    for g, b in d.groupby("geo"):
        if (
            breaks[breaks.geo.eq(g) & breaks.year.between(b.year.min(), b.year.max())]
            .clv_note.eq("b")
            .any()
        ):
            cross.add(g)

    s.calc(
        "H1a_no_break",
        d[~d.geo.isin(cross)],
        controls=["vol"],
        target="vol",
        country=True,
        scale=factor,
        margin=5,
    )
    s.save()

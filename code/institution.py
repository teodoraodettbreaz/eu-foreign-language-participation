"""S2B and S3. GDP within regimes and standardised regime contrasts."""

from common import matched
from linear import Studies


def run():
    s = Studies("institutions")
    a = matched()
    spec = [
        ("H1b", a, "wdi", False),
        ("H1b_pre3", a, "wdi3", False),
        ("H1b_country", a, "wdi", True),
    ]
    for key, b, x, eq in spec:
        s.calc(key, b, controls=[x, "mandate"], target=x, margin=5, equal_country=eq)
    for key, b, eq in [("H2", a, False), ("H2_exact", a[a.exact], False), ("H2_country", a, True)]:
        kw = dict(controls=["mandate", "wdi"], equal_country=eq)
        s.calc(key, b, target="mandate", **kw)
        for v in (0, 1):
            s.calc(f"{key}_level{v}", b, standardize={"mandate": v}, **kw)
    for g in sorted(a.geo.unique()):
        s.calc("H2_drop_" + g, a[a.geo != g], controls=["mandate", "wdi"], target="mandate")
    s.save()

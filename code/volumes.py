"""Check chain-linked volumes and published growth rates allowing for rounding."""

from acquire import DATA
from common import KEY
from data_build import estat, save


def run():
    v = estat("deepening/volumes.json")
    assert set(v.na_item) == {"B1GQ"}
    v = v.pivot(index=KEY, columns="unit", values=["value", "status"])
    v.columns = ["_".join(j) for j in v.columns]
    v = v.reset_index().rename(
        columns={
            "time": "year",
            "value_CLV20_EUR_HAB": "clv",
            "status_CLV20_EUR_HAB": "clv_note",
            "value_CLV_PCH_PRE_HAB": "growth_pct",
            "status_CLV_PCH_PRE_HAB": "growth_note",
        }
    )
    v["clv"] = v.clv.astype(float)
    v["growth_pct"] = v.growth_pct.astype(float)
    v["growth_recalculated"] = v.groupby("geo").clv.pct_change(fill_method=None) * 100
    v["growth_gap"] = (v.growth_pct - v.growth_recalculated).abs()
    # Published chain values are multiples of EUR 10. The reported growth rates
    # are rounded to 0.1 pp. Verify consistency allowing only these roundings.
    prev = v.groupby("geo").clv.shift()
    assert v.clv.mod(10).eq(0).all()
    v["round_lo"] = 100 * ((v.clv - 5) / (prev + 5) - 1) - 0.05
    v["round_hi"] = 100 * ((v.clv + 5) / (prev - 5) - 1) + 0.05
    assert v.loc[prev.notna(), "growth_pct"].notna().all()
    assert not ((v.growth_pct < v.round_lo - 1e-10) | (v.growth_pct > v.round_hi + 1e-10)).any()
    save(v, DATA / "clv_volume.csv")

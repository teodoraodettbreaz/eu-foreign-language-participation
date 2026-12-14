"""Link EUU and EU27_2020 using the same lag as the country series."""

import json

import numpy as np
import pandas as pd
from acquire import EU, RAW
from bounds import unit
from data_build import DATA, bank, estat, save


def panel():
    return pd.read_csv(DATA / "country_year_audit.csv")


def link():
    a = estat("estat_gdp_pps.json", EU + ["EU27_2020"])
    assert a.value.notna().all() and a.value.min() > 0
    assert (a.na_item == "B1GQ").all() and (a.freq == "A").all()
    idx = ["geo", "time"]
    p = a.query('unit=="CP_PPS_EU27_2020_HAB"')[idx + ["value", "status"]].rename(
        columns=dict(value="pps", status="pps_flag")
    )
    h = a.query('unit=="PC_EU27_2020_HAB_MPPS_CP"')[idx + ["value", "status"]].rename(
        columns=dict(value="idx", status="idx_flag")
    )
    z = p.merge(h, on=idx, validate="1:1").rename(columns=dict(time="year"))
    z = z.merge(
        z[z.geo == "EU27_2020"][["year", "pps"]].rename(columns={"pps": "eu_pps"}),
        on="year",
        validate="m:1",
    )
    z["index_error"] = abs(100 * z.pps / z.eu_pps - z.idx)
    assert z.index_error.max() < 0.052
    eu = bank("wdi_gdp_EUU.json", mapping={"EU": "EUU"})[["year", "gdp"]].rename(
        columns=dict(gdp="wdi_eu")
    )
    assert len(eu) == 15 and eu.wdi_eu.notna().all()
    assert (
        json.loads((RAW / "wdi_gdp_EUU.json").read_bytes())[0]["lastupdated"]
        == json.loads((RAW / "wdi_gdp.json").read_bytes())[0]["lastupdated"]
    )
    z = z[z.geo != "EU27_2020"].merge(eu, on="year", how="left", validate="m:1")
    z["wdi_eu3"] = np.exp(
        z.year.map(np.log(eu.set_index("year").wdi_eu).sort_index().rolling(3).mean())
    )
    save(z, DATA / "gdp_reference.csv")
    d = panel().merge(z, on=["geo", "year"], how="left", validate="1:1")
    d["z_wdi"] = (d.x - np.log(d.wdi_eu)) / unit
    d["z_pre3"] = (d.x3avg - np.log(d.wdi_eu3)) / unit
    d["z_pps"] = np.log(d.pps / d.eu_pps) / unit
    assert np.isfinite(d[["z_wdi", "z_pre3", "z_pps"]].to_numpy()).all()
    assert len(d) == 275
    save(
        d[
            [
                "geo",
                "time",
                "year",
                "eligible",
                "wdi_eu",
                "wdi_eu3",
                "pps",
                "eu_pps",
                "pps_flag",
                "idx_flag",
                "z_wdi",
                "z_pre3",
                "z_pps",
            ]
        ],
        DATA / "model_references.csv",
    )
    return d


def full_data():
    return panel().merge(
        pd.read_csv(DATA / "model_references.csv"),
        on=["geo", "time", "year", "eligible"],
        validate="1:1",
    )

"""Explicit upstream reconstruction, separate from the statistical checks."""

import acquire
import data_build
import fields
import gdp_link
import language_audit
import pandas as pd
import policy
import scope
import stages
import volumes
from common import DATA, KEY, REBUILT, RESULTS, panel
from data_build import estat, save


def run(allow_revised=False):
    acquire.verify(allow_revised)
    (REBUILT / "complete").unlink(missing_ok=True)
    assert DATA == REBUILT / "data"
    DATA.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    data_build.footnotes()
    data_build.inputs()
    gdp_link.link()
    language_audit.tighten()
    scope.build()
    volumes.run()
    d = panel()
    policy.match(d, policy.code())
    enrolment = pd.read_csv(DATA / "programme_long.csv")
    flags = enrolment.pivot(index=KEY, columns="isced11", values="status")
    d = d.join(flags[["ED34", "ED35"]].isna().all(axis=1).rename("voc_good"), on=KEY)
    save(fields.build(d, estat("deepening/fields.json")), DATA / "fields.csv")
    for track in ("g", "v"):
        d["e" + track] = d["E_" + track] / d["N_" + track]
        d["j" + track + "l"] = d["L_new_" + track] / 100
        d["j" + track + "u"] = d["U_new_" + track] / 100
    save(stages.components(d), RESULTS / "stages.csv")
    (REBUILT / "complete").touch()

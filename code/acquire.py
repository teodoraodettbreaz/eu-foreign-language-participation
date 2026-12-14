"""External source list and checksum verification. No downloads or writes."""

import csv
import hashlib

from common import HERE, RAW, REBUILT

DATA = REBUILT / "data"
EU = "AT BE BG HR CY CZ DK EE FI FR DE EL HU IT LV LT LU NL PL PT RO SK SI ES SE".split()
ISO = "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN ITA LVA LTU LUX NLD POL PRT ROU SVK SVN ESP SWE".split()
MAPPING = dict(zip(EU, ISO))


def verify(allow_revised=False):
    with (HERE / "sources.csv").open(encoding="utf8") as f:
        files = list(csv.DictReader(f))
    problems = []
    for row in files:
        src = RAW / row["file"]
        if not src.is_file():
            problems.append("missing " + row["file"])
        elif hashlib.sha256(src.read_bytes()).hexdigest() != row["sha256"]:
            if allow_revised:
                print("Revised file", row["file"])
            else:
                problems.append("changed " + row["file"])
    if problems:
        raise ValueError(
            "Frozen snapshot required for exact reconstruction. " + ", ".join(problems)
        )
    print("Sources inspected" if allow_revised else "SHA-256 verified", len(files))

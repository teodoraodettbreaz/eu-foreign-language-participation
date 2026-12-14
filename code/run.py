"""Run from the repository root. No network access or changes to reference files."""

import argparse
import os
import runpy
import subprocess
import sys
from pathlib import Path


def main():
    if not __debug__:
        raise SystemExit("Assertions are required. Disable -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "step", choices=["sources", "rebuild", "stats", "checks", "tables", "figures"]
    )
    parser.add_argument("--raw", type=Path, help="read-only input directory outside the repository")
    parser.add_argument(
        "--rebuilt", action="store_true", help="use the optional rebuild for stats or checks"
    )
    parser.add_argument(
        "--computed", action="store_true", help="use build/stats for tables or figures"
    )
    parser.add_argument(
        "--allow-revised",
        action="store_true",
        help="attempt rebuild despite changed source hashes, keeping sample checks",
    )
    args = parser.parse_args()
    if args.allow_revised and args.step != "rebuild":
        parser.error("--allow-revised applies to rebuild")
    here = Path(__file__).resolve().parent
    root = here.parent
    if (args.step in ("sources", "rebuild")) != bool(args.raw):
        parser.error("--raw is required only for sources and rebuild")
    if args.computed and args.step not in ("tables", "figures"):
        parser.error("--computed applies to tables and figures")
    if args.rebuilt and args.step not in ("stats", "checks"):
        parser.error("--rebuilt applies to stats and checks")
    if args.raw:
        raw = args.raw.resolve()
        if raw.is_relative_to(root) or not raw.is_dir():
            parser.error("Select an existing directory outside the repository")
        os.environ["RAW_INPUT"] = str(raw)
    sys.dont_write_bytecode = True
    os.chdir(root)
    build = root / "build"
    for name, folder in [("TMPDIR", "tmp"), ("MPLCONFIGDIR", "mpl"), ("XDG_CACHE_HOME", "cache")]:
        p = build / folder
        p.mkdir(exist_ok=True, parents=True)
        os.environ[name] = str(p)
    os.environ.update(
        MPLBACKEND="Agg",
        OPENBLAS_NUM_THREADS="1",
        USE_REBUILT=str(int(args.rebuilt or args.step == "rebuild")),
        FROM_STATS=str(int(args.computed)),
    )
    from common import OUT, ROOT, SOURCE

    if args.computed and not (OUT / "source.txt").is_file():
        parser.error("Run stats successfully before using --computed")
    if args.rebuilt and not (SOURCE / "complete").is_file():
        parser.error("Run rebuild successfully before using --rebuilt")
    if args.step == "sources":
        import acquire

        acquire.verify()
    elif args.step == "rebuild":
        import rebuild

        rebuild.run(args.allow_revised)
    elif args.step == "stats":
        import analysis

        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "source.txt").unlink(missing_ok=True)
        analysis.run()
        (OUT / "source.txt").write_text(str(SOURCE.relative_to(ROOT)))
    elif args.step == "checks":
        import verify_numerical

        if not (OUT / "source.txt").exists() or (OUT / "source.txt").read_text() != str(
            SOURCE.relative_to(ROOT)
        ):
            parser.error("Run stats first with the same data selection")
        verify_numerical.run()
        for script in ["income.R", "checks.R"]:
            subprocess.run(
                ["Rscript", "--vanilla", str(here / script), str(SOURCE.relative_to(ROOT))],
                check=True,
            )
    elif args.step == "tables":
        import tables

        tables.run(OUT if args.computed else ROOT / "results")
    elif args.step == "figures":
        sys.path.insert(0, str(here / "figures"))
        for f in sorted((here / "figures").glob("fig*.py")):
            runpy.run_path(str(f), run_name="__main__")


if __name__ == "__main__":
    main()

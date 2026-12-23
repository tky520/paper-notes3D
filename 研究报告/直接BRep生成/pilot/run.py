"""Re-run the diagnostic study and compare to the shipped reference CSV files.

Usage: python run.py --cache <path> --out <new_dir> [--fetch]
Without --fetch, only the local byte-verified cache is read.
"""

import argparse
import csv
import math
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def check(expected, observed):
    a, b = rows(expected), rows(observed)
    if len(a) != len(b):
        raise ValueError(f"Row count mismatch in {expected.name}: {len(a)} vs {len(b)}")
    for i, (p, q) in enumerate(zip(a, b), start=1):
        if len(p) != len(q):
            raise ValueError(f"Width mismatch in {expected.name}, line {i}")
        for j, (u, v) in enumerate(zip(p, q), start=1):
            if u == v:
                continue
            try:
                if math.isclose(float(u), float(v), rel_tol=1e-8, abs_tol=1e-12):
                    continue
            except ValueError:
                pass
            raise ValueError(
                f"{expected.name}: row {i}, col {j}, {v!r} vs reference {u!r}"
            )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument(
        "--check-only",
        action="store_true",
        help="Compare an existing run, without recomputing",
    )
    args = ap.parse_args()
    out = args.out.resolve()
    if not args.check_only:
        out.mkdir(exist_ok=False, parents=True)
        with (out / "plate.csv").open("wb") as stream:
            subprocess.run(
                [sys.executable, str(BASE / "check_step.py")], stdout=stream, check=True
            )
        for stage in [
            "probe",
            "projection",
            "alignment",
            "tolerance",
            "contact",
            "heldout",
        ]:
            print("Running", stage, flush=True)
            cmd = [
                sys.executable,
                str(BASE / (stage + ".py")),
                "--cache",
                str(args.cache.resolve()),
                "--out",
                str(out / stage),
            ]
            if stage == "probe" and args.fetch:
                cmd.append("--fetch")
            subprocess.run(cmd, check=True)
        subprocess.run(
            [
                sys.executable,
                str(BASE / "contrast.py"),
                "--folder",
                str(out / "heldout"),
            ],
            check=True,
        )
    expected = sorted((BASE / "results").glob("*.csv"))
    if not expected:
        raise FileNotFoundError("Missing reference CSVs")
    for src in expected:
        hits = list(out.rglob(src.name))
        if len(hits) != 1:
            raise ValueError(f"Expected one file named {src.name}, got {hits}")
        check(src, hits[0])
    if (out / "probe" / "issues.json").read_text("utf8").strip() != "[]":
        raise ValueError("Inspect probe/issues.json before interpreting any gaps")
    print(f"{len(expected)} reference tables match.")


if __name__ == "__main__":
    main()

"""Paired, descriptive cluster bootstrap on saved out-of-file predictions."""

import argparse
import csv
from pathlib import Path

import numpy as np
from probe import write_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", type=Path, required=True)
    opts = ap.parse_args()
    with (opts.folder / "heldout_by_file.csv").open(encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    result = []
    for sigma in ["0.01", "0.05"]:
        rows = [r for r in data if r["sigma"] == sigma]
        pairs = [
            {v["method"]: v for v in rows if v["file"] == f}
            for f in sorted({r["file"] for r in rows})
        ]
        for label in ["distance_tree", "local_tree", "multi_tree", "proxy_labels"]:
            base = "gate_cv"
            dx = np.array(
                [
                    (int(p[label]["ok"]) - int(p[base]["ok"])) / int(p[base]["n"])
                    for p in pairs
                ]
            )
            rng = np.random.default_rng(20261222)
            ci = np.quantile(
                dx[rng.integers(len(dx), size=(10000, len(dx)))].mean(axis=1),
                [0.025, 0.975],
            )
            result.append(
                {
                    "sigma": sigma,
                    "method": label,
                    "baseline": base,
                    "n": len(dx),
                    "win": sum(dx > 0),
                    "tie": sum(dx == 0),
                    "loss": sum(dx < 0),
                    "delta_pp": 100 * dx.mean(),
                    "low": ci[0] * 100,
                    "high": ci[1] * 100,
                }
            )
    write_rows(opts.folder / "contrast.csv", result)


if __name__ == "__main__":
    main()

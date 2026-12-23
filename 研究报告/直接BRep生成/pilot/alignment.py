"""Test a monotone parameter realignment with held-out sample positions.

Use the original 3D curve and the p-curves without changing either geometry.
This is a diagnostic correspondence, not a STEP repair or a uniform bound.
"""

from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAPI import GeomAPI_ProjectPointOnCurve
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from probe import (
    Message,
    diagonal,
    index_parts,
    lift,
    local_file,
    read_manifest,
    read_step,
    write_rows,
)
from scipy.interpolate import PchipInterpolator

EPS = 1e-5


def projection_samples(edge, c, samples, L):
    geom = BRep_Tool.Curve_s(edge, 0.0, 0.0)
    lo, hi = c.FirstParameter(), c.LastParameter()
    step = hi - lo
    if step <= 0:
        raise ValueError("Invalid parameter interval")
    u = np.linspace(0, 1, len(samples))
    times = []
    for t, p in zip(u, samples):
        if t == 0 or t == 1:
            times.append(t)
            continue
        proj = GeomAPI_ProjectPointOnCurve(gp_Pnt(*p), geom, lo, hi)
        guess = [t, 0.0, 1.0] + [
            (proj.Parameter(k + 1) - lo) / step for k in range(proj.NbPoints())
        ]

        def score(v, p=p):
            return np.linalg.norm(c.Value(float(lo + step * v)).Coord() - p) / L

        # Prefer identity at a numerical tie. No ground-truth labels enter the score.
        times.append(min(guess, key=lambda v: (round(score(v), 14), abs(v - t))))
    return np.clip(times, 0.0, 1.0)


def aligned(x, knot_map, curve):
    a = curve.FirstParameter()
    b = curve.LastParameter()
    # Small strictly increasing component + cumulative maximum to avoid reversals.
    base = np.linspace(0, 1, len(knot_map))
    val = 0.999999 * np.maximum.accumulate(knot_map) + 0.000001 * base
    phi = PchipInterpolator(base, val)(x)
    if np.any(np.diff(phi) <= 0):
        raise ValueError("Nonmonotone interpolation")
    return np.asarray([curve.Value(float(a + (b - a) * q)).Coord() for q in phi])


def measure(path, filename):
    shape = read_step(path)
    L = diagonal(shape)
    fs = index_parts(shape, TopAbs_FACE)
    es = index_parts(shape, TopAbs_EDGE)
    sides = defaultdict(list)
    for k in range(1, fs.Extent() + 1):
        face = TopoDS.Face_s(fs.FindKey(k))
        ex = TopExp_Explorer(face, TopAbs_EDGE)
        while ex.More():
            edge = TopoDS.Edge_s(ex.Current())
            ex.Next()
            if BRep_Tool.Degenerated_s(edge):
                continue
            i = es.FindIndex(edge)
            sides[i].append((edge, face))
    for i, pair in sides.items():
        if len(pair) != 2:
            raise ValueError("Expected two sides")
        c = BRepAdaptor_Curve(pair[0][0])
        lo, hi = c.FirstParameter(), c.LastParameter()
        # Use same parameter values as probe.py to identify the diagnostic cohort.
        ts = np.linspace(lo, hi, 33)
        xyz = np.asarray([c.Value(float(t)).Coord() for t in ts])
        sides3 = [lift(e, f, ts)[0] for e, f in pair]
        gap = max(np.linalg.norm(pts - xyz, axis=1).max() for pts in sides3) / L
        if gap <= EPS:
            continue
        # Midpoints are disjoint from every 9/17/33-knot grid.
        x = (np.arange(64) + 0.5) / 64
        baseline = np.array([c.Value(float(lo + (hi - lo) * t)).Coord() for t in x])
        mid = [lift(e, f, lo + (hi - lo) * x)[0] for e, f in pair]
        raw = max(np.linalg.norm(p - baseline, axis=1).max() for p in mid) / L
        test = {"file": filename, "edge": i, "same_t_33": gap, "heldout_raw": raw}
        maps = [projection_samples(e, c, pts, L) for (e, _), pts in zip(pair, sides3)]

        # A nonlearned baseline. Use normalized polyline arc length on each
        # side and the common 3D edge, preserving the supplied seam and endpoints.
        def fraction(points):
            chain = np.r_[
                0.0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))
            ]
            if chain[-1] <= 1e-15:
                raise ValueError("zero length")
            return chain / chain[-1]

        normalized = np.linspace(0, 1, 33)
        length3 = fraction(xyz)
        arc = [np.interp(fraction(pts), length3, normalized) for pts in sides3]
        arc_eval = [aligned(x, q, c) for q in arc]
        test["heldout_arc33"] = (
            max(np.linalg.norm(p - q, axis=1).max() for p, q in zip(mid, arc_eval)) / L
        )
        test["reversals"] = sum(np.any(np.diff(m) < 0) for m in maps)
        for stride in (4, 2, 1):
            n = 32 // stride + 1
            y = [aligned(x, m[::stride], c) for m in maps]
            test["heldout_" + str(n)] = (
                max(np.linalg.norm(p - q, axis=1).max() for p, q in zip(mid, y)) / L
            )
        yield test


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False, parents=True)
    Message.DefaultMessenger_s().ChangePrinters().Clear()
    rows = []
    for r in read_manifest():
        if r["group"] == "examples":
            rows.extend(measure(local_file(r, args.cache, False), r["file"]))
    write_rows(args.out / "alignment.csv", rows)
    print(
        "Selected edges",
        len(rows),
        "nonmonotone raw sides",
        sum(r["reversals"] for r in rows),
    )
    for k in ["heldout_raw", "heldout_arc33", "heldout_9", "heldout_17", "heldout_33"]:
        x = np.array([r[k] for r in rows])
        print(k, int(sum(x > EPS)), float(np.median(x)), float(np.percentile(x, 95)))


if __name__ == "__main__":
    main()

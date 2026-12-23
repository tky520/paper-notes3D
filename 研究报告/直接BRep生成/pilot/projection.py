"""Separate parameter mismatch from a directed point-to-support-surface residual.

A point on a 3D edge may be near its support surface but far from the p-curve
evaluated at the same parameter. We compute two directional, sampled tests.
"""

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAPI import GeomAPI_ProjectPointOnCurve, GeomAPI_ProjectPointOnSurf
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

EPS = 1e-5


def compare(shape, filename):
    fs = index_parts(shape, TopAbs_FACE)
    es = index_parts(shape, TopAbs_EDGE)
    L = diagonal(shape)
    grouped = defaultdict(list)
    for k in range(1, fs.Extent() + 1):
        f = TopoDS.Face_s(fs.FindKey(k))
        ex = TopExp_Explorer(f, TopAbs_EDGE)
        while ex.More():
            e = TopoDS.Edge_s(ex.Current())
            ex.Next()
            if BRep_Tool.Degenerated_s(e):
                continue
            c = BRepAdaptor_Curve(e)
            ts = np.linspace(c.FirstParameter(), c.LastParameter(), 33)
            xyz = np.array([c.Value(float(t)).Coord() for t in ts])
            lifted, _ = lift(e, f, ts)
            distances = np.linalg.norm(xyz - lifted, axis=1) / L
            count = 0
            to_curve = to_surface = 0.0
            # A corresponding point is an upper bound on the closest distance.
            # Therefore only points over the threshold require projection to
            # decide whether any sampled point fails the directed tests.
            if max(distances) > EPS:
                surface = BRep_Tool.Surface_s(f)
                curve = BRep_Tool.Curve_s(e, 0.0, 0.0)
                for j in np.flatnonzero(distances > EPS):
                    try:
                        ps = GeomAPI_ProjectPointOnSurf(gp_Pnt(*xyz[j]), surface)
                        pc = GeomAPI_ProjectPointOnCurve(
                            gp_Pnt(*lifted[j]),
                            curve,
                            c.FirstParameter(),
                            c.LastParameter(),
                        )
                        if ps.NbPoints() < 1:
                            raise ValueError("No surface projection")
                        ds = ps.LowerDistance() / L
                        # Finite interval may have its minimum at an endpoint.
                        dc = min(
                            np.linalg.norm(xyz[u] - lifted[j]) / L for u in [0, -1]
                        )
                        if pc.NbPoints() > 0:
                            dc = min(dc, pc.LowerDistance() / L)
                        if not (np.isfinite(ds) and np.isfinite(dc)):
                            raise ValueError("Projection returned nonfinite result")
                        to_surface = max(to_surface, min(ds, distances[j]))
                        to_curve = max(to_curve, min(dc, distances[j]))
                    except Exception:  # noqa: BLE001 - projection failures are counted by edge
                        count += 1
            grouped[es.FindIndex(e)].append(
                (max(distances), to_surface, to_curve, count)
            )
    for k, observations in grouped.items():
        vals = np.array(observations)
        if len(vals) != 2:
            raise ValueError("Expected two uses")
        if vals[:, 0].max() <= EPS:
            continue
        yield {
            "file": filename,
            "edge": k,
            "same_t_max": vals[:, 0].max(),
            "support_flag": int(vals[:, 1].max() > EPS),
            "curve_flag": int(vals[:, 2].max() > EPS),
            "projection_failures": int(vals[:, 3].sum()),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False, parents=True)
    Message.DefaultMessenger_s().ChangePrinters().Clear()
    rows = []
    for row in read_manifest():
        if row["group"] == "examples":
            shape = read_step(local_file(row, args.cache, False))
            rows.extend(compare(shape, row["file"]))
    write_rows(args.out / "projection.csv", rows)
    print(
        "n edges, support / curve flagged / unresolved",
        len(rows),
        *[
            sum(r[key] > 0 for r in rows)
            for key in ["support_flag", "curve_flag", "projection_failures"]
        ],
    )


if __name__ == "__main__":
    main()

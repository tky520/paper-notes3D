"""In-memory sensitivity check. Never edits any input STEP file."""

import argparse
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepLib import BRepLib
from OCP.ShapeFix import ShapeFix_Edge
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from probe import (
    Message,
    diagnose,
    diagonal,
    index_parts,
    lift,
    local_file,
    read_manifest,
    read_step,
    write_rows,
)


def measure(shape, scale):
    ft = index_parts(shape, TopAbs_FACE)
    et = index_parts(shape, TopAbs_EDGE)
    tolerances, gaps = {}, {}
    for k in range(1, ft.Extent() + 1):
        f = TopoDS.Face_s(ft.FindKey(k))
        ex = TopExp_Explorer(f, TopAbs_EDGE)
        while ex.More():
            e = TopoDS.Edge_s(ex.Current())
            ex.Next()
            if BRep_Tool.Degenerated_s(e):
                continue
            i = et.FindIndex(e)
            if not BRep_Tool.SameParameter_s(e) or not BRep_Tool.SameRange_s(e):
                raise ValueError("Missing common parameter in test input")
            c = BRepAdaptor_Curve(e)
            ts = np.linspace(c.FirstParameter(), c.LastParameter(), 33)
            xyz = np.array([c.Value(float(t)).Coord() for t in ts])
            uv3, _ = lift(e, f, ts)
            gaps[i] = max(
                gaps.get(i, 0.0), float(np.linalg.norm(uv3 - xyz, axis=1).max() / scale)
            )
            tolerances[i] = BRep_Tool.Tolerance_s(e) / scale
    return (np.array([d[i] for i in sorted(d)]) for d in (gaps, tolerances))


def identity(table):
    """Check index stability for re-import using original 3D curve fingerprints."""
    out = []
    for i in range(1, table.Extent() + 1):
        e = TopoDS.Edge_s(table.FindKey(i))
        if BRep_Tool.Degenerated_s(e):
            out.append(None)
            continue
        c = BRepAdaptor_Curve(e)
        u = np.linspace(c.FirstParameter(), c.LastParameter(), 7)
        out.append(tuple(c.Value(float(t)).Coord() for t in u))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    opt = ap.parse_args()
    opt.out.mkdir(parents=True, exist_ok=False)
    Message.DefaultMessenger_s().ChangePrinters().Clear()
    rows = []
    for r in read_manifest():
        if r["group"] != "examples":
            continue
        path = local_file(r, opt.cache, False)
        fingerprint = orig_gap = orig_tol = None
        repaired_tolerances = {}
        for mode in ("import", "fix_edge", "reparam", "tolerance_only"):
            shape = read_step(path)
            edges = index_parts(shape, TopAbs_EDGE)
            if mode == "import":
                L = diagonal(shape)
                fingerprint = identity(edges)
            elif fingerprint != identity(edges):
                raise ValueError("Re-import changed the ordering of 3D edges")
            if mode == "fix_edge":
                fixer = ShapeFix_Edge()
                for i in range(1, edges.Extent() + 1):
                    e = TopoDS.Edge_s(edges.FindKey(i))
                    if not BRep_Tool.Degenerated_s(e):
                        fixer.FixSameParameter(e)
            if mode == "reparam":
                BRepLib.SameParameter_s(shape, 1e-5 * L, True)
                repaired_tolerances = {
                    i: BRep_Tool.Tolerance_s(TopoDS.Edge_s(edges.FindKey(i)))
                    for i in range(1, edges.Extent() + 1)
                }
            if mode == "tolerance_only":
                # Negative control. Reuse only increased edge tolerances on a fresh import.
                # Check below that the sampled residuals of the fresh import are unchanged.
                edit = BRep_Builder()
                if len(repaired_tolerances) != edges.Extent():
                    raise ValueError("Mismatched edge count")
                for i, value in repaired_tolerances.items():
                    edge = TopoDS.Edge_s(edges.FindKey(i))
                    if not BRep_Tool.Degenerated_s(
                        edge
                    ) and value > BRep_Tool.Tolerance_s(edge):
                        edit.UpdateEdge(edge, value)
            gap, tol = measure(shape, L)
            if mode == "tolerance_only" and not np.allclose(
                gap, orig_gap, rtol=0, atol=1e-12
            ):
                raise ValueError("Gap has changed in tolerance control")
            if mode == "import":
                orig_gap, orig_tol = gap, tol
            now = index_parts(shape, TopAbs_EDGE)
            if now.Extent() != edges.Extent() or not all(
                edges.FindKey(k).IsSame(now.FindKey(k))
                for k in range(1, edges.Extent() + 1)
            ):
                raise RuntimeError("Unexpected reordering of underlying edges")
            ok, status = diagnose(shape, True)
            rows.append(
                dict(
                    file=r["file"],
                    mode=mode,
                    exact=int(ok),
                    n=len(gap),
                    over_fixed=int(sum(gap > 1e-5)),
                    gap_max=gap.max(),
                    tol_max=tol.max(),
                    tol_increased=int(sum(tol > orig_tol + 1e-12)),
                    tol_decreased=int(sum(tol < orig_tol - 1e-12)),
                    max_tol_ratio=(tol / orig_tol).max(),
                    gap_changed=int(sum(abs(gap - orig_gap) > 1e-12)),
                    **status,
                )
            )
    write_rows(opt.out / "repair.csv", rows)
    for m in ("import", "fix_edge", "reparam", "tolerance_only"):
        sub = [r for r in rows if r["mode"] == m]
        print(
            m,
            {
                k: int(sum(i[k] for i in sub))
                for k in (
                    "exact",
                    "n",
                    "over_fixed",
                    "tol_increased",
                    "tol_decreased",
                    "gap_changed",
                    "InvalidCurveOnSurface",
                )
            },
        )


if __name__ == "__main__":
    main()

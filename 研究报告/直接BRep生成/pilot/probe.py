"""Audit STEP coedges and isolate correspondence under controlled geometry errors.

Only the public source manifest, code and aggregate diagnostics are distributed.
No CAD generator is trained or sampled. See README.md for protocol and limits.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve, BRepAdaptor_Curve2d, BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.gp import gp_Pnt, gp_Vec
from OCP.IFSelect import IFSelect_RetDone
from OCP.Message import Message
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import (
    TopAbs_EDGE,
    TopAbs_FACE,
    TopAbs_FORWARD,
    TopAbs_REVERSED,
    TopAbs_SOLID,
)
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_IndexedMapOfShape

BASE = Path(__file__).resolve().parent
N = 33
TOOL = BRep_Tool
SIN1 = math.sin(math.radians(1.0))


def read_manifest():
    with (BASE / "sources.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def local_file(row, folder, fetch):
    # Cache keyed by SHA-256 avoids unsafe paths and deduplicates identical blobs.
    digest = row["sha256"]
    if len(digest) != 64 or any(c not in "abcdef0123456789" for c in digest):
        raise ValueError("Bad SHA-256")
    path = folder / (digest + ".step")
    if not path.exists() and fetch:
        url = row["source"]
        u = urlsplit(url)
        if u.scheme != "https" or u.netloc != "raw.githubusercontent.com":
            raise ValueError("Expected a public GitHub raw URL")
        with urlopen(url, timeout=60) as handle:
            data = handle.read(10_000_000)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected download: {url}")
        folder.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Need {row['file']} in {folder} by digest. See README.md.")
    return path


def index_parts(shape, kind):
    table = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape, kind, table)
    return table


def read_step(path):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or reader.TransferRoots() < 1:
        raise ValueError(f"STEP import failed: {path}")
    return reader.OneShape()


def diagonal(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    return math.sqrt(box.SquareExtent())


def lift(edge, face, ts):
    """Evaluate each p-curve in its native common edge parameter, without a second reversal."""
    uv = BRepAdaptor_Curve2d(edge, face)
    surface = BRepAdaptor_Surface(face)
    pts, ns = [], []
    for t in ts:
        x = uv.Value(float(t))
        p, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
        surface.D1(x.X(), x.Y(), p, du, dv)
        pts.append(p.Coord())
        v = du.Crossed(dv)
        ns.append(v.Normalized().Coord() if v.Magnitude() > 1e-12 else (np.nan,) * 3)
    return np.array(pts), np.array(ns)


def diagnose(shape, exact):
    chk = BRepCheck_Analyzer(shape, True, False, exact)
    valid = chk.IsValid()
    codes = Counter()
    if exact and not valid:
        for kind in (TopAbs_FACE, TopAbs_EDGE):
            items = index_parts(shape, kind)
            for i in range(1, items.Extent() + 1):
                result = chk.Result(items.FindKey(i))
                if result is None:
                    continue
                statuses = set(result.Status())
                result.InitContextIterator()
                while result.MoreShapeInContext():
                    statuses.update(result.StatusOnShape())
                    result.NextShapeInContext()
                codes.update(status.name for status in statuses)
    return valid, {
        s: codes["BRepCheck_" + s]
        for s in (
            "UnorientableShape",
            "InvalidCurveOnSurface",
            "InvalidSameParameterFlag",
        )
    }


def audit(path, row, problems):
    model = read_step(path)
    exact, code_counts = diagnose(read_step(path), True)
    fast, _ = diagnose(read_step(path), False)
    faces = index_parts(model, TopAbs_FACE)
    edges = index_parts(model, TopAbs_EDGE)
    uses, face_list = defaultdict(list), {}
    for fi in range(1, faces.Extent() + 1):
        face = TopoDS.Face_s(faces.FindKey(fi))
        face_list[fi] = face
        ex = TopExp_Explorer(face, TopAbs_EDGE)
        while ex.More():
            e = TopoDS.Edge_s(ex.Current())
            ei = edges.FindIndex(e)
            if not ei:
                raise RuntimeError("Edge lookup failed")
            uses[ei].append((fi, e))
            ex.Next()

    scale = diagonal(model)
    groups, usable = defaultdict(list), defaultdict(list)
    cnt = Counter()
    residuals, tolerances = [], []
    kind = {
        k: BRepAdaptor_Surface(v).GetType().name.replace("GeomAbs_", "")
        for k, v in face_list.items()
    }
    diagnostics = []
    for ei in range(1, edges.Extent() + 1):
        edge = TopoDS.Edge_s(edges.FindKey(ei))
        if TOOL.Degenerated_s(edge):
            cnt["degenerate"] += 1
            continue
        if len(uses[ei]) != 2:
            cnt["other_use_count"] += 1
            continue
        (fa, ea), (fb, eb) = sorted(uses[ei], key=lambda t: t[0])
        if {ea.Orientation(), eb.Orientation()} != {TopAbs_FORWARD, TopAbs_REVERSED}:
            cnt["orientation_other"] += 1
        if fa == fb:
            cnt["same_face"] += 1
            cnt["seam"] += int(TOOL.IsClosed_s(edge, face_list[fa]))
        else:
            groups[fa, fb].append(ei)
        cnt["two_use"] += 1
        if not (TOOL.SameParameter_s(edge) and TOOL.SameRange_s(edge)):
            cnt["unsynced"] += 1
            continue
        try:
            c = BRepAdaptor_Curve(edge)
            ts = np.linspace(c.FirstParameter(), c.LastParameter(), N)
            curve = np.array([c.Value(float(t)).Coord() for t in ts])
            a, na = lift(ea, face_list[fa], ts)
            b, nb = lift(eb, face_list[fb], ts)
            gap = max(np.linalg.norm(x - curve, axis=1).max() for x in (a, b))
            if not np.isfinite(gap):
                raise ValueError("Nonfinite residual")
            tol = TOOL.Tolerance_s(edge)
            residuals.append(float(gap / scale))
            tolerances.append(float(tol / scale))
            cnt["over_tol"] += int(gap > tol + 1e-12 * scale)
            cnt["over_fixed"] += int(gap / scale > 1e-5)
            if fa != fb:
                cross = np.linalg.norm(np.cross(na[1:-1], nb[1:-1]), axis=1)
                cnt["near_tangent"] += int(np.all(cross <= SIN1))
                max_angle = float(np.rad2deg(np.arcsin(np.clip(cross.max(), 0, 1))))
                pair_type = "+".join(sorted((kind[fa], kind[fb])))
                diagnostics.append(
                    (ei, fa, fb, pair_type, max_angle, gap / scale, tol / scale)
                )
                for degree, key in [(0.1, "near01"), (1.0, "near1"), (5.0, "near5")]:
                    cnt[key] += int(max_angle <= degree)
                cnt["missing_normals"] += int(not np.isfinite(cross).all())
                usable[fa, fb].append((ei, a / scale, b / scale))
        except Exception as exc:  # noqa: BLE001 - record each OCCT binding failure for the audit
            cnt["lift_failed"] += 1
            problems.append((row["file"], ei, type(exc).__name__, str(exc)[:240]))

    # A simple graph discards self-incidences and distinguishes no parallel edges.
    multi = {k: v for k, v in groups.items() if len(v) >= 2}
    extra = sum(len(v) - 1 for v in multi.values())
    assert cnt["two_use"] == cnt["same_face"] + len(groups) + extra
    assert edges.Extent() == cnt["degenerate"] + cnt["two_use"] + cnt["other_use_count"]
    q = lambda xs, v: float(np.quantile(xs, v)) if xs else ""
    stats = {
        "group": row["group"],
        "file": row["file"],
        "sha256": row["sha256"],
        "solids": index_parts(model, TopAbs_SOLID).Extent(),
        "valid": int(fast),
        "exact_mode": int(exact),
        **code_counts,
        "diag": scale,
        "faces": faces.Extent(),
        "edges": edges.Extent(),
        **{
            k: cnt[k]
            for k in (
                "degenerate",
                "other_use_count",
                "two_use",
                "orientation_other",
                "same_face",
                "seam",
                "unsynced",
                "lift_failed",
                "over_tol",
                "over_fixed",
                "near_tangent",
                "missing_normals",
                "near01",
                "near1",
                "near5",
            )
        },
        "distinct_pairs": len(groups),
        "multi_pairs": len(multi),
        "multi_edges": sum(map(len, multi.values())),
        "extra_edges": extra,
        "max_multiplicity": max(map(len, groups.values()), default=0),
        "sampled": len(residuals),
        "gap_q95": q(residuals, 0.95),
        "gap_max": q(residuals, 1),
        "edge_tol_q95": q(tolerances, 0.95),
    }
    trials = [v for k, v in usable.items() if k in multi and len(v) == len(multi[k])]
    features = Counter()
    for edge, fa, fb, kind, angle, gap, tol in diagnostics:
        features[
            (kind, int(angle <= 0.1), int(angle <= 1), int(angle <= 5), int(gap > 1e-5))
        ] += 1
    return (
        stats,
        trials,
        [
            {
                "group": row["group"],
                "file": row["file"],
                "surface_types": k[0],
                "angle_le_0_1": k[1],
                "angle_le_1": k[2],
                "angle_le_5": k[3],
                "gap_gt_1e_5": k[4],
                "n_edges": v,
            }
            for k, v in sorted(features.items())
        ],
    )


def arc_samples(pts, k=17):
    """Resample a noisy open polyline at equal arc intervals. No GT correspondence is used."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    if d[-1] <= 1e-15:
        return np.repeat(pts[:1], k, axis=0)
    targets = np.linspace(0, d[-1], k)
    return np.stack([np.interp(targets, d, v) for v in pts.T], axis=1)


def observation(curves, sigma, rng):
    # Five i.i.d. Gaussian displacements per curve, interpolated in sample order.
    # Closed curves use common endpoint noise. Rotation of the start point is not
    # simulated, so this is an easier task than matching arbitrarily trimmed loops.
    result = []
    for p in curves:
        knots = rng.standard_normal((5, 3))
        if np.linalg.norm(p[0] - p[-1]) < 1e-7:
            knots[-1] = knots[0]
        u = np.linspace(0, 4, len(p))
        noise = np.stack([np.interp(u, np.arange(5), v) for v in knots.T], axis=1)
        q = arc_samples(p + sigma * noise)
        result.append(q if rng.random() < 0.5 else q[::-1])
    return np.asarray(result)


def costs(x, y):
    """Distances are squared, normalized by the squared file bounding-box diagonal."""
    a = x[:, None, :, :]
    b = y[None, :, :, :]
    centroid = ((a.mean(2) - b.mean(2)) ** 2).sum(-1)
    p = ((a - b) ** 2).sum(-1)
    q = ((a - b[:, :, ::-1, :]) ** 2).sum(-1)
    ends = np.minimum(p[:, :, [0, -1]].mean(2), q[:, :, [0, -1]].mean(2))
    ordered = np.minimum(p.mean(2), q.mean(2))
    # Equivalent to the pairwise squared Euclidean formula with O(m² k²) storage.
    flat = a.reshape(-1, 3)
    oth = b.reshape(-1, 3)
    from scipy.spatial.distance import cdist

    dd = cdist(flat, oth, "sqeuclidean").reshape(len(x), x.shape[1], len(y), y.shape[1])
    chamfer = (dd.min(3).mean(1) + dd.min(1).mean(2)) / 2
    return (
        ("centroid", centroid),
        ("endpoints", ends),
        ("chamfer", chamfer),
        ("ordered", ordered),
    )


def test_pairs(trials, seed, repeats):
    """Conditional on known incident face pairs and multiplicities, hide only edge IDs."""
    from scipy.optimize import linear_sum_assignment

    observations = []
    for sigma in (0, 0.001, 0.005, 0.01, 0.02):
        rng = np.random.default_rng(seed)  # paired noise draws across scales
        for trial_index, group in enumerate(trials):
            m = len(group)
            totals = defaultdict(Counter)
            for _ in range(repeats):
                p = rng.permutation(m)
                x = observation([u[1] for u in group], sigma, rng)
                y = observation([group[j][2] for j in p], sigma, rng)
                for name, cost in costs(x, y):
                    if name == "ordered":
                        greedy = cost.argmin(axis=1)
                        ok = p[greedy] == np.arange(m)
                        totals["ordered_greedy"].update(
                            correct=int(ok.sum()), exact=int(ok.all())
                        )
                    ri, cj = linear_sum_assignment(cost)
                    ok = p[cj] == ri
                    totals[name].update(correct=int(ok.sum()), exact=int(ok.all()))
            for name, z in totals.items():
                observations.append(
                    {
                        "pair": trial_index,
                        "m": m,
                        "sigma": sigma,
                        "cost": name,
                        "n_trials": repeats,
                        "n_edges": m * repeats,
                        **z,
                    }
                )
    return observations


def write_rows(path, records):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def aggregate(pairs):
    result = []
    for group in ("examples", "tests", "occt", "all"):
        for sigma in sorted({r["sigma"] for r in pairs}):
            for metric in sorted({r["cost"] for r in pairs}):
                subset = [
                    r
                    for r in pairs
                    if r["sigma"] == sigma
                    and r["cost"] == metric
                    and (group == "all" or r["group"] == group)
                ]
                if not subset:
                    continue
                counts = {
                    k: sum(r[k] for r in subset)
                    for k in ("n_edges", "correct", "n_trials", "exact")
                }
                by_file = defaultdict(list)
                for r in subset:
                    by_file[r["file"]].append(r)
                macro = np.mean(
                    [
                        sum(r["correct"] for r in v) / sum(r["n_edges"] for r in v)
                        for v in by_file.values()
                    ]
                )
                result.append(
                    dict(
                        group=group,
                        sigma=sigma,
                        cost=metric,
                        files=len(by_file),
                        pairs=len(subset),
                        **counts,
                        edge_acc=counts["correct"] / counts["n_edges"],
                        group_acc=counts["exact"] / counts["n_trials"],
                        macro_file_acc=macro,
                    )
                )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download missing public STEP files after checking the manifest",
    )
    parser.add_argument(
        "--out", type=Path, required=True, help="New directory, must not yet exist"
    )
    parser.add_argument("--repeats", type=int, default=32)
    opt = parser.parse_args()
    if opt.repeats < 1:
        parser.error("positive repeats required")
    Message.DefaultMessenger_s().ChangePrinters().Clear()
    all_stats, pairs, seen, problems, angles = [], [], set(), [], []
    opt.out.mkdir(parents=True, exist_ok=False)
    for row in read_manifest():
        digest = row["sha256"]
        if digest in seen:
            continue
        seen.add(digest)
        path = local_file(row, opt.cache, opt.fetch)
        stats, trials, features = audit(path, row, problems)
        angles.extend(features)
        all_stats.append(stats)
        pairs.extend(
            dict(group=row["group"], file=row["file"], **v)
            for v in test_pairs(trials, int(digest[:16], 16), opt.repeats)
        )
    write_rows(opt.out / "contacts.csv", angles)
    write_rows(opt.out / "inventory.csv", all_stats)
    write_rows(opt.out / "pair_trials.csv", pairs)
    write_rows(opt.out / "pair_summary.csv", aggregate(pairs))
    (opt.out / "issues.json").write_text(
        json.dumps(problems, indent=2), encoding="utf-8"
    )
    print(f"{len(all_stats)} unique files, {len(problems)} lift exceptions")


if __name__ == "__main__":
    main()

"""A deliberately local, oracle-controlled experiment on imported design geometry.

Keep the true plane(s), cylinder axis and adjacency fixed. Perturb the center and
radius, then compare local snapping with a joint Euclidean projection. No model
is trained. The tangent labels are geometric proxies, not design annotations.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
from OCP.Message import Message
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from probe import index_parts, local_file, read_manifest, read_step, write_rows


def observations(model):
    """Group supporting planes by cylinder face. Retain every parallel-axis adjacency."""
    table = index_parts(model, TopAbs_FACE)
    edges = index_parts(model, TopAbs_EDGE)
    faces = {}
    uses = defaultdict(list)
    groups = defaultdict(list)
    for fi in range(1, table.Extent() + 1):
        face = TopoDS.Face_s(table.FindKey(fi))
        faces[fi] = BRepAdaptor_Surface(face)
        exp = TopExp_Explorer(face, TopAbs_EDGE)
        while exp.More():
            edge = TopoDS.Edge_s(exp.Current())
            if not BRep_Tool.Degenerated_s(edge):
                uses[edges.FindIndex(edge)].append(fi)
            exp.Next()
    for pair in uses.values():
        if len(pair) != 2 or len(set(pair)) != 2:
            continue
        fc, fp = pair
        if faces[fc].GetType() == GeomAbs_Plane:
            fc, fp = fp, fc
        if (
            faces[fc].GetType() != GeomAbs_Cylinder
            or faces[fp].GetType() != GeomAbs_Plane
        ):
            continue
        cyl = faces[fc].Cylinder()
        pln = faces[fp].Plane()
        axis = np.array(cyl.Axis().Direction().Coord())
        normal = np.array(pln.Axis().Direction().Coord())
        if abs(axis @ normal) > 1e-6:
            continue
        basis = np.array(
            [cyl.XAxis().Direction().Coord(), cyl.YAxis().Direction().Coord()]
        )
        dist = (
            normal @ (np.array(cyl.Location().Coord()) - pln.Location().Coord())
        ) / cyl.Radius()
        n = basis @ normal
        # Plane equation n . (center_shift/R) + dist = side * (r/R).
        groups[fc].append((fp, n[0], n[1], dist))
    return groups


def convert(spec):
    u = np.unique(np.asarray(spec), axis=0)
    N = u[:, 1:3]
    b = u[:, 3]
    side = np.where(b >= 0, 1.0, -1.0)
    return np.c_[N, -side], -b


def project(x, A, y):
    if not len(y):
        return x.copy()
    return x + (y - x @ A.T) @ np.linalg.pinv(A, rcond=1e-8).T


def evaluate(A, y, n_trials, seed, noise):
    rng = np.random.default_rng(seed)
    ideal = np.array([0.0, 0.0, 1.0])
    x = ideal + noise * rng.normal(size=(n_trials, 3))
    tangent = np.abs(np.abs(y) - 1) <= 1e-5
    sharp = np.abs(y) < 1 - 1e-4
    AT = A[tangent]
    yt = y[tangent]
    trial = {}
    trial["raw"] = x
    trial["oracle_joint"] = project(x, AT, yt)
    v = x.copy()
    for a, b in zip(AT, yt):
        v = project(v, a[None], np.array([b]))
    trial["oracle_one_sweep"] = v
    for k in [2, 4, 8, 32]:
        v = x.copy()
        for _ in range(k):
            for a, b in zip(AT, yt):
                v = project(v, a[None], np.array([b]))
        trial["oracle_sweeps" + str(k)] = v
    for k in (1, 2, 3, 4, 5, 6, 8):
        # Orientation inferred by the perturbed offset, not the reference sign.
        predicted_side = np.where(x[:, :2] @ A[:, :2].T - y >= 0, 1.0, -1.0)
        pa = np.broadcast_to(A, (n_trials, *A.shape)).copy()
        pa[:, :, 2] = -predicted_side
        gap = (pa * x[:, None, :]).sum(-1) - y
        chosen = np.abs(gap) <= k * noise
        v = x.copy()
        for mask in np.unique(np.c_[chosen, predicted_side], axis=0):
            active = mask[: len(y)] > 0
            rows = (chosen == active).all(1) & (predicted_side == mask[len(y) :]).all(1)
            j = np.flatnonzero(rows)[0]
            v[rows] = project(x[rows], pa[j, active], y[active])
        trial["gate_" + str(k)] = v
        # A support plane known to meet the cylinder cannot have |d| > r.
        # Thus an observation outside can be assigned a tangent alternative too.
        if k in (2, 3, 4, 5):
            choice = (np.abs(x[:, :2] @ A[:, :2].T - y) - x[:, 2, None]) >= -k * noise
            v = x.copy()
            for mask in np.unique(np.c_[choice, predicted_side], axis=0):
                active = mask[: len(y)] > 0
                rows = (choice == active).all(1) & (
                    predicted_side == mask[len(y) :]
                ).all(1)
                j = np.flatnonzero(rows)[0]
                v[rows] = project(x[rows], pa[j, active], y[active])
            trial["one_sided_" + str(k)] = v
    for name, v in trial.items():
        err = np.linalg.norm(v - ideal, axis=1)
        residual = np.abs(v @ AT.T - yt)
        ok = (residual <= 1e-5).all(1) & (v[:, 2] > 0)
        miss = np.abs(v[:, :2] @ A[sharp, :2].T - y[sharp]) >= v[:, 2, None] - 1e-8
        yield {
            "method": name,
            "trials": n_trials,
            "tangent_ok": int(ok.sum()),
            "has_tangent": int(tangent.any()),
            "n_tangent": int(tangent.sum()),
            "rank": int(np.linalg.matrix_rank(AT, tol=1e-8)) if len(AT) else 0,
            "n_sharp": int(sharp.sum()),
            "lost_cuts": int(miss.sum()),
            "joint_ok": int((ok & ~miss.any(1)).sum()),
            "sqerr_sum": float(err @ err),
            "worse": int((err > np.linalg.norm(x - ideal, axis=1) + 1e-10).sum()),
        }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--trials", type=int, default=128)
    args = ap.parse_args()
    if args.trials < 1:
        ap.error("positive trials required")
    args.out.mkdir(exist_ok=False, parents=True)
    Message.DefaultMessenger_s().ChangePrinters().Clear()
    cases = []
    by_file = defaultdict(Counter)
    for row in read_manifest():
        if row["group"] != "examples":
            continue
        model = read_step(local_file(row, args.cache, False))
        for face, spec in observations(model).items():
            A, y = convert(spec)
            sharp = np.abs(y) < 1 - 1e-4
            tangent = np.abs(np.abs(y) - 1) <= 1e-5
            cases.append(
                {
                    "file": row["file"],
                    "face": face,
                    "pairs": len(y),
                    "tangent": int(tangent.sum()),
                    "sharp": int(sharp.sum()),
                    "unassigned": int((~(tangent | sharp)).sum()),
                }
            )
            if not (sharp | tangent).all():
                continue
            for sigma in (0.001, 0.01, 0.05):
                seed = int(row["sha256"][:16], 16) + face
                for r in evaluate(A, y, args.trials, seed, sigma):
                    m = r["method"]
                    for bucket, keep in [
                        ("all", True),
                        ("two_tangent", r["n_tangent"] == 2),
                        ("tangent", r["n_tangent"] > 0),
                        ("sharp", r["n_sharp"] > 0),
                    ]:
                        if keep:
                            z = by_file[(row["file"], sigma, bucket, m)]
                            z.update(
                                {
                                    k: r[k]
                                    for k in (
                                        "trials",
                                        "tangent_ok",
                                        "lost_cuts",
                                        "joint_ok",
                                        "sqerr_sum",
                                        "worse",
                                    )
                                }
                            )
                            z["total_cuts"] += r["trials"] * r["n_sharp"]
                            z["faces"] += 1
    write_rows(args.out / "contact_cases.csv", cases)
    records = []
    agg = defaultdict(Counter)
    for (name, noise, bucket, method), v in sorted(by_file.items()):
        records.append(dict(file=name, sigma=noise, subset=bucket, method=method, **v))
        z = agg[noise, bucket, method]
        z.update(v)
        z["files"] += 1
    write_rows(args.out / "contact_by_file.csv", records)
    table = []
    for (noise, bucket, method), z in sorted(agg.items()):
        table.append(
            dict(
                sigma=noise,
                subset=bucket,
                method=method,
                **z,
                rms=float(np.sqrt(z["sqerr_sum"] / z["trials"])),
                local_pass=z["joint_ok"] / z["trials"],
            )
        )
    write_rows(args.out / "contact_summary.csv", table)
    print(len(cases), "cylinder faces examined")


if __name__ == "__main__":
    main()

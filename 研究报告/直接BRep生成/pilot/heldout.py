"""Leave-one-design-file-out check on local plane/cylinder constraints.

Inputs are a noisy cylinder and the true supporting planes, rotation axis and
face adjacency. A tiny classifier tests the value of local context. This is
neither an unconditional sampler nor an end-to-end B-rep experiment.
"""

import argparse
from collections import Counter
from pathlib import Path

import numpy as np
from contact import convert, observations
from probe import Message, local_file, read_manifest, read_step, write_rows
from sklearn.tree import DecisionTreeClassifier


def get_groups(cache):
    groups = []
    for row in read_manifest():
        if row["group"] != "examples":
            continue
        s = read_step(local_file(row, cache, False))
        for face, spec in observations(s).items():
            A, y = convert(spec)
            tangent = np.abs(np.abs(y) - 1) <= 1e-5
            if not (tangent | (np.abs(y) < 1 - 1e-4)).all():
                continue
            counts = Counter(r[0] for r in spec)
            multi = np.array([counts[j] for j in np.unique([r[0] for r in spec])])
            groups.append((row, face, A[:, :2], y, tangent, multi))
    return groups


def features(N, y, multi, x):
    # Only the signed distance relative to the noisy radius is observed.
    p = x[:, :2] @ N.T - y
    d = np.abs(p) / np.maximum(x[:, 2, None], 1e-9) - 1
    n = N.shape[0]
    other = np.full_like(d, 2.0)
    cos = np.zeros_like(d)
    if n > 1:
        for j in range(n):
            ids = np.arange(n) != j
            other[:, j] = np.min(np.abs(d[:, ids]), axis=1)
            cos[:, j] = np.max(np.abs(N[j] @ N[ids].T))
    return np.stack(
        [d, np.abs(d), other, cos, np.full_like(d, n), np.broadcast_to(multi, d.shape)],
        axis=2,
    )


def score(N, y, x, labels, pred):
    sign = np.where(x[:, :2] @ N.T - y >= 0, 1.0, -1.0)
    v = x.copy()
    for mask in np.unique(np.c_[pred, sign], axis=0):
        k = len(labels)
        active, side = mask[:k].astype(bool), mask[k:]
        if not active.any():
            continue
        rows = (pred == active).all(1) & (sign == side).all(1)
        A = np.c_[N, -side][active]
        v[rows] += (y[active] - x[rows] @ A.T) @ np.linalg.pinv(A, rcond=1e-8).T
    true_e = v[:, :2] @ N.T - y
    delta = np.abs(true_e) - v[:, 2, None]
    ok_t = (np.abs(delta[:, labels]) <= 1e-5).all(1)
    ok_c = (delta[:, ~labels] < -1e-8).all(1)
    success = ok_t & ok_c & (v[:, 2] > 0)
    return Counter(
        n=len(v),
        ok=int(success.sum()),
        tangent=len(v) * int(labels.sum()),
        cut=len(v) * int((~labels).sum()),
        miss=int((~pred[:, labels]).sum()),
        false_snap=int(pred[:, ~labels].sum()),
        cut_lost=int((delta[:, ~labels] >= -1e-8).sum()),
        err2=float(((v - np.array([0.0, 0.0, 1.0])) ** 2).sum()),
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    Message.DefaultMessenger_s().ChangePrinters().Clear()
    args.out.mkdir(exist_ok=False, parents=True)
    data = get_groups(args.cache)
    outputs = []
    # Independent perturbations within each train/test file. Split by file before fitting.
    for sigma in (0.01, 0.05):
        values = []
        for row, face, N, y, z, multi in data:
            rng = np.random.default_rng([20261222, int(row["sha256"][:8], 16), face])
            x = np.array([0.0, 0.0, 1.0]) + rng.normal(size=(64, 3)) * sigma
            values.append((row["file"], N, y, z, x, features(N, y, multi, x)))
        for left in sorted({v[0] for v in values}):
            train = [v for v in values if v[0] != left]
            test = [v for v in values if v[0] == left]
            X = np.vstack([v[-1].reshape(-1, 6) for v in train])
            Y = np.concatenate([np.tile(v[3], len(v[4])) for v in train])
            assert len(X) == len(Y)
            # Tune only on training files. Equal cost per adjacency, not per file.
            ks = np.arange(0.25, 10.01, 0.25)
            k = float(min(ks, key=lambda a: np.mean((X[:, 0] >= -a * sigma) != Y)))
            models = {}
            for label, n in (
                ("distance_tree", 2),
                ("local_tree", 5),
                ("multi_tree", 6),
            ):
                models[label] = (
                    n,
                    DecisionTreeClassifier(
                        max_depth=4, min_samples_leaf=32, random_state=7
                    ).fit(X[:, :n], Y),
                )
            totals = {l: Counter() for l in ["gate_cv", *models, "proxy_labels"]}
            for _, N, y, z, x, f in test:
                methods = {
                    "gate_cv": f[:, :, 0] >= -k * sigma,
                    "proxy_labels": np.broadcast_to(z, f.shape[:2]),
                }
                for label, (n, clf) in models.items():
                    methods[label] = clf.predict(f[:, :, :n].reshape(-1, n)).reshape(
                        f.shape[:2]
                    )
                for l, p in methods.items():
                    totals[l].update(score(N, y, x, z, p))
            for method, total in totals.items():
                outputs.append(
                    dict(
                        sigma=sigma,
                        file=left,
                        method=method,
                        selected_k=(k if method == "gate_cv" else ""),
                        **total,
                    )
                )
    write_rows(args.out / "heldout_by_file.csv", outputs)
    table = []
    for noise, method in sorted({(v["sigma"], v["method"]) for v in outputs}):
        vals = [z for z in outputs if z["sigma"] == noise and z["method"] == method]
        counts = {k: sum(z[k] for z in vals) for k in total}
        table.append(
            dict(
                sigma=noise,
                method=method,
                files=len(vals),
                **counts,
                micro=counts["ok"] / counts["n"],
                macro=np.mean([z["ok"] / z["n"] for z in vals]),
                rms=np.sqrt(counts["err2"] / counts["n"]),
            )
        )
    write_rows(args.out / "heldout.csv", table)
    for r in table:
        print(
            r["sigma"],
            r["method"],
            round(r["micro"], 5),
            round(r["macro"], 5),
            r["cut_lost"],
            r["miss"],
            r["false_snap"],
            round(r["rms"], 6),
        )


if __name__ == "__main__":
    main()

"""One command runs the new paired pilot, verifies traces against Ene, saves CSV and demo data."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor
import argparse
import csv
import json
import numpy as np
from model import (
    HERE,
    RESULTS,
    average_ranks,
    fit,
    simulate,
    decode,
    bursts,
    Pathway,
    V,
    Q,
    READ,
    MODES,
    SEEDS,
)

LABELS = MODES + ("initial",)


def mean(x):
    y = np.asarray(x)
    return float(y[np.isfinite(y)].mean()) if np.isfinite(y).any() else None


def median(x):
    y = np.array([v for v in x if v is not None and np.isfinite(v)])
    return float(np.median(y)) if y.size else None


def rank_corr(x, y):
    mask = np.isfinite(y)
    if mask.sum() < 3 or np.ptp(y[mask]) == 0 or np.ptp(x[mask]) == 0:
        return None
    return float(np.corrcoef(average_ranks(x[mask]), average_ranks(y[mask]))[0, 1])


def check_spikes(path, w, x, log, steps, indices):
    path.set(w)
    assert len(path.nn.axons) == int(np.count_nonzero(w))
    for r in indices:
        actual = path.fire(x[r], steps)
        expected = np.flatnonzero(log[r].ravel())
        assert np.array_equal(actual, expected), (r, actual, expected)
    return len(indices)


def assess(seed, check=True):
    trained, demo, epochs, rng = fit(seed)
    nets, d = trained["w"], trained["d"]
    n = np.tile(np.arange(1, 11), 40)
    levels = n / 10
    h = np.clip(levels + rng.normal(0, 0.03, len(n)), 0.0, 1.0)
    # Same amount of measurement noise expressed on the common physical scale.
    q = np.clip(n + rng.normal(0, 0.3, len(n)), 1, 10)
    xs = [bursts(rng, h, 6, READ), bursts(rng, q, 6, READ, True)]
    half = np.clip(n / 20 + rng.normal(0, 0.03, len(n)), 0.0, 1.0)
    alt = bursts(rng, half, 6, READ)
    liquid = np.tile(np.arange(1, 21) / 2, 20)
    water = np.clip(liquid / 10 + rng.normal(0, 0.03, len(liquid)), 0.0, 1.0)
    water_x = bursts(rng, water, 6, READ)
    ec_n = np.tile(np.arange(1, 11), 50)
    currents = [bursts(rng, ec_n / 10, 16, 50), bursts(rng, ec_n, 16, 50, True)]
    rows = []
    tests = [{"n": i} for i in range(1, 11)]
    correct = 0
    paths = [Pathway(ds) for ds in d]
    for m, w in zip(LABELS, nets):
        preds = []
        ec = []
        for j, (x, values) in enumerate(zip(xs, [Q, V])):
            u = w[None, j]
            g = d[None, j]
            counts, events = simulate(u, g, x, log=True)
            estimate = decode(counts, values)
            preds.append(estimate if j == 0 else estimate * 10)
            responses, testlog = simulate(u, g, currents[j], 50, True)
            # Zero spontaneous activity at rest, checked in the actual graph.
            ec.append(float(responses.sum(1).mean()))
            if check:
                ids = range(400) if m == "body" else range(0, 40)
                correct += check_spikes(paths[j], w[j], x, events, READ, ids)
                correct += check_spikes(
                    paths[j], w[j], currents[j], testlog, 50, range(10)
                )
                assert paths[j].fire([], 50).size == 0
            if m == "body":
                for z, rec in enumerate(tests):
                    ids = np.flatnonzero(n == z + 1)
                    valid = ids[np.isfinite(estimate[ids])]
                    pick = valid[0] if len(valid) else ids[0]
                    rec["AB"[j]] = dict(
                        mean=mean(estimate[ids]),
                        count=len(valid),
                        src=x[pick].tolist(),
                        dst=np.flatnonzero(events[pick].ravel()).tolist(),
                        trial=int(pick // 10) + 1,
                    )
        a, b = preds
        err = np.abs(a - n)
        err2 = np.abs(b - n)
        # 0..1 penalized error. Silence receives 1, any actual error <= 1.
        p1 = float(np.nan_to_num(err / 10, nan=1.0).mean())
        p2 = float(np.nan_to_num(err2 / 10, nan=1.0).mean())
        both = np.isfinite(err) & np.isfinite(err2)
        di = (ec[0] - ec[1]) / sum(ec) if sum(ec) > 0 else None
        other = decode(simulate(w[None, 0], d[None, 0], alt), Q)
        fill = decode(simulate(w[None, 0], d[None, 0], water_x), Q)
        history = [r for r in epochs if r["mode"] == m]
        stable = len(history) >= 3 and all(r["change"] < 0.01 for r in history[-3:])
        rows.append(
            dict(
                seed=seed,
                mode=m,
                a=mean(err),
                b=mean(err2),
                coverageA=float(np.isfinite(a).mean()),
                coverageB=float(np.isfinite(b).mean()),
                paired_gap=mean((err2 - err)[both]),
                both=int(both.sum()),
                lossA=p1,
                lossB=p2,
                gap=p2 - p1,
                ecA=ec[0],
                ecB=ec[1],
                di=di,
                rho=rank_corr(h, a),
                rhoB=rank_corr(q, b),
                thin_rho=rank_corr(half, other),
                thin_mae=mean(abs(other - n)),
                thin_coverage=float(np.isfinite(other).mean()),
                water_rho=rank_corr(water, fill),
                water_mae=mean(abs(fill - liquid)),
                water_coverage=float(np.isfinite(fill).mean()),
                lift_before=demo["lift_error"][0],
                lift_after=demo["lift_error"][-1],
                nA=int((w[0] > 0).sum()),
                nB=int((w[1] > 0).sum()),
                born=history[-1]["born"] if history else 0,
                lost=history[-1]["lost"] if history else 0,
                stable=int(stable),
            )
        )
    demo["tests"] = tests
    return rows, demo, epochs, trained, correct


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def summary(rows):
    result = []
    for mode in LABELS:
        group = [r for r in rows if r["mode"] == mode]
        values = {
            k: median([r[k] for r in group])
            for k in rows[0]
            if k not in ("mode", "seed")
        }
        values["stable"] = sum(r["stable"] for r in group)
        result.append(dict(mode=mode, **values))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    root = RESULTS
    root.mkdir(exist_ok=True)
    records, curves = [], []
    checks = 0
    with ProcessPoolExecutor(max_workers=args.jobs) as executor:
        for i, (rows, demo, epochs, arrays, verified) in enumerate(
            executor.map(assess, SEEDS)
        ):
            seed = SEEDS[i]
            print(seed, "verified", verified, "traces", flush=True)
            checks += verified
            if i == 0:
                first = demo
            records.extend(rows)
            curves.extend(epochs)
            np.savez_compressed(root / f"net_{seed}.npz", **arrays)
    agg = summary(records)
    write_csv(root / "runs.csv", records)
    write_csv(root / "epochs.csv", curves)
    write_csv(root / "summary.csv", agg)
    first["summary"] = [s for s in agg if s["mode"] not in ("initial", "direct")]
    first["direct"] = next(s for s in agg if s["mode"] == "direct")
    first["checks"] = checks
    (HERE / "demo.json").write_text(
        json.dumps(first, allow_nan=False, separators=(",", ":")), encoding="utf-8"
    )
    for s in agg:
        print(
            s["mode"],
            *[
                round(s[f], 3) if s[f] is not None else None
                for f in (
                    "a",
                    "b",
                    "coverageA",
                    "coverageB",
                    "lossA",
                    "lossB",
                    "di",
                    "rho",
                    "thin_rho",
                )
            ],
        )


if __name__ == "__main__":
    main()

"""Paired audit of 10 independent network initialisations, not 4,000 independent subjects."""

from itertools import product
import json
import csv
import numpy as np
from run import HERE, LABELS, SEEDS, write_csv, summary
from model import (
    RESULTS,
    average_ranks,
    Pathway,
    calibrate,
    contact_signal,
    RATE,
    MODES,
)

OUT = RESULTS


def wilcoxon(x):
    # Conditional two-sided sign-flip distribution of the signed rank statistic.
    x = np.array(x)
    x = x[x != 0]
    if not len(x):
        return 1.0
    ranks = average_ranks(abs(x))
    observed = abs(ranks @ np.sign(x))
    draws = np.array(list(product([-1, 1], repeat=len(x))))
    return float((np.abs(draws @ ranks) >= observed).mean())


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [
            {k: (v if k == "mode" else float(v)) for k, v in row.items()}
            for row in csv.DictReader(f)
        ]


def report(data):
    def column(label):
        m, k = label.split(".")
        return np.array([data[i, m][k] for i in SEEDS])

    rows = []

    def pair(left, right):
        x = column(left) - (column(right) if isinstance(right, str) else right)
        low, med, high = np.quantile(x, [0.25, 0.5, 0.75])
        rows.append(
            dict(
                left=left,
                right=right,
                negative=int(sum(x < 0)),
                positive=int(sum(x > 0)),
                q1=float(low),
                median_difference=float(med),
                q3=float(high),
                wilcoxon_p=wilcoxon(x),
            )
        )

    for m in ["body", "none", "sync", "wrong", "mirror", "direct", "shuffled", "fixed"]:
        pair(m + ".a", m + ".b")
        pair(m + ".di", 0)
    for m in [
        "none",
        "wrong",
        "sync",
        "mirror",
        "initial",
        "direct",
        "shuffled",
        "high",
        "low",
        "fixed",
        "shuffled_stress",
    ]:
        for metric in ["a", "b", "lossA", "gap", "rho"]:
            pair("body." + metric, m + "." + metric)
    for key in ["thin_rho", "water_rho", "thin_mae", "water_mae"]:
        pair("body." + key, "initial." + key)
    pair("body.ecA", "shuffled.ecA")
    pair("body.lift_after", "body.lift_before")
    pair("body.paired_gap", 0)
    write_csv(OUT / "paired.csv", rows)
    for r in rows:
        if r["left"] in [
            "body.a",
            "body.gap",
            "body.b",
            "mirror.a",
            "body.paired_gap",
            "body.ecA",
            "body.lift_after",
            "body.thin_rho",
            "body.water_rho",
        ]:
            print(
                r["left"],
                r["right"],
                r["negative"],
                r["positive"],
                *[
                    round(r[k], 4)
                    for k in ("q1", "median_difference", "q3", "wilcoxon_p")
                ],
            )


def main():
    demo = json.loads((HERE / "demo.json").read_text(encoding="utf-8"))
    records = read(OUT / "runs.csv")
    data = {(r["seed"], r["mode"]): r for r in records}
    epochs = read(OUT / "epochs.csv")
    assert len(records) == len(SEEDS) * len(LABELS) == len(data)
    assert len(epochs) == len(SEEDS) * len(MODES) * 30
    assert demo["seed"] == SEEDS[0]
    for s in SEEDS:
        tmp = np.load(OUT / f"net_{s}.npz")
        w, d = tmp["w"], tmp["d"]
        assert np.array_equal(w[-1, 0], w[-1, 1].T) and np.array_equal(d[0], d[1].T)
        assert np.array_equal(w[LABELS.index("fixed")] > 0, w[-1] > 0)
        assert np.all((w >= 0) & (w <= 1))
        assert np.array_equal(np.sort(tmp["rates"][:, 0]), np.sort(tmp["rates"][:, -1]))
        assert np.all(tmp["rates"][:, 6] == 0.0002) and np.all(
            tmp["rates"][:, 7] == 0.002
        )
        assert np.all((tmp["rates"] >= 0.0002) & (tmp["rates"] <= 0.002))
        # Equal measured height produces identical early spikes independently of block count.
        p, _, e, mat, pos = calibrate(
            np.random.default_rng(np.random.SeedSequence(s).spawn(10)[0])
        )
        assert np.array_equal(mat, tmp["lift_w"]) and np.array_equal(
            pos, tmp["positions"]
        )
        same, _ = contact_signal(np.array([4 / 10, 8 / 20]), pos, p)
        assert np.array_equal(*same)
        for k, m in enumerate(LABELS):
            r = data[s, m]
            assert (
                r["nA"] + r["nB"]
                == np.count_nonzero(w[k])
                == np.count_nonzero(w[-1]) + r["born"] - r["lost"]
            )
            assert abs((r["ecA"] - r["ecB"]) / (r["ecA"] + r["ecB"]) - r["di"]) < 1e-12
            assert np.isclose(
                r["lossA"], r["coverageA"] * r["a"] / 10 + 1 - r["coverageA"]
            )
            assert np.isclose(
                r["lossB"], r["coverageB"] * r["b"] / 10 + 1 - r["coverageB"]
            )
        if s != SEEDS[0]:
            continue
        for direction, letter in enumerate("AB"):
            assert np.array_equal(w[0, direction].ravel(), demo["frames"][-1][letter])
            assert np.array_equal(w[-1, direction].ravel(), demo["frames"][0][letter])
            p = Pathway(d[direction])
            p.set(w[0, direction])
            for trial in demo["tests"]:
                assert p.fire(trial[letter]["src"]).tolist() == trial[letter]["dst"]
        frames = demo["frames"]
        for f in frames:
            assert f["born"] - f["lost"] + np.count_nonzero(w[-1]) == np.count_nonzero(
                f["A"]
            ) + np.count_nonzero(f["B"])
            assert np.isclose(f["eta"], RATE * (0.1 + 0.9 * f["stress"]))
    # Report paired results and check the values actually exported into the page.
    for saved, computed in zip(
        read(OUT / "summary.csv"), summary(records), strict=True
    ):
        assert saved == computed
    report(data)
    print(
        "H2 A, neutral, reversed:",
        sum(data[s, "body"]["di"] > 0.2 for s in SEEDS),
        sum(abs(data[s, "none"]["di"]) < 0.1 for s in SEEDS),
        sum(data[s, "mirror"]["di"] < -0.2 for s in SEEDS),
    )
    print("H1 rho >= .70:", sum(data[s, "body"]["rho"] >= 0.7 for s in SEEDS))
    print(
        "Calibrated stops, wiring, stress, forward and reverse traces, coverage and aggregates OK."
    )


if __name__ == "__main__":
    main()

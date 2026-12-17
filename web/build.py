"""Сборка автономной страницы из сохранённого опыта. Нужен только Python 3."""

import csv
import json
from pathlib import Path
import math
from statistics import median

base = Path(__file__).resolve().parent
output = base.parent
src = output / "experiment"
raw = json.loads((src / "demo.json").read_text(encoding="utf-8-sig"))
with (output / "results" / "runs.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))


def verify(v):
    if isinstance(v, list):
        for x in v:
            verify(x)
    elif isinstance(v, dict):
        for x in v.values():
            verify(x)
    elif v is not None and not (isinstance(v, (int, float)) and math.isfinite(v)):
        raise ValueError("Ожидались числовые данные")


data = {
    k: raw[k]
    for k in ["seed", "seeds", "lift", "lift_error", "frames", "delays", "tests"]
}
verify(data)
assert len(data["lift"]) == len(data["tests"]) == 10 and data["seeds"] == 10
assert [x["step"] for x in data["frames"]] == list(range(0, 3001, 100))
assert all(
    len(frame[d]) == len(data["delays"][d]) == 400
    for d in "AB"
    for frame in data["frames"]
)
assert all(
    0 <= item[d]["count"] <= 40 and item["n"] == i
    for i, item in enumerate(data["tests"], 1)
    for d in "AB"
)
modes = [
    "initial",
    "body",
    "direct",
    "mirror",
    "none",
    "sync",
    "wrong",
    "shuffled",
    "fixed",
    "low",
    "high",
    "shuffled_stress",
]
summary = {}
original = {x["mode"]: x for x in [*raw["summary"], raw["direct"]]}
for mode in modes:
    series = [r for r in rows if r["mode"] == mode]
    assert len({int(r["seed"]) for r in series}) == len(series) == 10
    metrics = {}
    for key in [
        "a",
        "b",
        "di",
        "coverageA",
        "coverageB",
        "thin_mae",
        "ecA",
        "thin_rho",
        "water_rho",
        "stable",
    ]:
        vals = [float(r[key]) for r in series if r[key]]
        val = sum(vals) if key == "stable" else median(vals)
        if mode != "initial":
            assert math.isclose(original[mode][key], val)
        metrics[key] = val
    verify(metrics)
    summary[mode] = metrics
by_mode = {
    m: {int(r["seed"]): r for r in rows if r["mode"] == m} for m in ["body", "mirror"]
}
assert all(float(r["a"]) < float(r["b"]) for r in by_mode["body"].values())
assert all(float(r["a"]) > float(r["b"]) for r in by_mode["mirror"].values())
data["summary"] = summary
template = (base / "page.html").read_text(encoding="utf-8")
assert template.count("__ENE_DATA__") == 1
payload = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
page = template.replace("__ENE_DATA__", payload)
assert not any(
    x.lower() in page.lower()
    for x in [
        "C:/",
        "C:\\",
        "file://",
        "@gmail",
        "__ENE_DATA__",
        "fetch(",
        "localStorage",
    ]
)
(output / "index.html").write_bytes(page.encode("utf8"))
(output / ".nojekyll").write_bytes(b"")
print("OK", len(page.encode("utf8")), "bytes;", len(rows), "rows verified")

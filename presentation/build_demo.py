"""Embed the local measured demo.json into a standalone presentation HTML."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads(
        (HERE.parent / "experiment" / "demo.json").read_text(encoding="utf-8-sig")
    )
    for key in (
        "seed",
        "seeds",
        "V",
        "Q",
        "lift",
        "lift_error",
        "delays",
        "frames",
        "tests",
        "summary",
    ):
        if key not in data:
            raise ValueError(f"Missing demo field: {key}")
    assert len(data["V"]) == len(data["Q"]) == 20
    assert len(data["lift"]) == len(data["tests"]) == 10
    assert all(len(f["A"]) == len(f["B"]) == 400 for f in data["frames"])
    assert all(len(data["delays"][direction]) == 400 for direction in ("A", "B"))
    payload = json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).replace("</", "<\\/")
    template = (HERE / "template.html").read_text(encoding="utf-8")
    assert template.count("__DATA__") == 1
    target = HERE / "index.html"
    target.write_text(
        template.replace("__DATA__", payload), encoding="utf-8", newline="\n"
    )
    print(f"{target.name}: {target.stat().st_size} bytes, {len(data['frames'])} frames")


if __name__ == "__main__":
    main()

"""Offline only. Consume one legacy XP JSON per aircraft station."""

import json
import math
import sys
from pathlib import Path

here = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def summarize(folder):
    heights = {}
    for name, view in read(here / "aircraft.json")["views"].items():
        d = read(folder / (name + ".json"))
        if len(view["pose"]) != len(d["VEHX"]) or any(
            abs(a - b) > t
            for a, b, t in zip(
                view["pose"], d["VEHX"], [1e-7, 1e-7, 0.05, 0.1, 0.1], strict=True
            )
        ):
            raise ValueError("Check VEHX " + name)

        def value(key, d=d):
            v = float(d["sim/flightmodel/position/" + key])
            if not math.isfinite(v):
                raise ValueError(key)
            return v

        alt = value("elevation")
        if abs(alt - view["pose"][2]) > 0.1 or value("y_agl") <= 0:
            raise ValueError("Check altitude " + name)
        heights[name] = alt - value("y_agl")
    drift = heights["anchor-end"] - heights["anchor"]
    if abs(drift) > 0.01:
        raise ValueError("Repeat anchor drift exceeds screening tolerance")
    for key, section in read(here / "sections.json")["sections"].items():
        a, b = heights[key + "-in"], heights[key + "-out"]
        print(
            key,
            "inside minus outside (aircraft proxy)",
            round(a - b, 4),
            "model minus outside (assumed anchor)",
            round(heights["anchor"] + section["edge_xyz_m"][2] - b, 4),
            "m",
        )
    print(
        "anchor repeat delta",
        round(drift, 4),
        "m; proxies only, not rendered step heights",
    )


if __name__ == "__main__":
    summarize(Path(sys.argv[1]))

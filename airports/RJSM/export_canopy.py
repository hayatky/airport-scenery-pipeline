# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage a single night spill for the departure fixture in the XP entry terminal."""

import argparse
import json
import math
from pathlib import Path

from PIL import Image

from airports.RJSM.export_terminal import archive
from targets.xplane12.bundle import compile_overlay


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("terminal", "dsftool", "lights"):
        cli.add_argument("--" + key, type=Path, required=True)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    records = [s.split() for s in args.lights.read_text(errors="replace").splitlines()]
    name = "full_custom_halo_night"
    if not any(r[:3] == ["LIGHT_PARAM_DEF", name, "9"] for r in records) or not any(
        r[:2] == ["SPILL_HW_DIR", name] and r[-1] == "0" for r in records
    ):
        raise ValueError("Check night spill support in lights.txt")
    terminal = args.terminal / "off"
    (obj,) = terminal.rglob("*_Trim.obj")
    rows = [s.split() for s in obj.read_text().splitlines() if s.strip()]
    vt = [list(map(float, r[1:])) for r in rows if r[0] == "VT"]
    ix = [int(k) for r in rows if r[0].startswith("IDX") for k in r[1:]]
    (lit,) = [r[1] for r in rows if r[0] == "TEXTURE_LIT"]
    im = Image.open(obj.parent / lit).convert("RGB")
    spans = [tuple(map(int, r[1:])) for r in rows if r[0] == "TRIS"]
    assert len(spans) == 4
    for lod, (start, count) in enumerate(spans[:3]):
        pts = [
            vt[j]
            for j in ix[start : start + count]
            if abs(vt[j][0] + 15) < 0.76
            and abs(vt[j][2] - 18.6) < 0.18
            and abs(vt[j][1] - 2.89) < 0.09
        ]
        assert len(pts) == 36
        bounds = [(round(min(v), 4), round(max(v), 4)) for v in zip(*pts, strict=True)]
        assert bounds[:3] == [(-15.74, -14.26), (2.81, 2.97), (18.425, 18.775)]
        u, v = [sum(pair) / 2 for pair in bounds[-2:]]
        rgb = im.getpixel((int(u * im.width), int((1 - v) * im.height)))
        assert max(rgb) > 0
        print("fixture", lod, bounds[:3], rgb)
    # Offset along the underside towards the door to avoid the column centreline.
    pos = [-15.48, -18.60, 2.76]
    aim = [-16.65, -20.15, 0]
    d = [(a - p) / math.dist(aim, pos) for a, p in zip(aim, pos, strict=True)]
    half = math.radians(30)
    size = 5.25
    color = [1, 0.75, 0.48]
    assert math.acos(-d[2]) + half < math.pi / 2
    assert pos[1] + size * max(0, math.cos(math.acos(d[1]) - half)) < -15.15
    params = [
        pos[0],
        pos[2],
        -pos[1],
        *[0.125 * c for c in color],
        1,
        size,
        d[0],
        d[2],
        -d[1],
        math.cos(half),
    ]
    pack = out / "Custom Scenery/RJSM_Departure_Canopy"
    dest = pack / "objects/Departure.obj"
    dest.parent.mkdir(parents=True)
    dest.write_text(
        "I\n800\nOBJ\nTEXTURE\nPOINT_COUNTS 0 0 0 0\nATTR_LOD 0 250\nLIGHT_PARAM "
        + name
        + " "
        + " ".join(f"{k:.8f}" for k in params)
        + "\n"
    )
    lines = (terminal / "overlay.txt").read_text().splitlines()
    header = lines[
        : next(i for i, line in enumerate(lines) if line.startswith("OBJECT_DEF "))
    ]
    assert all("exclude" not in s for s in header)
    places = {s.split(" ", 2)[2] for s in lines if s.startswith("OBJECT ")}
    (place,) = places
    assert place == "141.387777 40.696502 5"
    compile_overlay(
        out,
        pack,
        args.dsftool,
        40,
        141,
        [*header, "OBJECT_DEF objects/Departure.obj", "OBJECT 0 " + place],
    )
    decoded = (out / "decoded.txt").read_text().splitlines()
    assert [s for s in decoded if s.startswith("OBJECT_DEF ")] == [
        "OBJECT_DEF objects/Departure.obj"
    ]
    assert [s for s in decoded if s.startswith("OBJECT ")] == [
        next(
            s
            for s in (terminal / "decoded.txt").read_text().splitlines()
            if s.startswith("OBJECT 0 ")
        )
    ]
    assert all("exclude" not in s for s in decoded)
    (out / "lights.json").write_text(
        json.dumps(
            [
                dict(
                    name="Departure",
                    pos=pos,
                    direction=d,
                    angle=60,
                    color=color,
                    preview_W=8,
                    throw=size,
                )
            ],
            indent=2,
        )
    )
    archive(
        out,
        "canopy",
        {f.relative_to(out).as_posix(): f for f in pack.rglob("*") if f.is_file()},
    )


if __name__ == "__main__":
    main()

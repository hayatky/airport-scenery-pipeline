# SPDX-License-Identifier: GPL-3.0-or-later
"""Check both handoffs against the independently stored source geometry."""

import json
import math
import struct
import sys
from collections import Counter
from pathlib import Path


def check_model(path, count=None):
    with path.open("rb") as f:
        magic, version, size, n, kind = struct.unpack("<4sIII4s", f.read(20))
        if (magic, version, size, kind) != (b"glTF", 2, path.stat().st_size, b"JSON"):
            raise ValueError(path)
        model = json.loads(f.read(n))
    (mesh,) = model["meshes"]
    (primitive,) = mesh["primitives"]
    attrs = primitive["attributes"]
    if not {"POSITION", "TANGENT", "NORMAL", "TEXCOORD_0"}.issubset(attrs):
        raise ValueError(path)
    pos = model["accessors"][attrs["POSITION"]]
    triangles = model["accessors"][primitive["indices"]]["count"] // 3
    if count is not None and (
        triangles != count or pos["min"][1] != 0 or pos["max"][1] != 0
    ):
        raise ValueError(path)
    if not all("bufferView" in im for im in model["images"]):
        raise ValueError(path)
    return triangles, pos["count"]


def points(path):
    # DSFTool groups polygons by definition. Keep point order within each group.
    result = []
    for block in path.read_text().split("BEGIN_POLYGON ")[1:]:
        header = block.splitlines()[0]
        coords = [
            tuple(map(float, row.split()[1:3]))
            for row in block.splitlines()
            if row.startswith("POLYGON_POINT ")
        ]
        result.append((header, coords))
    return result


def check(root):
    layers = json.loads((root / "layers.json").read_text())
    if not all(r["passed"] for r in layers.values()):
        raise ValueError("Layer inspection failed")
    batches = json.loads((root / "mesh.json").read_text())["batches"]
    placements = json.loads((root / "projected.json").read_text())
    if {p["name"] for p in placements} != set(batches) or any(
        p["enabled"] for p in placements
    ):
        raise ValueError("Unexpected projected layers")
    stats = [
        check_model(root / "projected" / f"{key}.glb", len(batch["triangles"]))
        for key, batch in batches.items()
    ]
    furniture = Counter(
        p["asset"] for p in json.loads((root / "furniture.json").read_text())
    )
    for asset in furniture:
        check_model(root / f"{asset}.glb")
    offsets = []
    groups = Counter(
        f["properties"]["layer"]
        for f in json.loads((root / "ground.geojson").read_text())["features"]
    )
    for key, n in groups.items():
        src = root / "xp" / f"{key}.txt"
        dst = src.with_suffix(".decoded")
        if dst.read_text().count("BEGIN_POLYGON ") != n:
            raise ValueError(key)
        remaining = points(dst)
        for head, original in points(src):
            # Order is not stable even within one definition. Match each ring once.
            candidates = [
                (math.dist(original[0], coords[0]), i)
                for i, (label, coords) in enumerate(remaining)
                if head == label and len(original) == len(coords)
            ]
            _, index = min(candidates)
            decoded, restored = remaining.pop(index)
            if head != decoded or len(restored) != len(set(restored)):
                raise ValueError((key, head, decoded))
            for (x, y), (a, b) in zip(original, restored, strict=True):
                offsets.append(math.hypot((x - a) * 84512, (y - b) * 111048))
    if max(offsets) > 0.02:
        raise ValueError(max(offsets))
    report = dict(
        polygons=sum(groups.values()),
        xp_layers=len(groups),
        xp_max_delta_m=max(offsets),
        xp_vertices=len(offsets),
        projected_glbs=len(stats),
        projected_triangles=sum(t for t, _ in stats),
        projected_vertices=sum(v for _, v in stats),
        instances=furniture,
        warnings=Counter(w["rule"] for r in layers.values() for w in r["warnings"]),
    )
    print(json.dumps(report, indent=2))
    (root / "verify.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    check(Path(sys.argv[1]))

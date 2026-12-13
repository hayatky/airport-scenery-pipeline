# SPDX-License-Identifier: GPL-3.0-or-later
"""Check a smoke OBJ8 against the glass swatch and four expected LOD buckets."""

import itertools
from pathlib import Path

BOUNDS = (0, 500, 2000, 8000, 16000)


def validate(data: str, folder: Path, base: str):
    rows = [line.split() for line in data.splitlines() if line.strip()]
    if rows[:3] != [["I"], ["800"], ["OBJ"]] or "BLEND_GLASS" in data:
        raise ValueError("Expected scenery OBJ8 without BLEND_GLASS")
    for key, suffix in (
        ("TEXTURE", ""),
        ("TEXTURE_NORMAL", "_NML"),
        ("TEXTURE_LIT", "_LIT"),
    ):
        name = f"{base}{suffix}.png"
        if [r[1:] for r in rows if r[0] == key] != [[name]] or not (
            folder / name
        ).is_file():
            raise ValueError(key)
    if rows.count(["NORMAL_METALNESS"]) != 1 or [
        float(r[1]) for r in rows if r[0] == "GLOBAL_specular"
    ] != [1.0]:
        raise ValueError("Invalid normal metalness or specular")
    vt = [tuple(map(float, r[-2:])) for r in rows if r[0] == "VT"]
    indices = [int(k) for r in rows if r[0] in ("IDX", "IDX10") for k in r[1:]]
    if [r[1:] for r in rows if r[0] == "POINT_COUNTS"] != [
        [str(len(vt)), "0", "0", str(len(indices))]
    ] or any(i < 0 or i >= len(vt) for i in indices):
        raise ValueError("Invalid OBJ index table")
    ranges = []
    draws = []
    used = []
    for op, *args in rows:
        if op == "ATTR_LOD":
            ranges.append(tuple(map(float, args)))
            draws.append([])
        if op == "TRIS":
            start, count = map(int, args)
            if (
                not draws
                or start < 0
                or count <= 0
                or count % 3
                or start + count > len(indices)
            ):
                raise ValueError("Invalid TRIS range")
            used.extend(range(start, start + count))
            for idx in indices[start : start + count]:
                u, v = vt[idx]
                draws[-1].append(u > 0.78 and v > 0.78)
    if ranges != list(itertools.pairwise(BOUNDS)) or sorted(used) != list(
        range(len(indices))
    ):
        raise ValueError("Invalid LOD or incomplete TRIS coverage")
    for i, count in enumerate((120, 96, 84, 36)):
        glass = 36 if i < 3 else 0
        if draws[i] != [False] * (count * 3 - glass) + [True] * glass:
            raise ValueError(f"LOD{i}: wrong triangle count or glass draw order")
    return [len(d) // 3 for d in draws]

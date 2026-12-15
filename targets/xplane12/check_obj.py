# SPDX-License-Identifier: GPL-3.0-or-later
"""Check a scenery OBJ8 against the glass region and four expected LOD buckets."""

import itertools
from pathlib import Path

BOUNDS = (0, 500, 2000, 8000, 16000)


def validate(
    data: str,
    folder: Path,
    base: str,
    *,
    expected=((120, 12), (96, 12), (84, 12), (36, 0)),
    part=None,
    has_glass=True,
    glass_lods=(0, 1, 2),
    glass_region=(0.78, 0.78, 1, 1),
):
    """Expected pairs are total and glass triangles for each LOD."""
    left, bottom, right, top = glass_region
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
                draws[-1].append(has_glass and left < u <= right and bottom < v <= top)
    bounds = list(itertools.pairwise(BOUNDS))
    if part is not None:
        if len(expected) != 4 or any(
            count < 0 or glass != (count if part == "Glass" else 0)
            for count, glass in expected
        ):
            raise ValueError("Invalid part allocation")
        active = [i for i, (count, _) in enumerate(expected) if count]
        if active and active[0]:
            if not ranges or ranges[0] != (0, BOUNDS[active[0]]) or draws[0]:
                raise ValueError("Expected empty initial LOD starting at zero")
            ranges.pop(0)
            draws.pop(0)
        if (
            not active
            or ranges != [bounds[i] for i in active]
            or any(
                len(draw) != 3 * expected[i][0]
                for i, draw in zip(active, draws, strict=True)
            )
            or sorted(used) != list(range(len(indices)))
        ):
            raise ValueError("Invalid part LOD or incomplete TRIS coverage")
        return [count for count, _ in expected]
    if ranges != bounds or sorted(used) != list(range(len(indices))):
        raise ValueError("Invalid LOD or incomplete TRIS coverage")
    if len(expected) != 4:
        raise ValueError("Expected four LODs")
    for i, (count, glass_count) in enumerate(expected):
        if (
            count <= 0
            or not 0 <= glass_count <= count
            or (glass_count > 0) != (has_glass and i in glass_lods)
        ):
            raise ValueError("Unexpected glass allocation")
        glass = 3 * glass_count
        if draws[i] != [False] * (count * 3 - glass) + [True] * glass:
            raise ValueError(f"LOD{i}: wrong triangle count or glass draw order")
    return [len(d) // 3 for d in draws]


def validate_atlas(
    data, folder, base, expected, glass_uv, has_glass=None, glass_lods=(0, 1, 2)
):
    """Use the actual panel UV bounds, leaving the whole atlas opaque without glass."""
    if has_glass is None:
        has_glass = bool(glass_uv)
    if has_glass != bool(glass_uv):
        raise ValueError("Glass UVs disagree with has_glass")
    if not has_glass:
        return validate(data, folder, base, expected=expected, has_glass=False)
    u, v = zip(*glass_uv, strict=True)
    epsilon = 0.00001
    region = (min(u) - epsilon, min(v) - epsilon, max(u) + epsilon, max(v) + epsilon)
    return validate(
        data,
        folder,
        base,
        expected=expected,
        glass_region=region,
        glass_lods=glass_lods,
    )

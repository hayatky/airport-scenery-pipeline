# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline simulator-only pole origin check. Never export dump lines or asset names."""

import hashlib
import math
import sys
import zipfile
from pathlib import Path


def local(lon, lat):
    phi = math.radians(40.698706083)
    w = 1 - 0.00669437999014 * math.sin(phi) ** 2
    e = math.radians(lon - 141.377077611) * 6378137 * math.cos(phi) / math.sqrt(w)
    n = math.radians(lat - 40.698706083) * 6378137 * (1 - 0.00669437999014) / w**1.5
    h = math.radians(4.998856)
    return e * math.cos(h) - n * math.sin(h), e * math.sin(h) + n * math.cos(h)


def sections(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("wrong trial zip")
    with zipfile.ZipFile(path) as z:
        data = z.read(
            "Custom Scenery/RJSM_B05_EastTrial/objects/RJSM_B05MainEast_Opaque.obj"
        )
    v = []
    ix = []
    for line in data.decode().splitlines():
        r = line.split()
        if not r:
            continue
        if r[0] == "VT":
            x, z, y = map(float, r[1:4])
            v.append((x, -y, z))
        elif r[0] in ("IDX", "IDX10"):
            ix.extend(map(int, r[1:]))
        elif r[0] == "TRIS":
            start, count = map(int, r[1:])
            if start:
                raise ValueError("unexpected LOD0")
            break
    return [[v[i] for i in ix[k : k + 3]] for k in range(0, count, 3)]


def gaps(x, y, triangles):
    # Intersect each face with a vertical plane through the origin of the light.
    samples = []
    for tri in triangles:
        start = len(samples)
        for a, b in zip(tri, tri[1:] + tri[:1], strict=True):
            if a[0] == x:
                samples.append(a[1:])
            if (a[0] > x) != (b[0] > x):
                t = (x - a[0]) / (b[0] - a[0])
                samples.append(tuple(a[i] + t * (b[i] - a[i]) for i in (1, 2)))

        points = samples[start:]
        for v, z in points:
            for w, h in points:
                for cut in (0.69, 7.25):
                    if z < cut < h:
                        samples.append((v + (w - v) * (cut - z) / (h - z), cut))

    def gap(lo, hi):
        return round(
            min((v for v, z in samples if lo <= z <= hi), default=math.inf) - y, 3
        )

    return [gap(-2, 0.69), gap(0.69, 7.25), gap(7.25, 20), gap(-2, 20)]


def scan(path):
    defs = []
    end = ""
    rows = []
    with path.open(encoding="utf-8-sig", errors="replace") as stream:
        for line in stream:
            r = line.split()
            if not r:
                continue
            end = line.strip()
            if r[0] == "OBJECT_DEF":
                defs.append(
                    any(
                        k in line.lower()
                        for k in ("light", "lamp", "pole", "flood", "mast", "illum")
                    )
                )
            elif r[0] in ("OBJECT", "OBJECT_AGL", "OBJECT_MSL"):
                x, y = local(*map(float, r[2:4]))
                if 28 <= abs(x) <= 56 and -21 <= y <= -7:
                    rows.append((x, y, defs[int(r[1])]))
    if end != "# Result code: 0":
        raise ValueError("incomplete dump")
    return rows


if __name__ == "__main__":
    path, *paths = map(Path, sys.argv[1:])
    if len(paths) != 2 or len(set(p.resolve() for p in paths)) != 2:
        raise ValueError("tiles")
    model = sections(
        path, "3e9d49dc4b8a563a26ce38ddff2805e95d6398309e2d8f61abc088fe3a3ffd57"
    )
    if len(model) != 2724:
        raise ValueError("LOD0")
    for i, p in enumerate(paths):
        rows = scan(p)
        print("tile", i, "near", len(rows), "hint", sum(t for _, _, t in rows))
        for x, y, hint in sorted(rows):
            print(
                "lamp_hint" if hint else "unknown",
                round(x, 3),
                round(y, 3),
                "B",
                gaps(x, y, model),
            )

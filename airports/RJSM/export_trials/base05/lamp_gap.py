# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline simulator-only pole origin check. Never export dump lines or asset names."""

import hashlib
import math
import sys
import zipfile
from pathlib import Path


def local(lon, lat):
    phi = math.radians(40.699768492)
    w = 1 - 0.00669437999014 * math.sin(phi) ** 2
    e = math.radians(lon - 141.360807679) * 6378137 * math.cos(phi) / math.sqrt(w)
    n = math.radians(lat - 40.699768492) * 6378137 * (1 - 0.00669437999014) / w**1.5
    h = math.radians(4.998856)
    return e * math.cos(h) - n * math.sin(h), e * math.sin(h) + n * math.cos(h)


def sections(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("wrong trial zip")
    with zipfile.ZipFile(path) as z:
        data = z.read(
            "Custom Scenery/RJSM_B05_GableTrial/objects/RJSM_B05MainGable_Opaque.obj"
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
    result = []
    for h in (0, 0.5, 12.2):
        edges = []
        for k in range(0, count, 3):
            tri = [v[i] for i in ix[k : k + 3]]
            pts = []
            for a, b in zip(tri, tri[1:] + tri[:1], strict=True):
                if (a[2] > h) != (b[2] > h):
                    t = (h - a[2]) / (b[2] - a[2])
                    pts.append(tuple(a[i] + t * (b[i] - a[i]) for i in (0, 1)))
            if pts:
                edges.append(pts)
        result.append(edges)
    return result


def gaps(x, y, slices):
    result = []
    for edges in slices:
        hits = [
            a + (y - b) * (c - a) / (d - b)
            for (a, b), (c, d) in edges
            if (b > y) != (d > y)
        ]
        result.append(
            round(abs(x) - max(math.copysign(1, x) * u for u in hits), 3)
            if hits
            else None
        )
    return result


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
                if 42 <= abs(x) <= 57 and abs(y) <= 30:
                    rows.append((x, y, defs[int(r[1])]))
    if end != "# Result code: 0":
        raise ValueError("incomplete dump")
    return rows


if __name__ == "__main__":
    b, c, *paths = map(Path, sys.argv[1:])
    if len(paths) < 2 or len(set(p.resolve() for p in paths)) != len(paths):
        raise ValueError("tiles")
    models = [
        sections(b, "4926c8b0c51da5918c1faf1bc9ddab55ac00244364ce700f1c7d4c0382fa303f"),
        sections(c, "671b67ebfb8cdbe08f1eace2adc32ba99375463a1a836ac41274721cb5cc4818"),
    ]
    for i, p in enumerate(paths):
        rows = scan(p)
        print("tile", i, "near", len(rows), "hint", sum(t for _, _, t in rows))
        for x, y, hint in sorted(rows):
            print(
                "lamp_hint" if hint else "unknown",
                round(x, 3),
                round(y, 3),
                "B,C",
                *[gaps(x, y, m) for m in models],
            )

# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare a DSFTool --dsf2text dump of the full Global Airports tile to precision.json."""

import json
import struct
import sys
from pathlib import Path


def single(x):
    return struct.unpack("f", struct.pack("f", x))[0]


def inspect(path, spec):
    defs = []
    current = None
    found = set()
    count = 0
    targets = spec["targets"]
    boxes = spec["boxes"]
    for box in boxes:
        for cast in (float, single):
            w, s, e, n = map(cast, box)
            if not (w < e and s < n):
                raise ValueError(("Collapsed exclusion", box, cast.__name__))
    for line in path.open(encoding="utf-8-sig", errors="replace"):
        row = line.split()
        if not row:
            continue
        if row[0] == "POLYGON_DEF":
            defs.append(" ".join(row[1:]).replace("\\", "/").rsplit("/", 1)[-1])
        if row[0] == "BEGIN_POLYGON":
            current = defs[int(row[1])]
            points = []
        if row[0] == "POLYGON_POINT" and current and current.lower().endswith(".fac"):
            points.append(tuple(map(float, row[1:3])))
        if row[0] == "END_POLYGON":
            if current and current.lower().endswith(".fac"):
                count += 1
                if not points:
                    raise ValueError("Empty facade")
                matches = [
                    i
                    for i, t in enumerate(targets)
                    if current == t["fac"]
                    and max(
                        abs(a - b) for a, b in zip(points[0], t["start"], strict=True)
                    )
                    < 1e-8
                ]
                for cast in (float, single):
                    rects = [tuple(map(cast, b)) for b in boxes]
                    if matches:
                        x, y = map(cast, points[0])
                        if not any(w < x < e and s < y < n for w, s, e, n in rects):
                            raise ValueError(
                                ("Missing interior start", current, points[0])
                            )
                    else:
                        for pt in points:
                            x, y = map(cast, pt)
                            if any(w <= x <= e and s <= y <= n for w, s, e, n in rects):
                                raise ValueError(
                                    ("Unexpected vertex", current, pt, cast.__name__)
                                )
                if matches:
                    if len(matches) != 1 or matches[0] in found:
                        raise ValueError("Duplicate target")
                    found.update(matches)
            current = None
    if current or len(found) != len(targets) or count <= len(found):
        raise ValueError(("Incomplete baseline", count, found))
    print(
        "PASS",
        count,
        "facades,",
        len(found),
        "targets, no other facade vertex inside or on boundary",
    )


if __name__ == "__main__":
    inspect(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))

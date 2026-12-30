"""Check a full DSFTool tile dump. No simulator files are modified."""

import hashlib
import json
import math
import sys
from pathlib import Path

from check_facades import inspect, single

ROOT = Path(__file__).resolve().parent
SHA = "c79a2647e93bf27119e9843c2914eb5e359565ade0e22c7a4f1ab2d96e583937"
START = (141.387292096, 40.696402686)
END = (141.388083658, 40.696348325)
PROP = (
    "PROPERTY sim/exclude_str 141.3872833252/40.6963996887/141.3873138428/40.6964073181"
)
BOX = tuple(map(float, PROP.split()[-1].split("/")))


HEADERS = {
    "A": "HEIGHTS 0.03125 0.0  # max encodeable 2047.96875",
    "I": "HEIGHTS 0.03125 -1.0  # max encodeable 2046.96875",
}


def rows(path):
    text = path.read_text(encoding="utf-8-sig").splitlines()
    if text[-1].strip() != "# Result code: 0":
        raise ValueError("Incomplete DSFTool output")
    data = [s.strip() for s in text if s.strip() and not s.startswith("#")]
    if not data or data[0] not in HEADERS or data[4] != HEADERS[data[0]]:
        raise ValueError("Unexpected platform or height encoding")
    return data


def check_overlay(a_path, b_path):
    base = rows(ROOT / "base.txt")
    a, b = rows(a_path), rows(b_path)
    if (
        base[0] != "A"
        or sum(s.startswith("PROPERTY sim/exclude_fac ") for s in base) != 7
    ):
        raise ValueError("Wrong reference")
    objects = [s.split() for s in base if s.startswith("OBJECT ")]
    if (
        len(objects) != 2
        or any(len(o) != 5 for o in objects)
        or any(
            not s.startswith(("PROPERTY ", "OBJECT_DEF ", "OBJECT ")) for s in base[5:]
        )
    ):
        raise ValueError("Not a draped-only reference")
    # Only documented, observed paired header/height profiles. Never change geometry.
    reference = [a[0], *base[1:4], HEADERS[a[0]], *base[5:]]
    if a != reference:
        raise ValueError("A changed")
    if b.count(PROP) != 1 or [s for s in b if s != PROP] != a:
        raise ValueError("local A/B mismatch")
    print("PASS", a[0], a[4], "draped objects only; B delta", PROP)


def scan(lines, global_airports):
    defs = []
    current = None
    rows = hits = 0
    complete = False
    for line in lines:
        if line.strip() == "# Result code: 0":
            complete = True
        r = line.split()
        if not r:
            continue
        if r[0] == "POLYGON_DEF":
            defs.append(" ".join(r[1:]).replace(chr(92), "/").split("/")[-1].lower())
        elif r[0] == "BEGIN_POLYGON":
            if current is not None:
                raise ValueError("nested polygon")
            current = defs[int(r[1])]
            header = r[1:]
            pts = []
        elif r[0] == "POLYGON_POINT":
            if current is None:
                raise ValueError("orphan point")
            if current.endswith(".str"):
                p = tuple(map(float, r[1:3]))
                if len(p) != 2 or not all(map(math.isfinite, p)):
                    raise ValueError("point")
                pts.append(p)
        elif r[0] == "END_POLYGON":
            if current is None:
                raise ValueError("orphan end")
            if current.endswith(".str"):
                rows += 1
                if len(pts) < 2:
                    raise ValueError("short string")
                target = (
                    global_airports
                    and current == "column_row_4m_80a.str"
                    and header == ["6", "7", "2"]
                    and len(pts) == 2
                    and math.dist(pts[0], START) < 1e-8
                    and math.dist(pts[-1], END) < 1e-8
                )
                for cast in (float, single):
                    w, s, e, n = map(cast, BOX)
                    for i, pt in enumerate(pts):
                        x, y = map(cast, pt)
                        if target and i == 0:
                            if not w < x < e or not s < y < n:
                                raise ValueError("missed start")
                        elif w <= x <= e and s <= y <= n:
                            raise ValueError(
                                ("unintended string", current, pt, cast.__name__)
                            )
                hits += target
            current = None
    if not complete or current is not None or hits != int(global_airports):
        raise ValueError(("incomplete dump or wrong target count", rows, hits))
    return rows, hits


if __name__ == "__main__":
    if len(sys.argv) < 5 or sys.argv[1] not in ("global", "other"):
        raise SystemExit("global|other source.dsf full.txt overlay.txt")
    mode, source, dump, overlay = sys.argv[1:]
    check_overlay(Path(overlay).with_name("A-fac7.txt"), Path(overlay))
    if mode == "global":
        if hashlib.sha256(Path(source).read_bytes()).hexdigest() != SHA:
            raise ValueError("changed Global Airports tile")
        inspect(Path(dump), json.loads((ROOT / "precision.json").read_text()))
    with Path(dump).open(encoding="utf-8-sig", errors="replace") as f:
        counts = scan(f, mode == "global")
        if mode == "global" and counts != (6, 1):
            raise ValueError(("Global Airports incomplete", counts))
        print("PASS (strings, targets)", counts)

# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent offline check for two pinned RJSM overlays. No retries or fallback."""

import argparse
import hashlib
import json
import struct
import sys
import zipfile
from pathlib import Path

ROOTS = {
    "west03-guard": "1ced387dc4b4342349536d38db1267cbfa09d3e0a02f70c4ff4246354893223d",
    "lit03": "baf365eef982f0894a21e5f8be148347ddf92ad478f72354ba3d824fa88c7316",
}
PINS = {
    "A-fac7": "816fbe7a5d21e58b7dd43bf297e17438c72004d1e2305d6a4a538ba22cc16d7d",
    "B-fac7-str1": "d423c5ffc75e4145212dec6ea23ce2d170aba3423c12bf612fd3e9cdd3619f26",
}
BASE = "933057282b3d4d59721b0a8526058c3d0b6784c5913ed00d706abfa859d19159"
STR = (
    "PROPERTY sim/exclude_str 141.3872833252/40.6963996887/141.3873138428/40.6964073181"
)
HEIGHTS = (
    "HEIGHTS 0.03125 0.0  # max encodeable 2047.96875",
    "HEIGHTS 0.03125 -1.0  # max encodeable 2046.96875",
)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def atoms(data):
    while data:
        require(len(data) >= 8, "short atom")
        tag, size = struct.unpack_from("<4sI", data)
        require(8 <= size <= len(data), "atom size")
        yield tag[::-1], data[8:size]
        data = data[size:]


def structure(data):
    require(data[:12] == b"XPLNEDSF\x01\0\0\0", "DSF header")
    groups = list(atoms(data[12:-16]))
    (geo,) = [v for k, v in groups if k == b"GEOD"]
    (cmd,) = [v for k, v in groups if k == b"CMDS"]
    pools = list(atoms(geo))
    (pool,) = [v for k, v in pools if k == b"POOL"]
    (scale,) = [v for k, v in pools if k == b"SCAL"]
    require(pool[:5] == struct.pack("<IB", 2, 3), "two draped points required")
    require(
        scale == struct.pack("<6f", 0.015625, 141.375, 0.015625, 40.6875, 360, 0),
        "unexpected SCAL",
    )
    require(
        all(v[:4] == bytes(4) for k, v in pools if k == b"PO32"), "nonempty 32-bit pool"
    )
    require(
        cmd.hex() == "02000000000300010000080000010003010801000200",
        "unexpected commands",
    )


def check_dump(name, data, base, dump):
    require(hashlib.sha256(data).hexdigest() == PINS[name], "unrecognized overlay")
    require(hashlib.sha256(base).hexdigest() == BASE, "unrecognized reference")
    structure(data)
    expected = base.decode().splitlines()
    actual = dump.decode("utf-8-sig").splitlines()
    require(len(actual) >= 12 and actual[0] in ("A", "I"), "platform")
    require(
        actual[4].startswith("# file: ") and actual[4].endswith(name + ".dsf"),
        "input comment",
    )
    expected.insert(4, actual[4])
    require(
        actual[10] in HEIGHTS and (actual[0] == "I" or actual[10] == HEIGHTS[0]),
        "height encoding",
    )
    expected[0] = actual[0]
    expected[10] = actual[10]
    if name == "B-fac7-str1":
        expected.insert(expected.index("PROPERTY sim/require_object 1/0") + 1, STR)
    require(actual == expected, "dump differs from pinned draped overlay")
    return actual[0], actual[10]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def archive(root):
    key = "Custom Scenery/RJSM_Misawa/Earth nav data/+40+140/+40+141.dsf"
    expected = json.loads((root / "files-B.json").read_text())
    require(
        expected[key] == digest(root / "replacement-B.dsf") == PINS["B-fac7-str1"],
        "wrong B",
    )
    with zipfile.ZipFile(root / "candidate.zip") as z:
        require(
            len(z.namelist()) == 31 and set(z.namelist()) == set(expected),
            "wrong names",
        )
        for k, h in expected.items():
            require(hashlib.sha256(z.read(k)).hexdigest() == h, k)


def verify(root, kind, tool, out, tiles):

    require(digest(root / "SHA256SUMS") == ROOTS[kind], "candidate manifest")
    for line in (root / "SHA256SUMS").read_text().splitlines():
        h, k = line.split(maxsplit=1)
        require(digest(root / k) == h, k)
    sys.path.insert(0, str(root))
    import select_pack as pack

    column = sys.modules["check_column"]

    pack.verify()
    audit = pack.audit
    c = root / "column-xp02"
    require(pack.root == root and c == column.ROOT, "wrong checker")
    require(len(tiles) >= 2 and len(set(tiles)) == len(tiles), "tile inventory")
    hashes = [digest(p) for p in tiles]
    require(
        hashes[0] == audit.SHA
        and audit.MESH in hashes
        and len(set(hashes)) == len(hashes)
        and all(p.name == "+40+141.dsf" for p in tiles),
        "tile hashes",
    )
    archive(root)
    out.mkdir()
    base = (c / "base.txt").read_bytes()
    platforms = set()
    for name in PINS:
        src = c / (name + ".dsf")
        dump = out / (name + ".txt")
        audit.decode(tool, src, dump)
        platform, profile = check_dump(name, src.read_bytes(), base, dump.read_bytes())
        platforms.add(platform)
        print(name, platform, profile, flush=True)
    require(len(platforms) == 1, "mixed platforms")
    for i, path in enumerate(tiles):
        dump = out / f"tile-{i}.txt"
        audit.decode(tool, path, dump)
        require(
            dump.read_bytes().rstrip().endswith(b"# Result code: 0"), "partial tile"
        )
        if not i:
            pack.inspect(dump, json.loads((root / "combined.json").read_text()))
            column.inspect(dump, json.loads((c / "precision.json").read_text()))
        with dump.open(encoding="utf-8-sig", errors="replace") as f:
            counts = column.scan(f, i == 0)
        require(i != 0 or counts == (6, 1), "Global Airports incomplete")
        require(digest(path) == hashes[i], "changed tile")
        print(i, hashes[i], counts, flush=True)
    pack.verify()
    archive(root)
    pack.extract(out, "B")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("kind", choices=ROOTS)
    cli.add_argument("root", type=Path)
    cli.add_argument("tool")
    cli.add_argument("out", type=Path)
    cli.add_argument("tiles", type=Path, nargs="+")
    cli.add_argument("--inventory-confirmed", required=True, action="store_true")
    args = cli.parse_args()
    verify(
        args.root.resolve(),
        args.kind,
        args.tool,
        args.out.resolve(),
        [p.resolve() for p in args.tiles],
    )

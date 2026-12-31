# SPDX-License-Identifier: GPL-3.0-or-later
"""Assemble the opt-in standalone XP overlay from locked private handoffs."""

import argparse
import getpass
import json
import math
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from airports.RJSM.export_terminal import archive

from ..shared import require_hash, sums
from .check_base import PACK, TILE, verify
from .survey import enu, outline, touches

LOCK = {
    "Arc": (
        "xp-arc04/handoff",
        "D",
        "3f43180c6480c349c7cc4efe41ab7750c3e36d6896e16cda7fab02a0e3cc0f65",
        "141.37096018 40.69898524 5",
    ),
    "Gable": (
        "xp-gable-c01/handoff",
        "C",
        "c0b3a26349e4d7ef8e9216eb8c5a192a77078521c63cbd1cb4450d9d1f9cf360",
        "141.36080777 40.69976869 5",
    ),
    "East": (
        "xp-east-ab01",
        "B",
        "603e9d04b3486043523bbec942deca10ce9c7b8ae2c9abb13cbac88e7b415f58",
        "141.37707769 40.698706092 5",
    ),
}
BASE = """PROPERTY sim/planet earth
PROPERTY sim/overlay 1
PROPERTY sim/west 141
PROPERTY sim/east 142
PROPERTY sim/south 40
PROPERTY sim/north 41""".splitlines()
REQ = "PROPERTY sim/require_object 1/0"


LOCAL_PATH = re.compile(
    rb"(?:/(?:users|volumes|home|private|tmp|var/folders|root|mnt)/|[a-z]:[\\/]|\\\\[^\\/\s]+\\|file://)"
)


def check_payload(raw):
    accounts = {Path.home().name, getpass.getuser()}
    for data in (raw, raw.replace(b"\x00", b"")):
        lower = data.lower()
        if LOCAL_PATH.search(lower) or any(
            key in lower for key in (b"lib/", b"@gmail.", b"trial")
        ):
            raise ValueError("Unexpected local path or non-runtime reference")
        for name in accounts:
            token = name.encode().lower()
            if (
                token
                and token in lower
                and (
                    len(token) >= 4
                    or re.search(rb"(?<!\w)" + re.escape(token) + rb"(?!\w)", lower)
                )
            ):
                raise ValueError("Local account in runtime data")


def decode(tool, path):
    txt = path.with_suffix(".txt")
    subprocess.run([tool, "--dsf2text", path, txt], check=True, capture_output=True)
    lines = txt.read_text().splitlines()
    if lines[-1] != "# Result code: 0":
        raise ValueError("decode")
    return [
        s for s in lines[3:] if s and not s.startswith(("#", "DIVISIONS ", "HEIGHTS "))
    ]


def source(root, name, out, tmp, tool, current):
    rel, mode, key, coords = LOCK[name]
    if current and name == "Gable":
        rel, mode, key = (
            "xp-gable-d01/handoff",
            "D",
            "22b60be4690625547cf5bdcfb7f3d7e792b7a55424856bf180986f8f0b682136",
        )
    if current and name == "East":
        rel, mode, key = (
            "xp-east-c01/handoff",
            "C",
            "4ec235666e0bad25d95f3ed6fd20a70a173987c836891121ea11cc9daf4f72c0",
        )
    folder = root / rel
    require_hash(folder / "SHA256SUMS", key)
    if (folder / "READY").read_text().strip() != key:
        raise ValueError("source")
    pins = {
        r: h
        for h, r in (
            s.split("  ", 1) for s in (folder / "SHA256SUMS").read_text().splitlines()
        )
    }

    def get(filename):
        require_hash(folder / filename, pins[filename])
        return folder / filename

    wd = out / name
    wd.mkdir()
    extra = {
        "Arc": ["survey.sha256"],
        "East": ["east_query.py", "reports.sha256"],
        "Gable": ["gable_reason.py", "reports.sha256"],
    }
    for item in ["limit.py", "survey.py", "selection.json", *extra[name]]:
        shutil.copyfile(get(item), wd / item)
    sel = json.loads((wd / "selection.json").read_bytes())
    asset = "RJSM_B05Main" + name
    (row,) = [r for r in sel["rows"] if r["id"] == asset]
    lon, lat, h = map(float, coords.split())
    if (
        row["enabled"]
        or row["heading_deg"] != h
        or math.dist(enu(sel["origin"], lon, lat), row["origin_enu_m"][:2]) > 0.1
    ):
        raise ValueError("placement")
    stem = asset + "_Opaque"
    obj = stem + ".obj"
    textures = {"T_" + stem + t + ".png" for t in ("", "_LIT", "_NML")}
    prefix = f"Custom Scenery/RJSM_B05_{name}Trial/"
    expected = {prefix + TILE} | {prefix + "objects/" + t for t in textures | {obj}}
    files = json.loads(get(mode + "-files.json").read_bytes())
    with zipfile.ZipFile(get(mode + ".zip")) as z:
        if sorted(z.namelist()) != sorted(expected) or set(files) != expected:
            raise ValueError("allowlist")
        for path in sorted(expected):
            dest = tmp / (
                name + ".dsf" if path.endswith(".dsf") else path[len(prefix) :]
            )
            with dest.open("xb") as stream:
                stream.write(z.read(path))
            require_hash(dest, files[path])
    refs = [
        s.split()[-1]
        for s in (tmp / "objects" / obj).read_text().splitlines()
        if s.startswith("TEXTURE")
    ]
    if sorted(refs) != sorted(textures):
        raise ValueError("texture")
    decoded = decode(tool, tmp / (name + ".dsf"))
    (box,) = [s for s in decoded if s.startswith("PROPERTY sim/exclude_fac ")]
    a, b, c, d = map(float, box.split()[-1].split("/"))
    ref = "OBJECT_DEF objects/" + obj
    pos = decoded[-1]
    if not (
        a < c
        and b < d
        and pos.startswith("OBJECT 0 ")
        and decoded == [*BASE, box, REQ, ref, pos]
    ):
        raise ValueError("trial DSF")
    return dict(
        id=asset,
        trial=mode,
        coords=coords,
        box=box,
        ref=ref,
        decoded=pos[9:],
        bounds=outline(row),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for p in ("root", "tool", "out"):
        cli.add_argument(p, type=Path)
    cli.add_argument("--gable", action="store_true")
    cli.add_argument("--east", action="store_true")
    cli.add_argument("--updated", action="store_true")
    args = cli.parse_args()
    out = args.out
    out.mkdir()
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        (tmp / "objects").mkdir()
        rows = {
            k: source(args.root, k, out, tmp, args.tool, args.updated)
            for k in LOCK
            if k == "Arc" or getattr(args, k.lower())
        }
        data = list(rows.values())
        for i, r in enumerate(data):
            if any(
                touches(r["bounds"], q["bounds"], 10) or r["box"] == q["box"]
                for q in data[:i]
            ):
                raise ValueError("overlap")
        (out / "placements.json").write_text(json.dumps(rows, indent=2) + "\n")

        def body(key):
            return (
                BASE
                + [r["box"] for r in data]
                + [REQ]
                + [r["ref"] for r in data]
                + [f"OBJECT {i} {r[key]}" for i, r in enumerate(data)]
            )

        src = out / "overlay.txt"
        src.write_text(
            "A\n800\nDSF2TEXT\nDIVISIONS 64\n\n" + "\n".join(body("coords")) + "\n"
        )
        dsf = tmp / "combined.dsf"
        subprocess.run(
            [args.tool, "--text2dsf", src, dsf], check=True, capture_output=True
        )
        actual = decode(args.tool, dsf)
        if actual != body("decoded"):
            raise ValueError((actual, body("decoded")))
        (out / "decoded.txt").write_text("\n".join(actual) + "\n")
        files = {
            PACK + "/" + TILE: dsf,
            **{PACK + "/objects/" + p.name: p for p in (tmp / "objects").iterdir()},
        }
        if len(files) != 1 + 4 * len(rows):
            raise ValueError("count")
        for p in [*files.values(), src]:
            raw = p.read_bytes()
            if p.suffix == ".png":
                i = 8
                while i < len(raw):
                    if raw[i + 4 : i + 8] not in (b"IHDR", b"IDAT", b"IEND"):
                        raise ValueError("PNG metadata")
                    i += 12 + int.from_bytes(raw[i : i + 4], "big")
                if i != len(raw):
                    raise ValueError("PNG length")
                continue
            check_payload(raw)
        archive(out, "base", files)
        with zipfile.ZipFile(out / "base.zip") as z:
            z.extractall(tmp / "empty")
        verify(out, tmp / "empty")
    for name in ("check_base.py", "integrate.md"):
        shutil.copyfile(Path(__file__).with_name(name), out / name)
    if args.updated:
        shutil.copyfile(Path(__file__).with_name("updated.md"), out / "integrate.md")
    print(list(rows), sums(out))


if __name__ == "__main__":
    main()

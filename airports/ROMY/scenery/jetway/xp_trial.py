# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a local-only ROMY trial from the pinned 0.2.0 package."""

import argparse
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

from targets.xplane12.jetway import write_obj

from .maps import generate
from .xp_apron import redraw, relocate
from .xp_layout import AERIAL_GATES, GATES

SOURCE = "59b7c62ac97ee988b77b0ad3286cdeb0a20ea842c7a8f13d0ba307f1d9769e84"
FIXED = (
    "Fixed",
    "Jambs",
    "Truss",
    "Signs",
    "Lighting",
    "Glass",
    "Windows",
    "Support",
    "VentEast",
)
BASE = "T_ROMY_Jetway_Opaque"


def strip_static(text):
    rows = text.splitlines()
    target = "OBJECT_DEF objects/ROMY_Jetway.obj"
    definitions = [r for r in rows if r.startswith("OBJECT_DEF ")]
    if definitions.count(target) != 1:
        raise ValueError("Expected one static bridge definition")
    idx = definitions.index(target)
    result = []
    removed = 0
    for row in rows:
        if row == target:
            continue
        if row.startswith("OBJECT "):
            op, i, *coords = row.split()
            if int(i) == idx:
                removed += 1
                continue
            row = " ".join([op, str(int(i) - (int(i) > idx)), *coords])
        result.append(row)
    if removed != 3:
        raise ValueError("Expected three static bridges")
    return "\n".join(result) + "\n"


def place_piers(text):
    """Append independent pier objects to the cleaned overlay in the ROMY group."""
    rows = text.splitlines()
    defs = [i for i, row in enumerate(rows) if row.startswith("OBJECT_DEF ")]
    end = 1 + max(i for i, row in enumerate(rows) if row.startswith("OBJECT "))
    placements = []
    names = []
    for i, gate in enumerate(GATES, len(defs)):
        names.append(f"OBJECT_DEF objects/{filename(gate, True)}")
        # Match the 16-bit DSF pools before the exact round-trip check.
        grid = 64 * 65535
        lat, lon = (round(v * grid) / grid for v in gate.pivot)
        hdg = round(gate.parked[0] * 65535 / 360) * 360 / 65535
        placements.append(f"OBJECT {i} {lon:.9f} {lat:.9f} {hdg:.6f}")
    rows[end:end] = placements
    rows[defs[-1] + 1 : defs[-1] + 1] = names
    return "\n".join(rows) + "\n"


def airport(text, baseline, standard=False, aerial=False):
    rows = text.splitlines()

    def selected(lines):
        return [
            r.rstrip()
            for r in lines
            if r.startswith(("1300 ", "1301 ", "1302 gw_credits "))
        ]

    if selected(rows) != selected(baseline.splitlines()) or any(
        r.startswith(("1500 ", "1501 ")) for r in rows
    ):
        raise ValueError("Unexpected airport baseline")
    if rows[-1] != "99":
        raise ValueError("Missing airport terminator")
    if aerial:
        rows = redraw(rows)
    records = []
    for g in AERIAL_GATES if aerial else GATES:
        if not any(
            r.startswith(f"1300 {g.lat:.6f} {g.lon:.6f} {g.heading:.1f} gate ")
            and r.lower().endswith(f"gate {g.gate}")
            for r in rows
        ):
            raise ValueError(f"Ramp {g.gate} changed")
        records.append(g.record())
        if not standard:
            records.append(f"1501 objects/{filename(g)}")
    return "\n".join([*rows[:-1], *records, "", "99", ""])


def filename(g, standard=False):
    if standard:
        return f"ROMY_Pier_{g.spot}.obj"
    return f"ROMY_Jetway_{g.spot}_11-23.obj"


def build_models(blender, work, standard=False, aerial=False):
    """Create a fresh work area. The release supplies the matching packed atlas."""
    here = Path(__file__).resolve().parent
    work.mkdir(parents=True)
    base = [blender, "-b", "--factory-startup", "--python-exit-code", "1"]
    for gate in AERIAL_GATES if aerial else GATES:
        folder = (work / f"g{gate.gate}").resolve()
        generate(folder / "source", BASE)
        subprocess.run(
            [
                *base,
                "-P",
                here / "xp_model.py",
                "--",
                folder,
                *(["--standard"] if standard else []),
                *(["--aerial"] if aerial else []),
                str(gate.gate),
            ],
            check=True,
        )
        subprocess.run(
            [
                *base,
                folder / "ROMY_Jetway.blend",
                "-P",
                here.parents[3] / "tools/inspect_asset.py",
                "--",
                "--all-lods",
                "--profile-family",
                "building",
                "--strict-warnings",
                "--output",
                folder / "qa.json",
            ],
            check=True,
        )


def assemble(source, baseline, tool, work, blender=None, standard=False, aerial=False):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Expected the ROMY v0.2.0 XP12 release")
    if standard and aerial:
        raise ValueError("Trial 4 requires custom jetways")
    if not blender and aerial:
        raise ValueError("Trial 4 requires a fresh build with --blender")
    if blender:
        build_models(blender, work, standard, aerial)
    marker = work / "aerial-layout.json"
    if aerial:
        marker.write_text(json.dumps([g.record() for g in AERIAL_GATES]))
    elif marker.exists():
        raise ValueError("Cannot reuse trial 4 meshes with original ramps")
    pack = work / "ROMY_Miyako"
    pack.mkdir()
    with zipfile.ZipFile(source) as z:
        z.extractall(work)
    objects = pack / "objects"
    (objects / "ROMY_Jetway.obj").unlink()
    for g in AERIAL_GATES if aerial else GATES:
        d = work / f"g{g.gate}"
        qa = json.loads((d / "qa.json").read_text())
        if not qa["passed"] or len(qa["lods"]) != 4:
            raise ValueError("Incomplete QA")
        write_obj(
            d,
            objects,
            "ROMY_Jetway",
            BASE,
            filename(g, standard),
            (0.5, 1 - 448 / 2048, 1, 1),
            fixed=(*FIXED, "Rotunda") if standard else FIXED,
        )
        data = (objects / filename(g, standard)).read_text(encoding="ascii")
        if standard and "ANIM_" in data:
            raise ValueError("Movable geometry in static pier")
        if not standard and "jw_tunnel_extension" not in data:
            raise ValueError("Custom jetway is missing its moving tunnel")
    nav = pack / "Earth nav data"
    apt = nav / "apt.dat"
    apt.write_text(
        airport(
            apt.read_text(), baseline.read_text(encoding="utf-8-sig"), standard, aerial
        ),
        encoding="utf-8",
    )
    dsf = nav / "+20+120/+24+125.dsf"

    def convert(mode, src, dst):
        subprocess.run([tool, mode, src, dst], check=True)

    original = work / "before.txt"
    overlay = work / "overlay.txt"
    check = work / "roundtrip.txt"
    convert("--dsf2text", dsf, original)
    expected = strip_static(original.read_text())
    if aerial:
        expected = relocate(expected)
    if standard:
        expected = place_piers(expected)
    overlay.write_text(encode(expected))
    dsf.unlink()
    convert("--text2dsf", overlay, dsf)
    convert("--dsf2text", dsf, check)
    verify(expected, check.read_text())
    readme = pack / "README_INSTALL.txt"
    readme.write_text(
        "LOCAL TEST ONLY / ROMY v0.4.0 candidate. Do not redistribute.\nBase package notes follow.\n"
        + readme.read_text(encoding="utf-8-sig"),
        encoding="utf-8-sig",
    )
    out = work / "ROMY_XP12_v0.4.0_trial.zip"
    with zipfile.ZipFile(out, "x", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(pack.rglob("*")):
            if file.is_file():
                archive.write(file, file.relative_to(work))
    print(out, hashlib.sha256(out.read_bytes()).hexdigest())


def encode(source):
    """Restore the original 1/64 degree pools and avoid rounding down a tick.

    DSFTool prints decimal values with limited precision, then floors them on
    input. Bias only the compiler input; require exact decoded values below.
    """
    result = []
    for row in source.splitlines():
        if row.startswith("DIVISIONS "):
            row = "DIVISIONS 64"
        if row.startswith(("OBJECT ", "POLYGON_POINT ")):
            fields = row.split()
            first = 2 if fields[0] == "OBJECT" else 1
            for i in range(first, first + 2):
                fields[i] = f"{float(fields[i]) + 1e-8:.10f}"
            if first == 2:
                fields[4] = f"{float(fields[4]) + 1e-5:.7f}"
            elif len(fields) == 5:
                for i in (3, 4):
                    if float(fields[i]) < 1:
                        fields[i] = f"{float(fields[i]) + 1e-8:.10f}"
            row = " ".join(fields)
        result.append(row)
    return "\n".join(result) + "\n"


def verify(source, roundtrip):
    def rows(data):
        return [
            r
            for r in data.splitlines()
            if r.startswith(("PROPERTY ", "OBJECT", "POLYGON", "BEGIN_", "END_"))
        ]

    if rows(source) != rows(roundtrip):
        raise ValueError("DSF definitions, exclusions, placements or polygons changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "baseline", "tool", "work"):
        parser.add_argument(key, type=Path)
    parser.add_argument(
        "--blender",
        type=Path,
        help="Generate all three bridges into a new work directory before packaging",
    )
    parser.add_argument(
        "--standard",
        action="store_true",
        help="Use XP12 moving bridges with DSF-mounted ROMY piers",
    )
    parser.add_argument(
        "--aerial", action="store_true", help="Trial 4 apron and custom bridges"
    )
    args = parser.parse_args()
    assemble(**vars(args))

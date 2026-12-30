# SPDX-License-Identifier: GPL-3.0-or-later
"""Create independent XP03 or XP04 forecourt overlays."""

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from targets.xplane12.bundle import bundle, compile_overlay
from targets.xplane12.scaffold import scaffold
from tools.pack_textures import pack

HOME = Path(__file__).resolve().parent


def polygons(text):
    defs = re.findall(r"^POLYGON_DEF (.+)$", text, re.M)
    for index, shape in re.findall(
        r"^BEGIN_POLYGON (\d+) (.*?^END_POLYGON)$", text, re.S | re.M
    ):
        yield defs[int(index)], shape


def points(shape):
    return [
        tuple(map(float, line.split()[1:]))
        for line in shape.splitlines()
        if line.startswith("POLYGON_POINT ")
    ]


def split_gate(selected):
    # Make the gate share the exact intermediate seam vertices before DSF quantization.
    vertices = {
        pt for name, s in selected if not name.startswith("P2Gate") for pt in points(s)
    }
    for index, (name, shape) in enumerate(selected):
        if name != "P2Gate_asphalt.pol":
            continue
        pts = points(shape)
        a, b = pts[2:4]

        def delta(pt, a=a):
            return complex((pt[0] - a[0]) * 84512, (pt[1] - a[1]) * 111048)

        edge = delta(b)
        seam = sorted(
            (
                p
                for p in vertices
                if 0.001 < (delta(p) / edge).real < 0.999
                and abs((delta(p) / edge).imag) * abs(edge) < 0.0001
            ),
            key=lambda p: abs(delta(p)),
        )
        assert len(seam) == 3
        lines = shape.splitlines()
        assert lines[5] == f"POLYGON_POINT {b[0]:.10f} {b[1]:.10f}"
        lines[5:5] = [f"POLYGON_POINT {x:.10f} {y:.10f}" for x, y in seam]
        selected[index] = (name, "\n".join(lines))


def pavement(out, tag, source, wanted, tool):
    root = out / tag
    dest = root / "Custom Scenery" / ("RJSM_Test_" + tag)
    dest.mkdir(parents=True)
    src = source / "payload/xp/Custom Scenery" / ("RJSM_Landside_" + tag)
    text = (source / "overlay.txt").read_text()
    lines = text.split("POLYGON_DEF ", 1)[0].splitlines()
    selected = [(name, shape) for name, shape in polygons(text) if name in wanted]
    assert {n for n, _ in selected} == set(wanted)
    if tag == "A01":
        split_gate(selected)
    for name in wanted:
        lines.append("POLYGON_DEF " + name)
        shutil.copyfile(src / name, dest / name)
        (texture,) = re.findall(r"^TEXTURE (.+)$", (src / name).read_text(), re.M)
        if not (dest / texture).exists():
            shutil.copyfile(src / texture, dest / texture)
    for name, shape in selected:
        lines.extend(f"BEGIN_POLYGON {wanted.index(name)} {shape}".splitlines())
    compile_overlay(root, dest, tool, 40.696502, 141.387777, lines)
    decoded = (root / "decoded.txt").read_text()
    assert "OBJECT" not in decoded and "exclude" not in decoded
    actual = list(polygons(decoded))
    assert len(actual) == len(selected)
    error = 0
    seen = set()
    coords = []
    for name, shape in selected:
        pts = points(shape)
        key = tuple(sorted(pts))
        assert key not in seen
        seen.add(key)
        for i, (n, s) in enumerate(actual):
            if n != name or len(points(s)) != len(pts):
                continue
            delta = max(
                math.hypot((a - x) * 84512, (b - y) * 111048)
                for (a, b), (x, y) in zip(pts, points(s), strict=True)
            )
            if delta < 0.03:
                actual.pop(i)
                error = max(error, delta)
                coords.extend(points(s))
                break
        else:
            raise ValueError(name)
    print(
        tag, len(selected), error, [(min(c), max(c)) for c in zip(*coords, strict=True)]
    )


def bus(out, name, args):
    root = out / ("build-" + name)
    root.mkdir()
    src = (
        args.xp04_roof
        if name == "BusRoof" and args.xp04_roof
        else args.forecourt / name
    )
    manifest = args.manifests / name / "manifest.json"
    cfg = json.loads(manifest.read_text())
    assert (
        cfg["placement"]
        == json.loads((args.forecourt / "selection.json").read_text())["items"][name][
            "placement"
        ]
    )
    model = root / (cfg["asset"] + ".blend")
    shutil.copyfile(src / model.name, model)
    pack(
        src / "textures",
        root / "packed",
        cfg["materials"]["Opaque"],
        f0=0.04,
        fill_missing=True,
    )
    scaffold(root, cfg)
    with (root / "export.log").open("w") as log:
        subprocess.run(
            [
                args.blender,
                "-b",
                "--factory-startup",
                model,
                "--python-exit-code",
                "1",
                "-P",
                HOME.parents[1] / "targets/xplane12/export_obj.py",
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    bundle(
        out / name,
        [(root, manifest)],
        args.dsftool,
        icao="RJSM",
        package_name="RJSM_Test_" + name,
    )
    root = out / name
    decoded = (root / "decoded.txt").read_text()
    assert decoded.count("\nOBJECT ") == 1 and "exclude" not in decoded
    (obj,) = (root / "Custom Scenery").rglob("*.obj")
    text = obj.read_text()
    assert text.count("ATTR_LOD") == 4
    print(name, re.findall(r"^TRIS .+$", text, re.M))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--blender", required=True)
    variant = p.add_mutually_exclusive_group(required=True)
    variant.add_argument("--access", type=Path, help="XP03 access input")
    variant.add_argument("--xp04-roof", type=Path, help="XP04 BusRoof folder, omit A01")
    for key in ["ground", "forecourt", "manifests", "dsftool"]:
        p.add_argument("--" + key, required=True, type=Path)
    args = p.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    pavement(out, "F02", args.ground, ["Lanes_white.pol"], args.dsftool)
    if args.access:
        pavement(
            out,
            "A01",
            args.access,
            ["P2Gate_asphalt.pol", "P2Aisles_asphalt.pol", "P2Shoulders_gravel.pol"],
            args.dsftool,
        )
    for name in ["BusPost", "BusRoof"]:
        bus(out, name, args)
    files = {}
    with zipfile.ZipFile(out / "candidate.zip", "x") as z:
        for f in sorted(out.glob("*/Custom Scenery/**/*")):
            if f.is_file():
                rel = (
                    "xp/" + f.relative_to(out / f.relative_to(out).parts[0]).as_posix()
                )
                assert rel not in files
                data = f.read_bytes()
                files[rel] = hashlib.sha256(data).hexdigest()
                z.writestr(
                    zipfile.ZipInfo(rel), data, compress_type=zipfile.ZIP_DEFLATED
                )
    (out / "files.json").write_text(json.dumps(files, indent=2) + "\n")


if __name__ == "__main__":
    main()

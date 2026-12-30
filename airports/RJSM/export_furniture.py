# SPDX-License-Identifier: GPL-3.0-or-later
"""Ground F local candidate. Keep the terminal and airport operations independent."""

import argparse
import json
import re
import shutil
import subprocess
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from airports.RJSM.export_ground import HOME, LAYERS, build
from airports.RJSM.scenery.ground.verify import check_model
from targets.msfs2024.scaffold import add_object, write_model, write_xml
from targets.xplane12.bundle import verify
from tools.pack_textures import pack


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name", nargs="?")
    cli.add_argument("--input", type=Path)
    cli.add_argument("--out", type=Path)
    cli.add_argument("--dsftool", required=True, type=Path)
    cli.add_argument(
        "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
    )
    cli.add_argument(
        "--without-vegetation",
        action="store_true",
        help="Omit tree and hedge placements and models",
    )
    args = cli.parse_args()
    if bool(args.name) == bool(args.out) or (
        args.name and not re.fullmatch("[A-Za-z0-9_-]+", args.name)
    ):
        cli.error("Use a fresh run name")
    source = args.input.resolve() if args.input else HOME / "work/ground/f"
    work = args.out.resolve() if args.out else HOME / "work/export" / args.name
    if work.exists():
        raise FileExistsError(work)
    out = work / "payload"
    out.mkdir(parents=True)
    layers = [v for v in LAYERS if v != "Kerb"] + ["Patch", "Gutter", "Cover"]
    places = json.loads((source / "furniture.json").read_text())
    counts = Counter(p["asset"] for p in places)
    if (
        counts != json.loads((source / "verify.json").read_text())["instances"]
        or len(counts) != 7
    ):
        raise ValueError("Unexpected furniture")
    if args.without_vegetation:
        places = [p for p in places if p["asset"] not in ("Tree", "Hedge")]
        counts = Counter(p["asset"] for p in places)
    names = sorted(counts)
    objects = [f"OBJECT_DEF objects/{name}.obj" for name in names]
    for p in places:
        p.update(enabled=True, heading=p["local_y_true_deg"])
        objects.append(
            f"OBJECT {names.index(p['asset'])} {p['lon']} {p['lat']} {p['heading']}"
        )
    (out / "furniture.json").write_text(json.dumps(places, indent=2))
    build(out, args.dsftool.resolve(), source, layers, "F02", objects)
    verify(
        (work / "overlay.txt").read_text().splitlines(),
        (work / "decoded.txt").read_text().splitlines(),
    )
    xp = out / "xp/Custom Scenery/RJSM_Landside_F02/objects"
    xp.mkdir()
    maps = work / "street-maps"
    maps.mkdir()
    for name in ("Street", "white", "curb"):
        for f in (source / "textures").glob(name + "_*.png"):
            shutil.copyfile(f, maps / f.name.replace("_Emission", "_Emissive"))
        pack(maps, work / "street-packed", name, fill_missing=True)
        for path in (work / "street-packed/xplane12").glob(name + "*.png"):
            shutil.copyfile(path, xp / path.name)
        for path in (work / "street-packed/msfs2024").glob(name + "_*.png"):
            shutil.copyfile(path, out / "maps" / ("RJSM_F02_" + path.name))
    with (work / "blender.log").open("w") as log:
        subprocess.run(
            [
                args.blender,
                "-b",
                "--factory-startup",
                source / "projection.blend",
                "--python-exit-code",
                "1",
                "-P",
                HOME / "export_street.py",
                "--",
                out,
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    models = {}
    totals = {}
    lib = out / "project/PackageSources/modelLib"
    for name in names:
        asset = "RJSM_F02_" + name
        cfg = dict(
            asset=asset,
            guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/street/" + name)),
            min_size=[35, 15, 5, 0],
        )
        models[name] = cfg
        write_model(lib, cfg)
        totals[name] = []
    for r in json.loads((out / "street.json").read_text()):
        name = r["asset"].removeprefix("RJSM_F02_")
        n, _ = check_model(out / "projected" / (r["name"] + ".glb"))
        if n != r["triangles"] or len(totals[name]) != r["lod"]:
            raise ValueError(r)
        totals[name].append(n)
    if any(len(v) != 4 for v in totals.values()):
        raise ValueError("Missing LOD")
    xml = out / "project/PackageSources/scene/placement.xml"
    scene = ET.parse(xml).getroot()
    for p in places:
        add_object(scene, models[p["asset"]], p)
    write_xml(xml, scene)
    (work / "counts.json").write_text(
        json.dumps(
            dict(
                instances=counts,
                triangles=totals,
                weighted={n: [k * counts[n] for k in ns] for n, ns in totals.items()},
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

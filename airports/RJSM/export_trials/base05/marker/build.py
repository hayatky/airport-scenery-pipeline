# SPDX-License-Identifier: GPL-3.0-or-later
"""Local-only marker inputs. Deliberately outside the normal package namespace."""

import json
import math
import shutil
import sys
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from PIL import Image, ImageDraw

from airports.RJSM.export_trials.base05.build import (
    HERE,
    RJSM,
    civil,
    pack,
    tools,
    validate,
)
from targets.msfs2024.scaffold import write_xml

# Offsets in a simulator-only coordinate frame. No building source is loaded.
FIT = [(-31, 25), (-6, 34), (24, 24), (38, 6), (32, -28), (9, -34), (-4, -19), (12, 13)]
TEST = [(-18, 30), (8, 24), (22, -18), (3, -25), (15, -3)]


def make(dest, library):
    work = dest / "ms"
    dest.mkdir()
    ids = civil(library)
    origin = json.loads((RJSM / "layout.json").read_bytes())["origin"]
    from pyproj import Geod

    geod = Geod(ellps="WGS84")
    tools(work)
    shutil.copyfile(HERE / "stage.py", work / "stage.py")
    points = {}
    models = {}
    pairs = []
    for group, coords, color in [("F", FIT, (245, 8, 175)), ("T", TEST, (0, 235, 218))]:
        name = "RJSM_DiagnosticOnly_" + group
        models[name] = [12] * 4
        folder = work / name
        textures = folder / "textures"
        textures.mkdir(parents=True)
        pref = f"T_{name}_Opaque"
        items = []
        for i, (x, y) in enumerate(coords, 1):
            h = math.radians(5)
            e, n = (
                34 + x * math.cos(h) + y * math.sin(h),
                -407 - x * math.sin(h) + y * math.cos(h),
            )
            lon, lat, _ = geod.fwd(
                origin["lon"],
                origin["lat"],
                math.degrees(math.atan2(e, n)),
                math.hypot(e, n),
            )
            items.append(dict(lat=round(lat, 9), lon=round(lon, 9), heading=5))
            points[group + str(i)] = [x, y]
        uid = uuid5(NAMESPACE_URL, "rjsm-private-diagnostic-" + group)
        assert uid not in ids
        cfg = dict(
            asset=name,
            guid=str(uid),
            materials={"Opaque": pref},
            lod_materials=[["Opaque"]] * 4,
            min_size=[25, 10, 2, 0],
            placement=items[0],
            instances=items,
            has_glass=False,
            verified_in_sim=False,
        )
        manifest = folder / "manifest.json"
        manifest.write_text(json.dumps(cfg, indent=2))
        pairs.append((folder, manifest))
        for key, fill in dict(
            BaseColor=color,
            Metallic=(0,) * 3,
            Roughness=(245,) * 3,
            Normal=(128, 128, 255),
            Emissive=(0,) * 3,
        ).items():
            im = Image.new("RGB", (256, 256), fill)
            if key == "BaseColor":
                d = ImageDraw.Draw(im)
                for r, c in [(73, "black"), (45, "white"), (19, "black")]:
                    d.rectangle((128 - r, 128 - r, 127 + r, 127 + r), fill=c)
            im.save(textures / f"{pref}_{key}.png")
        pack(textures, folder / "packed", pref, fill_missing=True)
        shutil.rmtree(folder / "packed/xplane12")
    scene = validate(pairs)
    assert len(scene) == len(points) and all(
        p.tag == "SceneryObject" and [v.tag for v in p] == ["LibraryObject"]
        for p in scene
    )
    assert len({(p.get("lat"), p.get("lon")) for p in scene}) == len(points)
    write_xml(dest / "preview.xml", scene)
    (work / "plan.json").write_text(
        json.dumps(
            dict(package="rjsm-diagnostic-only-markers", models=models), indent=2
        )
    )
    (dest / "points.json").write_text(json.dumps(points, indent=2))
    chart = Image.new("RGB", (900, 850), "#202937")
    d = ImageDraw.Draw(chart)
    for k, (x, y) in points.items():
        u, v = 455 - 10 * x, 425 + 10 * y
        d.rectangle(
            (u - 11, v - 11, u + 11, v + 11),
            fill="#f508af" if k.startswith("F") else "#00ebda",
        )
        d.text((u + 14, v - 12), k, font_size=20)
    d.text((25, 22), "SOUTH UP / heading 185 / 10 px per metre / ID only", font_size=23)
    chart.save(dest / "ids.png")


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))

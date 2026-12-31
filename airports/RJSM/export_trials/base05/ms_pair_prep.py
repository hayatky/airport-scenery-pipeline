# SPDX-License-Identifier: GPL-3.0-or-later
import json
import math
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from pyproj import Geod

from targets.msfs2024.scaffold import add_exclusions, write_project, write_xml

from ..shared import require_hash, sums


def prepare(root, dest, mode):
    arc = root / "ms-arc-ab02"
    west = root / "ms-west01"
    for src, key in [
        (arc, "3b14dfd5b214d9653bff7ae50fede33c287331f7a1f95464aae85aa3e668c729"),
        (west, "62503b874d2d085cfa6305609b6ebe9a010bc5d0297067950c764f6ad9c139b1"),
    ]:
        require_hash(src / "SHA256SUMS", key)
        for line in (src / "SHA256SUMS").read_text().splitlines():
            h, p = line.split("  ", 1)
            require_hash(src / p, h)
    dest.mkdir()
    scene = ET.Element("FSData", version="9.0")
    pair = mode == "pair"
    project = dest / ("project" if pair else "A")
    project.mkdir()
    for lib in ["tools", "airports"] if pair else ["tools"]:
        shutil.copytree(
            arc / lib, dest / lib, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
        )
    if pair:
        for src, label in [(arc, "Arc"), (west, "West")]:
            shutil.copyfile(src / "B.xml", dest / f"{label}.xml")
            poly, obj = ET.parse(src / "B.xml").getroot()
            if poly.tag != "Polygon" or obj.tag != "SceneryObject":
                raise ValueError("B")
            scene.extend([poly, obj])
        if (
            len({n.get("name") for n in scene.iter("LibraryObject")}) != 2
            or len(
                {
                    n.get("value")
                    for n in scene.iter("Attribute")
                    if n.get("name") == "UniqueGUID"
                }
            )
            != 2
        ):
            raise ValueError("GUID")
        shutil.copyfile(Path(__file__).with_name("pair_ms.py"), dest / "pair_ms.py")
    elif mode == "blue":
        views = json.loads((root / "local-only/fit01/results.json").read_bytes())[
            "views"
        ]
        vertices = []
        for x, y in [(1.7, -2.6), (2.7, -2.6), (2.7, -1.6), (1.7, -1.6)]:
            for v, side in [("clearLeft", "pos"), ("clearRight", "neg")]:
                a, b, c = [
                    views[v]["targets"]["ground_" + k]["xy_m"]
                    for k in ("front_neg", "front_pos", "rear_" + side)
                ]
                cross = [
                    (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
                    for p, q in [(a, b), (b, c), (c, a)]
                ]
                if max(cross) >= 0:
                    raise ValueError("outside measured triangles")
            h = math.radians(5)
            e = 34 + x * math.cos(h) + y * math.sin(h)
            n = -407 - x * math.sin(h) + y * math.cos(h)
            lon, lat, _ = Geod(ellps="WGS84").fwd(
                141.368333333,
                40.703055556,
                math.degrees(math.atan2(e, n)),
                math.hypot(e, n),
            )
            vertices.append([round(lat, 9), round(lon, 9)])
        add_exclusions(
            scene,
            {
                "guid": str(uuid5(NAMESPACE_URL, "rjsm-b05-blue-a")),
                "placement": {"msfs_building_exclusion": vertices},
            },
        )
        if len(scene) != 1 or {a.get("name") for a in scene.iter("Attribute")} != {
            "UniqueGUID",
            "ExcludeDetectedBuildings",
            "ExcludeOSMBuildings",
            "ExcludeMSBuildings",
        }:
            raise ValueError("polygon")
    else:
        raise ValueError("mode")
    write_project(
        project,
        "rjsm-b05-pair" if pair else "rjsm-b05-blue-a",
        "RJSM Additional Scenery",
        creator="RJSM",
        order_hint="CUSTOM_AIRPORT",
        include_library=pair,
    )
    write_xml(project / "PackageSources/scene/placement.xml", scene)
    shutil.copyfile(Path(__file__).with_name(mode + ".md"), dest / "windows.md")
    if not pair:
        checker = dest / "tools/sim_capture/arc_a.py"
        text = checker.read_text()
        old = 'package.name != "rjsm-b05-arc-a"'
        gate = 'if not re.fullmatch("[a-z0-9-]+", package):'
        if text.count(old) != 1 or text.count(gate) != 1:
            raise ValueError("unexpected SDK checker")
        checker.write_text(
            text.replace(old, 'package.name != "rjsm-b05-blue-a"').replace(
                gate, 'if package != "rjsm-b05-blue-a":'
            )
        )
        shutil.copyfile(
            Path(__file__).with_name("blue_views.json"), dest / "views.json"
        )
    print(sums(dest))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])

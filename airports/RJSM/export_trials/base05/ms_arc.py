# SPDX-License-Identifier: GPL-3.0-or-later
"""Make isolated building-only MSFS trials for the southern scene."""

import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.export_terminal import building
from airports.RJSM.export_trials.shared import require_hash, sums
from targets.msfs2024.scaffold import add_exclusions, write_project, write_xml


def prepare(src, dest, *, west=False, gable=False):
    asset = "RJSM_B05ContextWest" if west else "RJSM_B05MainArc"
    key = "west" if west else "arc"
    if gable:
        asset, key = "RJSM_B05MainGable", "gable"
    package = f"rjsm-b05-{key}-a"
    root = src / "handoff"
    require_hash(
        root / "SHA256SUMS",
        "46fa4f87837629b42a3dbec87300dc390cbbc04a11788ab2adab03bdd3998a0c"
        if gable
        else "35583798a64857ddd7fb75f42ad4068a0cfa3c7a281bdfa9933d8287713ada71"
        if west
        else "2458faddf5ab1b5ca63efc0557eee1da1128abd62795d3defe0970e7f5af1197",
    )
    for line in (root / "SHA256SUMS").read_text().splitlines():
        h, p = line.split("  ", 1)
        require_hash(root / p, h)
    dest.mkdir()
    a = dest / "A"
    cfg = json.loads((root / "ms" / asset / "manifest.json").read_bytes())
    cfg["placement"]["msfs_building_exclusion"] = building(cfg["placement"])
    if west:
        # Half the default dimensions. Keep clear of the inset entrance.
        loc = cfg["placement"]
        loc["msfs_building_exclusion"] = [
            [round((loc["lat"] + lat) / 2, 9), round((loc["lon"] + lon) / 2, 9)]
            for lat, lon in loc["msfs_building_exclusion"]
        ]
    scene = ET.Element("FSData", version="9.0")
    add_exclusions(scene, cfg)
    (poly,) = scene
    if (
        poly.tag != "Polygon"
        or len(poly.findall("Vertex")) != 4
        or {p.get("name") for p in poly.findall("Attribute")}
        != {
            "UniqueGUID",
            "ExcludeDetectedBuildings",
            "ExcludeOSMBuildings",
            "ExcludeMSBuildings",
        }
    ):
        raise ValueError("unexpected exclusion")
    write_project(
        a,
        package,
        "RJSM Gable A" if gable else "RJSM West A" if west else "RJSM South A",
        creator="RJSM",
        order_hint="CUSTOM_AIRPORT",
        include_library=False,
    )
    write_xml(a / "PackageSources/scene/placement.xml", scene)
    scene.append(ET.parse(src / "preview.xml").getroot()[0])
    write_xml(dest / "B.xml", scene)
    for folder in ("tools", "airports", "targets"):
        shutil.copytree(root / "ms" / folder, dest / folder)
    shutil.copyfile(root / "ms/stage.py", dest / "stage.py")
    shutil.copyfile(root / "ms/plan.json", dest / "plan.json")
    # Dedicated A has no model library. Keep the standard textured verifier for B.
    path = dest / "tools/sim_capture/msfs2024.py"
    code = path.read_text()
    old = "if not expected or sorted(expected) != sorted(found):"
    if code.count(old) != 1:
        raise ValueError("review SDK validator")
    (path.parent / f"{key}_a.py").write_text(
        code.replace(
            old,
            f'if expected or found or package.name != "{package}" or (sources / "modelLib").exists():',
        )
    )
    if west or gable:
        shutil.copytree(root / "ms" / asset, dest / asset)
    for name in (f"ms_{key}.md", f"stage_{key}.py"):
        shutil.copyfile(
            Path(__file__).with_name(name),
            dest / ("windows.md" if name.endswith(".md") else name),
        )
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "--gable":
        prepare(*map(Path, sys.argv[2:]), gable=True)
    elif sys.argv[1] == "--west":
        prepare(*map(Path, sys.argv[2:]), west=True)
    else:
        prepare(*map(Path, sys.argv[1:]))

# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline post-conversion checks. Never edit a simulator installation."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID

from airports.RJSM.export_lod_counts import inspect
from targets.msfs2024.bundle import bundle, scene_xml
from tools.bundle_inputs import inputs, placements


def read(p):
    return json.loads(p.read_bytes())


def validate(pairs):
    models = inputs(pairs, icao="RJSM")
    scene = scene_xml(models)
    expected = [
        (UUID(cfg["guid"]), p) for _, cfg in models for p in placements(cfg, "msfs2024")
    ]
    for node, (guid, p) in zip(scene, expected, strict=True):
        assert (
            node.tag == "SceneryObject"
            and node.get("altitudeIsAgl") == "TRUE"
            and float(node.get("alt")) == 0
        )
        assert UUID(node.find("LibraryObject").get("name")) == guid
        assert float(node.get("lat")) == p["lat"] and float(node.get("lon")) == p["lon"]
        assert abs((float(node.get("heading")) - p["heading"]) % 360 - 180) < 1e-6
    return scene


def stage(root):
    if not __debug__:
        raise RuntimeError
    plan = read(root / "plan.json")
    pairs = []
    report = {}
    for name, tris in plan["models"].items():
        work = root / name
        pairs.append((work, work / "manifest.json"))
        data = [
            inspect(work / "official" / name / f"{name}_LOD{i}.gltf") for i in range(4)
        ]
        assert [r["triangles"] for r in data] == tris
        report[name] = data
    scene = validate(pairs)
    dest = root / "project"
    bundle(
        dest,
        pairs,
        icao="RJSM",
        package=plan["package"],
        title="RJSM Additional Scenery",
    )
    src = dest / "PackageSources"
    assert ET.canonicalize(ET.tostring(scene), strip_text=True) == ET.canonicalize(
        from_file=src / "scene/placement.xml", strip_text=True
    )
    from airports.RJSM.export_trials.msfs.native08 import required

    required(src / "modelLib", ET.ElementTree(scene))
    (root / "counts.json").write_text(json.dumps(report, indent=2))
    print("PASS", len(scene), "placements", len(report), "models")


if __name__ == "__main__":
    stage(Path(sys.argv[1]).resolve())

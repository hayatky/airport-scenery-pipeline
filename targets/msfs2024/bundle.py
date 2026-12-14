# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage a single SDK project from official exports. Use python -m targets.msfs2024.bundle."""

import json
import xml.etree.ElementTree as ET

from targets.msfs2024.scaffold import (
    add_exclusions,
    add_object,
    stage_model,
    write_model,
    write_project,
    write_xml,
)
from tools.bundle_inputs import inputs, parser, placements, texture_sets


def scene_xml(models):
    scene = ET.Element("FSData", version="9.0")
    for _, cfg in models:
        # Only clear the replacement footprints. Never exclude the airport
        # itself, which would remove runways, pavement and navigation data.
        add_exclusions(scene, cfg, all_objects=True)
    for _, cfg in models:
        for p in placements(cfg, "msfs2024"):
            if (
                p.get("msfs_control_tower_airport")
                and scene.find("Airport") is not None
            ):
                raise ValueError("Only one control tower replacement per airport")
            add_object(scene, cfg, p)
    if any(cfg.get("replace_airport_jetways") for _, cfg in models):
        delete = scene.find("Airport/DeleteAirport")
        if delete is not None:
            delete.set("deleteAllJetways", "TRUE")
    return scene


def bundle(root, pairs):
    models = inputs(pairs)
    scene = scene_xml(models)
    root.mkdir(parents=True, exist_ok=False)
    write_project(root, "romy-miyako", "ROMY Miyako", order_hint="CUSTOM_AIRPORT")
    sources = root / "PackageSources"
    library = sources / "modelLib"
    report = {}
    for work, cfg in models:
        if len(cfg["min_size"]) != 4:
            raise ValueError("Expected four LODs")
        write_model(library, cfg)
        report[cfg["asset"]] = stage_model(work, cfg, library, official=True)
        for _, prefix, _role in texture_sets(cfg):
            for suffix in ("ALBD", "COMP", "NORM", "EMIS"):
                bitmap = library / "texture" / f"{prefix}_{suffix}.png.xml"
                if not bitmap.is_file() or not bitmap.stat().st_size:
                    raise ValueError(f"Missing TextureLib configuration: {bitmap.name}")
    # Keep vector data independently inspectable. Object exclusions stay in
    # the same BGL as the replacements so they cannot mask those objects.
    polygons = ET.Element("FSData", version="9.0")
    for polygon in scene.findall("Polygon"):
        scene.remove(polygon)
        polygons.append(polygon)
    if len(polygons):
        write_xml(sources / "scene/buildings.xml", polygons)
    write_xml(sources / "scene/placement.xml", scene)
    (root / "staging.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    args = parser(__doc__).parse_args()
    bundle(args.output, args.asset)

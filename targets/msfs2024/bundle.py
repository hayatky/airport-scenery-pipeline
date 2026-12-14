# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage a single SDK project from official exports. Use python -m targets.msfs2024.bundle."""

import json
import xml.etree.ElementTree as ET

from targets.msfs2024.scaffold import (
    add_airport,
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
        add_exclusions(scene, cfg)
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
        if delete is None:
            airport = next(
                (
                    source[key]
                    for _, cfg in models
                    for source in (cfg, cfg.get("placement", {}))
                    for key in ("msfs_airport", "msfs_control_tower_airport")
                    if source.get(key)
                ),
                None,
            )
            if not airport:
                raise ValueError(
                    "replace_airport_jetways requires msfs_airport or msfs_control_tower_airport"
                )
            delete = ET.SubElement(add_airport(scene, airport), "DeleteAirport")
        delete.set("deleteAllJetways", "TRUE")
    return scene


def bundle(
    root,
    pairs,
    *,
    package="romy-miyako",
    title="ROMY Miyako",
    creator="ROMY",
    version="0.1.0",
):
    models = inputs(pairs)
    scene = scene_xml(models)
    root.mkdir(parents=True, exist_ok=False)
    write_project(
        root,
        package,
        title,
        creator=creator,
        version=version,
        order_hint="CUSTOM_AIRPORT",
    )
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
    # Scenery Editor needs one source XML per BGL asset directory.
    write_xml(sources / "scene/placement.xml", scene)
    (root / "staging.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    cli = parser(__doc__)
    cli.add_argument("--package", default="romy-miyako")
    cli.add_argument("--title", default="ROMY Miyako")
    cli.add_argument("--creator", default="ROMY")
    cli.add_argument("--version", default="0.1.0")
    args = cli.parse_args()
    bundle(
        args.output,
        args.asset,
        package=args.package,
        title=args.title,
        creator=args.creator,
        version=args.version,
    )

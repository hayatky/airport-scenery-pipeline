# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage a single SDK project from official exports. Use python -m targets.msfs2024.bundle."""

import json
import xml.etree.ElementTree as ET

from targets.msfs2024.scaffold import (
    add_airport,
    add_exclusions,
    add_jetways,
    add_object,
    stage_model,
    stage_simobject,
    write_model,
    write_project,
    write_xml,
)
from tools.bundle_inputs import (
    airport_icao,
    inputs,
    manifest_icao,
    parser,
    placements,
    texture_sets,
)


def scene_xml(models):
    scene = ET.Element("FSData", version="9.0")
    for _, cfg in models:
        # Only clear the replacement footprints. Never exclude the airport
        # itself, which would remove runways, pavement and navigation data.
        add_exclusions(scene, cfg)
    for _, cfg in models:
        if "msfs_movable_jetway" in cfg:
            continue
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
        occupied = set()
        for _, cfg in models:
            if "msfs_movable_jetway" in cfg:
                add_jetways(scene.find("Airport"), cfg["msfs_movable_jetway"], occupied)
    return scene


def bundle(
    root,
    pairs,
    *,
    icao=None,
    package=None,
    title=None,
    creator=None,
    version="0.1.0",
):
    models = inputs(pairs, icao=icao)
    if icao is None:
        icao = manifest_icao(models[0][1]) or "ROMY"
    if package is None:
        package = "romy-miyako" if icao == "ROMY" else icao.lower()
    if title is None:
        title = "ROMY Miyako" if icao == "ROMY" else icao
    if creator is None:
        creator = icao
    scene = scene_xml(models)
    root.mkdir(parents=True, exist_ok=False)
    simobjects = [cfg["asset"] for _, cfg in models if "msfs_movable_jetway" in cfg]
    write_project(
        root,
        package,
        title,
        creator=creator,
        version=version,
        order_hint="CUSTOM_AIRPORT",
        simobjects=simobjects,
        include_library=len(simobjects) < len(models),
    )
    sources = root / "PackageSources"
    library = sources / "modelLib"
    report = {}
    for work, cfg in models:
        if "msfs_movable_jetway" in cfg:
            report[cfg["asset"]] = stage_simobject(work, cfg, sources)
            continue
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
    cli.add_argument("--package")
    cli.add_argument("--title")
    cli.add_argument("--creator")
    cli.add_argument("--version", default="0.1.0")
    args = cli.parse_args()
    bundle(
        args.output,
        args.asset,
        icao=airport_icao(args),
        package=args.package,
        title=args.title,
        creator=args.creator,
        version=args.version,
    )

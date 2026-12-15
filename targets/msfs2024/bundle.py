# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage a single SDK project from official exports. Use python -m targets.msfs2024.bundle."""

import json
import xml.etree.ElementTree as ET

from targets.msfs2024.scaffold import (
    add_exclusions,
    add_jetways,
    add_object,
    add_taxiways,
    airport_override,
    stage_model,
    stage_simobject,
    taxiway_network,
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


def scene_xml(models, *, manifest_dirs=None):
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
    network = None
    for work, cfg in models:
        directory = manifest_dirs[cfg["asset"]] if manifest_dirs else work
        candidate = taxiway_network(cfg, directory)
        if candidate is not None:
            if network is not None:
                raise ValueError("Only one taxiway network per airport")
            network = candidate
    replace_jetways = any(cfg.get("replace_airport_jetways") for _, cfg in models)
    if not replace_jetways and network is None:
        return scene
    feature = "replace_airport_jetways" if replace_jetways else "taxiway_network"
    apt = airport_override(scene, (cfg for _, cfg in models), feature)
    if replace_jetways:
        delete = apt.find("DeleteAirport")
        if delete is None:
            delete = ET.SubElement(apt, "DeleteAirport")
        delete.set("deleteAllJetways", "TRUE")
    if network is not None:
        add_taxiways(apt, network)
    if replace_jetways:
        occupied = set()
        for _, cfg in models:
            if "msfs_movable_jetway" in cfg:
                add_jetways(apt, cfg["msfs_movable_jetway"], occupied)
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
    pairs = list(pairs)
    models = inputs(pairs, icao=icao)
    if icao is None:
        icao = manifest_icao(models[0][1]) or "ROMY"
    if package is None:
        package = "romy-miyako" if icao == "ROMY" else icao.lower()
    if title is None:
        title = "ROMY Miyako" if icao == "ROMY" else icao
    if creator is None:
        creator = icao
    # inputs() sorts by asset and work directories can be shared.
    manifest_dirs = {
        json.loads(path.read_text(encoding="utf-8"))["asset"]: path.parent
        for _, path in pairs
    }
    scene = scene_xml(models, manifest_dirs=manifest_dirs)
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

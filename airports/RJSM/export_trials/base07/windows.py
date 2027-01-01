# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a fresh project from a verified SDK donor and official exports only."""

import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID

from airports.RJSM.export_lod_counts import inspect
from airports.RJSM.export_trials.msfs.native08 import required
from targets.msfs2024.scaffold import stage_model, write_model
from tools.bundle_inputs import inputs


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def files(d):
    return {p.relative_to(d).as_posix(): sha(p) for p in d.rglob("*") if p.is_file()}


def read(p):
    return json.loads(p.read_bytes())


def run(root, mode):
    if not __debug__:
        raise RuntimeError
    plan = read(root / "plan.json")
    old = read(root / "donor.json")
    project = root / "project"
    lib = project / "PackageSources/modelLib"
    xml = project / "PackageSources/scene/placement.xml"
    if mode == "stage":
        src = Path(sys.argv[2]).resolve()
        assert (
            files(src / "PackageSources") == old["sources"]
            and sha(src / "Project.xml") == old["project"]
        )
        assert files(src / "PackageDefinitions") == old["project_xml"]
        project.mkdir()
        for name in ["PackageSources", "PackageDefinitions"]:
            shutil.copytree(src / name, project / name)
        shutil.copyfile(src / "Project.xml", project / "Project.xml")
        decl = ET.parse(root / "placement.xml")
        assert [ET.tostring(x).strip() for x in ET.parse(xml).getroot()] == [
            ET.tostring(x).strip() for x in list(decl.getroot())[:4]
        ]
        assert all(n.tag in ("Polygon", "SceneryObject") for n in decl.getroot())
        for a in decl.iter("Attribute"):
            assert a.get("name") in (
                "UniqueGUID",
                "ExcludeDetectedBuildings",
                "ExcludeOSMBuildings",
                "ExcludeMSBuildings",
            )
        counts = {}
        models = inputs(
            [(root / name, root / name / "manifest.json") for name in plan["models"]],
            icao="RJSM",
        )
        for work, cfg in models:
            name = cfg["asset"]
            counts[name] = [
                inspect(work / "official" / name / f"{name}_LOD{i}.gltf")["triangles"]
                for i in range(4)
            ]
            assert counts[name] == plan["models"][name]
            if name not in plan["active"]:
                continue
            assert sum(
                UUID(n.get("name")) == UUID(cfg["guid"])
                for n in decl.iter("LibraryObject")
            ) == len(cfg["instances"])
            write_model(lib, cfg)
            stage_model(work, cfg, lib, official=True)
        shutil.copyfile(root / "placement.xml", xml)
        (root / "counts.json").write_text(json.dumps(counts, indent=2))
        (root / "sources.json").write_text(
            json.dumps(files(project / "PackageSources"), indent=2)
        )
    assert sha(xml) == sha(root / "placement.xml")
    assert files(project / "PackageSources") == read(root / "sources.json")
    assert all(
        sha(project / "PackageSources" / n) == h
        for n, h in old["sources"].items()
        if n.startswith("modelLib/")
    )
    required(lib, ET.parse(xml))
    if mode == "sdk":
        from tools.sim_capture.msfs2024 import check_package

        package = project / "Packages/rjsm-b05-pair"
        sdk = read(project / "verification.json")["sdk"]
        assert sdk["builds"] == 2 and sdk["errors"] == sdk["warnings"] == 0
        assert files(package) == sdk["sha256"]
        check_package(package, project / "PackageSources")
        assert all(
            sdk["sha256"][n] == h
            for n, h in old["runtime_files"].items()
            if n.lower().endswith(".ktx2")
        )
    print(
        "PASS",
        mode,
        len(list(ET.parse(xml).iter("LibraryObject"))),
        "placements, legacy modelLib unchanged",
    )


if __name__ == "__main__":
    if sys.argv[1] not in ("stage", "sdk"):
        raise ValueError
    run(Path(__file__).resolve().parent, sys.argv[1])

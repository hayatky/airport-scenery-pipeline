"""Merge the separately exported terminal into the same unbuilt MS04 project."""

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from check_b import ASSET, B47, accept, sha

from airports.RJSM.export_lod_counts import inspect
from targets.msfs2024.scaffold import stage_model


def refs(p):
    data = json.loads(p.read_text(encoding="utf-8-sig"))
    files = {(p.parent / unquote(i["uri"])).resolve() for i in data["images"]}
    for f in files:
        if (
            f.parent != p.parent.parent / "texture"
            or not f.is_file()
            or not f.with_suffix(".png.xml").is_file()
        ):
            raise ValueError(f)
    return files


def stage(root):
    if not __debug__:
        raise RuntimeError("Checks required")
    term = root / "terminal"
    expected = accept(term)
    files = json.loads((root.parent / "files.json").read_text())
    for k, v in files.items():
        if sha(root / k) != v:
            raise ValueError(k)
    cfg = json.loads((term / "manifest.json").read_text())
    assert (
        cfg["asset"] == ASSET
        and cfg["guid"].lower() == "0ea66e32-c756-4777-b586-12af9d9945f6"
    )
    lib = root / "project/PackageSources/modelLib"
    assert sha(term / (ASSET + ".blend")) == B47
    plan = json.loads((root / "plan.json").read_text())
    full = plan["selected"] == ["p1", "access", "p2-native"]
    assert full or plan["selected"] == ["p1"]
    models, projected, objects, total, png, lamps = (
        (48, 41, 234, 65, 58, 12) if full else (33, 27, 227, 47, 40, 6)
    )
    scene = ET.parse(lib.parent / "scene/placement.xml").getroot()
    assert len(scene.findall("ProjectedMesh")) == projected
    assert len(scene.findall("SceneryObject")) == objects + 1
    assert len(scene.findall("Polygon")) == 1
    xmls = [x for x in lib.glob("*/*.xml") if x.parent.name != "texture"]
    ids = {ET.parse(x).getroot().attrib["guid"].upper(): x.parent.name for x in xmls}
    assert len(ids) == len(xmls) == models
    placed = [
        ids[o.find("LibraryObject").attrib["name"].upper()]
        for o in scene.iter("SceneryObject")
    ]
    assert set(placed) == set(ids.values()) and placed.count("RJSM_F02_Lamp") == lamps
    assert not any("P2Link" in asset for asset in placed)
    gltfs = list(lib.glob("*/*.gltf"))
    assert len(gltfs) == total and not list((lib / ASSET).glob("*.gltf"))
    ground = set().union(*(refs(p) for p in gltfs))
    assert len(ground) == png and ground == set((lib / "texture").glob("*.png"))
    rows = [
        row
        for key in ("projected", "street")
        for row in json.loads((root / f"{key}.json").read_text())
    ]
    assert len(rows) == total
    for row in rows:
        asset = row["asset"]
        path = lib / asset / f"{asset}_LOD{row.get('lod', 0)}.gltf"
        assert inspect(path)["triangles"] == row["triangles"]
        prefix = "_".join(asset.split("_")[:2]) + "_" + row["material"]
        suffixes = ["ALBD", "COMP", "NORM"]
        if row["material"] == "Street":
            suffixes.append("EMIS")
        # The official exporter can append a numeric suffix to COMP.
        names = {
            re.sub(r"_comp-[0-9]+[.]png$", "_comp.png", x.name.casefold())
            for x in refs(path)
        }
        assert len(refs(path)) == len(suffixes) and names == {
            f"{prefix}_{suffix}.png".casefold() for suffix in suffixes
        }, path
    for i, count in enumerate(expected):
        name = f"{ASSET}_LOD{i}.gltf"
        for folder in [term / "probe", term / "official" / ASSET]:
            assert inspect(folder / name)["triangles"] == count
    before = {p: sha(p) for p in ground}
    result = stage_model(term, cfg, lib, official=True)
    assert all(sha(p) == h for p, h in before.items())
    paths = {
        xml.parent / lod.get("ModelFile")
        for xml in xmls
        for lod in ET.parse(xml).findall("LODS/LOD")
    }
    assert paths == set(lib.glob("*/*.gltf")) and len(paths) == total + 4
    images = set().union(*(refs(p) for p in paths))
    assert len(images) == png + 8 and images == set((lib / "texture").glob("*.png"))
    print(f"PASS {len(paths)} glTF, {len(images)} images; traversal pending", result)


if __name__ == "__main__":
    stage(Path(sys.argv[1]).resolve())

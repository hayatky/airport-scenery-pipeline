"""Merge the separately exported terminal into the same unbuilt MS03 project."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

from check_b import ASSET, accept, sha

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
    gltfs = list(lib.glob("*/*.gltf"))
    assert len(gltfs) == 47 and not list((lib / ASSET).glob("*.gltf"))
    ground = set().union(*(refs(p) for p in gltfs))
    assert len(ground) == 37 and ground == set((lib / "texture").glob("*.png"))
    margin, loop = [
        refs(next(lib.glob(f"RJSM_F02_{n}_asphalt/*.gltf")))
        for n in ["P1Margin", "Loop"]
    ]
    assert margin == loop and len(margin) == 3
    for i, count in enumerate(expected):
        name = f"{ASSET}_LOD{i}.gltf"
        for folder in [term / "probe", term / "official" / ASSET]:
            assert inspect(folder / name)["triangles"] == count
    before = {p: sha(p) for p in ground}
    result = stage_model(term, cfg, lib, official=True)
    assert all(sha(p) == h for p, h in before.items())
    paths = {
        xml.parent / lod.get("ModelFile")
        for xml in lib.glob("*/*.xml")
        for lod in ET.parse(xml).findall("LODS/LOD")
    }
    assert paths == set(lib.glob("*/*.gltf")) and len(paths) == 51
    images = set().union(*(refs(p) for p in paths))
    assert len(images) == 45 and images == set((lib / "texture").glob("*.png"))
    print("PASS 51 glTF, 45 images; traversal pending", result)


if __name__ == "__main__":
    stage(Path(sys.argv[1]).resolve())

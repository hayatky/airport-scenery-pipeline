# SPDX-License-Identifier: GPL-3.0-or-later
"""Native08: subtract the access strip without replacing terminal or parking data."""

import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

SCENE = Path("project/PackageSources/scene/placement.xml")
SELECT = "3946985b8e9cfb91e1ad8ee39d47e4a43853de3737810633a76b2383529179ef"
OLD = "4c966863dd8fae4c5f69a94789ece0aa7b62641a161767a78e719ef09a9adf61"
NEW = "60593dc9accf2031c056d0ffe603ab5b4e1f1692c137ebcada15003ac670b171"
BASE = "882a9227dac91cda000e6bf8fefe5c67332db5885060502b1d0a1382af6ac621"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def subtract(root, sel):
    # Apply the six deletions to the supplied tree, retaining unrelated edits.
    cut = {name: "{" + guid.upper() + "}" for name, guid in sel["remove_assets"]}

    def coords(rows):
        return {(r["lat"], r["lon"]) for r in rows}

    drop = coords(sel["remove_positions"])
    keep = []
    for node in list(root):
        if node.tag == "ProjectedMesh" and node.get("displayName") in cut:
            assert node.find("SceneryObject/LibraryObject").get(
                "name"
            ).upper() == cut.pop(node.get("displayName"))
            root.remove(node)
        elif (
            node.tag == "SceneryObject"
            and node.find("LibraryObject").get("name").upper()
            == sel["shared_guid_keep"]
        ):
            pt = float(node.get("lat")), float(node.get("lon"))
            if pt in drop:
                drop.remove(pt)
                root.remove(node)
            else:
                keep.append(pt)
    assert (
        not cut
        and not drop
        and len(keep) == 9
        and set(keep) == coords(sel["keep_lamps"])
    )


def selected(src, selection):
    assert sha(selection) == SELECT and sha(src / SCENE) == OLD
    sel = read(selection)
    root = ET.parse(src / SCENE).getroot()
    subtract(root, sel)
    assert [
        len(root.findall(k)) for k in ("ProjectedMesh", "SceneryObject", "Polygon")
    ] == [38, 232, 1]
    assert sorted(
        x.get("displayName") for x in root.findall("ProjectedMesh")
    ) == sorted(sel["keep_assets"])
    data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    assert hashlib.sha256(data).hexdigest() == NEW
    return data


def build(src, selection, out):
    from airports.RJSM.export_trials.shared import sums

    data = selected(src, selection)
    out.mkdir()
    (out / "placement.xml").write_bytes(data)
    shutil.copyfile(selection, out / "selection.json")
    shutil.copyfile(__file__, out / "native08.py")
    shutil.copyfile(Path(__file__).with_suffix(".md"), out / "windows.md")
    sums(out)
    (out / "READY").write_text(NEW + "\n")


def required(lib, scene):
    ids = {}
    files = set()
    models = set()
    for xml in lib.glob("*/*.xml"):
        if xml.parent.name == "texture":
            continue
        doc = ET.parse(xml)
        guid = doc.getroot().get("guid").upper()
        assert guid not in ids
        ids[guid] = xml.parent.name
        files.add(xml)
        for lod in doc.findall("LODS/LOD"):
            model = (xml.parent / lod.get("ModelFile")).resolve()
            assert model.parent == xml.parent and model not in models
            models.add(model)
            files.add(model)
            gltf = read(model)
            for key, folder, ext in (
                ("buffers", model.parent, ".bin"),
                ("images", lib / "texture", ".png"),
            ):
                for ref in gltf[key]:
                    p = (model.parent / unquote(ref["uri"])).resolve()
                    assert p.parent == folder and p.suffix.lower() == ext
                    files.add(p)
                    if key == "images":
                        files.add(p.with_suffix(".png.xml"))
    placed = {x.get("name").upper() for x in scene.iter("LibraryObject")}
    assert placed == set(ids)
    for node in scene.findall("ProjectedMesh"):
        assert ids[
            node.find("SceneryObject/LibraryObject").get("name").upper()
        ] == node.get("displayName")
    assert models == set(lib.glob("*/*.gltf"))
    assert all(p.is_file() for p in files)
    assert files == {p for p in lib.rglob("*") if p.is_file()}
    return files


def stage(src, out):
    here = Path(__file__).resolve().parent
    for line in (here / "SHA256SUMS").read_text().splitlines():
        h, key = line.split(maxsplit=1)
        assert sha(here / key) == h, key
    manifest = src.parent / "files.json"
    assert sha(manifest) == BASE
    for k, h in read(manifest).items():
        assert sha(src / k) == h, k
    selection = here / "selection.json"
    data = selected(src, selection)
    assert (
        data == (here / "placement.xml").read_bytes()
        and (here / "READY").read_text().strip() == NEW
    )
    lib = src / "project/PackageSources/modelLib"
    files = required(lib, ET.parse(src / SCENE))
    cut = {a for a, _ in read(selection)["remove_assets"]}
    copies = [p for p in files if p.parent.name not in cut]
    assert len(files) == 318 and len(copies) == 309
    assert src not in out.parents and here not in out.parents
    out.mkdir()
    for p in copies:
        target = out / p.relative_to(src / "project")
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(p, target)
        assert sha(target) == sha(p)
    scene = out / SCENE.relative_to("project")
    scene.parent.mkdir()
    scene.write_bytes(data)
    for k in ("Project.xml", "PackageDefinitions/rjsm-b47-ms04-full.xml"):
        target = out / k.replace("ms04-full", "native08")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(
            (src / "project" / k).read_bytes().replace(b"ms04-full", b"native08")
        )
    kept = required(out / "PackageSources/modelLib", ET.parse(scene))
    assert [
        sum(p.suffix.lower() == ext for p in kept) for ext in (".gltf", ".png", ".bin")
    ] == [66, 66, 66]
    print("PASS 309 files unchanged, 38 projections, 232 objects, 9 lamps", sha(scene))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks required")
    {"build": build, "stage": stage}[sys.argv[1]](
        *(Path(p).resolve() for p in sys.argv[2:])
    )

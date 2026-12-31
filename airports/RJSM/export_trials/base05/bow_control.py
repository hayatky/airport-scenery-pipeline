# SPDX-License-Identifier: GPL-3.0-or-later
"""Clone B sources to a new SDK project, omit only the Arc placement."""

import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENE = "PackageSources/scene/placement.xml"
PKG = "rjsm-b05-arc03"


def inventory(root):
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
        if p.is_file()
    }


def read(path):
    return json.loads(path.read_bytes())["sdk"]["sha256"]


def compare(b, d):
    old, new = inventory(b), inventory(d)
    if old.keys() != new.keys() or {k for k in old if old[k] != new[k]} != {
        "scene/placement.xml"
    }:
        raise ValueError("unexpected input difference")
    if (b / "scene/placement.xml").read_bytes() != (HERE / "B.xml").read_bytes():
        raise ValueError("wrong B")
    if (d / "scene/placement.xml").read_bytes() != (HERE / "control.xml").read_bytes():
        raise ValueError("wrong control")
    orig = ET.parse(b / "scene/placement.xml").getroot()
    if [el.tag for el in orig] != ["Polygon", "SceneryObject"]:
        raise ValueError("B elements")
    orig.remove(orig[1])
    if ET.canonicalize(ET.tostring(orig), strip_text=True) != ET.canonicalize(
        from_file=d / "scene/placement.xml", strip_text=True
    ):
        raise ValueError("polygon")
    return new


def run(src, dest, verify):
    if src in dest.parents or dest in src.parents or src == dest:
        raise ValueError("use separate directories")
    expected = read(HERE / "expected.json")
    if (
        read(src / "verification.json") != expected
        or ET.parse(src / "Project.xml").getroot().get("Name") != PKG
    ):
        raise ValueError("wrong B project")
    if not verify:
        dest.mkdir()
        shutil.copyfile(src / "Project.xml", dest / "Project.xml")
        shutil.copytree(src / "PackageDefinitions", dest / "PackageDefinitions")
        shutil.copytree(
            src / "PackageSources/modelLib", dest / "PackageSources/modelLib"
        )
        (dest / SCENE).parent.mkdir()
        shutil.copyfile(HERE / "control.xml", dest / SCENE)
    if (
        inventory(src / "PackageDefinitions") != inventory(dest / "PackageDefinitions")
        or (src / "Project.xml").read_bytes() != (dest / "Project.xml").read_bytes()
    ):
        raise ValueError("definitions")
    files = compare(src / "PackageSources", dest / "PackageSources")
    if not verify:
        (dest / "source-hashes.json").write_text(json.dumps(files, indent=2))
    else:
        if files != json.loads((dest / "source-hashes.json").read_bytes()):
            raise ValueError("source changed")
        actual = read(dest / "verification.json")
        if actual.keys() != expected.keys() or actual != inventory(
            dest / "Packages" / PKG
        ):
            raise ValueError("output inventory")
        changes = [k for k in expected if expected[k] != actual[k]]
        print("changed:", changes)
        if any("/modellib/" in k.lower() for k in changes) or not any(
            k.endswith("placement.bgl") for k in changes
        ):
            raise ValueError("invalid comparison")
    print("PASS control", len(files), "sources")


if __name__ == "__main__":
    run(
        Path(sys.argv[1]).resolve(),
        Path(sys.argv[2]).resolve(),
        sys.argv[3:] == ["verify"],
    )

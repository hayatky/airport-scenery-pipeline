# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Native08 trial handoff, stage verified inputs or compare SDK results."""

import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native08 import NEW, SCENE, SELECT, read, sha

HERE = Path(__file__).resolve().parent
NAME = "rjsm-b48-native-m06-g07"
TEXTURES = "3d3499a31c2a38b1c343a8c543440812d9994c0445e4de592cb729a454462bae"


def build(native, refs, out):
    from airports.RJSM.export_trials.shared import sums

    assert (
        sha(native / "selection.json") == SELECT
        and sha(native / "placement.xml") == NEW
    )
    assert sha(refs) == TEXTURES
    out.mkdir()
    for p in [
        native / "selection.json",
        native / "placement.xml",
        refs,
        *[
            HERE / k
            for k in ("combine48.py", "native08.py", "stage_margin.py", "trial48.py")
        ],
    ]:
        shutil.copyfile(p, out / p.name)
    shutil.copyfile(HERE / "trial48.md", out / "windows.md")
    (out / "READY").write_text(sums(out) + "\n")


def check(project):
    assert ET.parse(project / "Project.xml").getroot().get("Name") == NAME
    xml = project / SCENE.relative_to("project")
    assert sha(xml) == NEW
    scene = ET.parse(xml)
    selection = read(HERE / "selection.json")
    lamps = [
        (float(o.get("lat")), float(o.get("lon")))
        for o in scene.findall("SceneryObject")
        if o.find("LibraryObject").get("name").upper() == selection["shared_guid_keep"]
    ]
    assert (
        sorted(lamps) == sorted((r["lat"], r["lon"]) for r in selection["keep_lamps"])
        and len(lamps) == 9
    )
    assert (
        len(scene.findall("Polygon")) == 1
        and len(scene.findall("ProjectedMesh")) == 38
        and len(scene.findall("SceneryObject")) == 232
    )
    assert not scene.findall(".//Attribute[@name='VegetationDensity']")


def stage(base, margin, gate, out):
    from combine48 import compose

    compose(base, out, native=HERE / "selection.json", margin=margin, gate=gate)
    check(out)


def audit(project):
    check(project)
    report = read(project / "verification.json")["sdk"]
    assert (
        report["builds"] == 2
        and report["errors"] == report["warnings"] == 0
        and report["ktx2"] == 69
    )
    package = project / "Packages" / NAME
    refs = read(HERE / "textures.json")
    actual = {}
    for key, h in report["sha256"].items():
        p = package / key
        assert p.resolve().is_relative_to(package.resolve()) and sha(p) == h.lower(), (
            key
        )
        if key.lower().endswith(".ktx2"):
            assert p.name.lower() not in actual
            actual[p.name.lower()] = h.lower()
    if actual != refs:
        raise ValueError(
            sorted(
                k for k in actual.keys() | refs.keys() if actual.get(k) != refs.get(k)
            )
        )
    assert sum(k.lower().endswith(".bgl") for k in report["sha256"]) == 2
    print(
        "Verified", NAME, len(report["sha256"]), "package files and 69 texture hashes"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks required")
    mode = sys.argv[1]
    if mode != "build":
        assert sha(HERE / "SHA256SUMS") == (HERE / "READY").read_text().strip()
        for line in (HERE / "SHA256SUMS").read_text().splitlines():
            h, key = line.split(maxsplit=1)
            assert sha(HERE / key) == h, key
        assert sha(HERE / "textures.json") == TEXTURES
    {"build": build, "stage": stage, "audit": audit}[mode](
        *(Path(s).resolve() for s in sys.argv[2:])
    )

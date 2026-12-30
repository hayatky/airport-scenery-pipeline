# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage AP01 and optionally exercise standalone MSFS payloads in fresh folders."""

import argparse
import json
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

HOME = Path(__file__).resolve().parent


def stage(source, dest, blender):
    shutil.copytree(
        source,
        dest,
        ignore=shutil.ignore_patterns(
            "xp", "probe", "export_projected.py", "__pycache__"
        ),
    )
    script = dest / "export_projected.py"
    shutil.copyfile(HOME / script.name, script)
    with (dest / "probe.log").open("w") as log:
        subprocess.run(
            [
                blender,
                "-b",
                "--factory-startup",
                "-t",
                "6",
                "--python-exit-code",
                "1",
                "-P",
                script,
                "--",
                "--probe",
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    binaries = {p.relative_to(dest) for p in (dest / "probe").glob("*/*.bin")}
    assert binaries and binaries == {
        p.relative_to(source) for p in (source / "probe").glob("*/*.bin")
    }
    assert all((source / p).read_bytes() == (dest / p).read_bytes() for p in binaries)
    print(dest.name, len(binaries), "matching binaries")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--blender", required=True)
    parser.add_argument("--dsftool", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument(
        "--standalone", action="append", type=Path, default=[], metavar="PAYLOAD"
    )
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    src = args.input
    xp = out / "xp"
    shutil.copytree(src / "first/payload/xp", xp)
    (dsf,) = xp.rglob("*.dsf")
    decoded = out / "decoded.txt"
    subprocess.run(
        [args.dsftool, "--dsf2text", dsf, decoded], check=True, capture_output=True
    )
    text = decoded.read_text()
    assert (
        text.split("DIVISIONS", 1)[1]
        == (src / "first/decoded.txt").read_text().split("DIVISIONS", 1)[1]
    )
    assert text.count("BEGIN_POLYGON ") == 2 and "exclude" not in text
    folder = dsf.parents[2]
    for i, name in enumerate(["West", "Service"], 1):
        pol = (folder / f"{name}.pol").read_text().splitlines()
        assert f"TEXTURE {name}.png" in pol and f"LAYER_GROUP taxiways {i}" in pol
        alpha = Image.open(folder / f"{name}.png").getchannel("A")
        assert alpha.getextrema() == (0, 58 if i == 1 else 69)
        if name == "West":
            # Stand 3 reference axis x=-55, +/- 1 m, 16 pixels/m from x=-90.
            assert not alpha.crop((34 * 16, 0, 36 * 16, alpha.height)).getbbox()
        print(name, alpha.getextrema())
    ms = out / "msfs"
    stage(src / "Service/payload", ms, args.blender)
    placement = ET.parse(ms / "project/PackageSources/scene/placement.xml")
    (mesh,) = placement.getroot()
    assert mesh.tag == "ProjectedMesh" and mesh.get("drawOrder") == "MARKING"
    assert mesh.get("displayName") == "RJSM_AP01_Service"
    (gltf,) = (ms / "probe").glob("*/*.gltf")
    doc = json.loads(gltf.read_text())
    (mat,) = doc["materials"]
    idx = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    uri = doc["images"][doc["textures"][idx]["source"]]["uri"]
    for path in [gltf.parent / uri, ms / "maps/RJSM_AP01_Service_ALBD.png"]:
        assert Image.open(path).getchannel("A").tobytes() == alpha.tobytes()
    for i, source in enumerate(args.standalone):
        stage(source, out / "checks" / str(i), args.blender)


if __name__ == "__main__":
    main()

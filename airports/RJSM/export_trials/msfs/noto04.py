# SPDX-License-Identifier: GPL-3.0-or-later
"""Noto v2 terminal, fixed Native08 donor. Never write to a donor."""

import json
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "rjsm-b48-native-m06-g07"
TERM = "RJSM_Terminal"
SHA = "f354fe8dfc85d28eee5b0855d5fb4475f028c05529b4fb1b0d44fd2cc387cc27"
COUNTS = (111406, 32134, 4866, 594)


def build(base, source, refs, out):
    from airports.RJSM.export_lod_counts import inspect
    from airports.RJSM.export_trials.shared import digest, require_hash, sums
    from tools.pack_textures import pack

    require_hash(
        source / "SHA256SUMS",
        "e8b7c6c7c278eb69f43180b5f7b6730dd9cace8fa6bded6e035342f6956fc3de",
    )
    require_hash(
        refs / "sources.json",
        "319ad3028f89d78a314ccec905f50b63c4cff3bfe1589472ff441303cfc98e57",
    )
    require_hash(
        base / "candidate.zip",
        "a5b1a7f50458be6825f859e1addf0da26ce3885bd1709d83b48906302bfd04cf",
    )
    require_hash(
        base / "tools.zip",
        "5bc57baa6efa51fdf708b65efd552e74031a3f05d3578b51f1c444f1e7c09d79",
    )
    out.mkdir()
    root = out / "input"
    t = root / "terminal"
    (t / "textures").mkdir(parents=True)
    for line in (source / "SHA256SUMS").read_text().splitlines():
        h, k = line.split(maxsplit=1)
        require_hash(source / k, h)
        if not k.startswith("probe/"):
            shutil.copyfile(source / k, t / k)
    require_hash(t / (TERM + ".blend"), SHA)
    for i, n in enumerate(COUNTS):
        assert inspect(source / f"probe/{TERM}_LOD{i}.gltf")["triangles"] == n
    with zipfile.ZipFile(base / "tools.zip") as z:
        z.extractall(root / "tools")
    check = root / "tools/check_b.py"
    check.write_text(
        check.read_text()
        .replace(
            "32a59454870f8355c2d9c7a3cd09a5c6b28d9ada4a862903801c1da57efe4336", SHA
        )
        .replace("112006, 32734", "111406, 32134")
    )
    assert SHA in check.read_text()
    with zipfile.ZipFile(base / "candidate.zip") as z:
        z.extract("terminal/manifest.json", root)
        for k in ["Project.xml", "PackageDefinitions/rjsm-b48-ms04-full.xml"]:
            p = root / k.replace("rjsm-b48-ms04-full", NAME)
            p.parent.mkdir(exist_ok=True)
            p.write_bytes(
                z.read("project/" + k)
                .replace(b"rjsm-b48-ms04-full", NAME.encode())
                .replace(b"B48 MS04 full", NAME.encode())
            )
    for role, prefix in json.loads((t / "manifest.json").read_text())[
        "materials"
    ].items():
        pack(
            t / "textures",
            t / "packed",
            prefix,
            f0=0.06 if role == "Glass" else 0.04,
            fill_missing=True,
        )
    old = json.loads((refs / "sources.json").read_text())["sources"]
    changes = {
        p.name
        for p in (t / "packed/msfs2024").glob("*.png")
        if digest(p) != old["PackageSources/modelLib/texture/" + p.name]
    }
    assert changes == {
        "T_RJSM_Terminal_Trim_ALBD.png",
        "T_RJSM_Terminal_Trim_EMIS.png",
    }, changes
    for p in [refs / "sources.json", refs / "verification.json", HERE / "native08.py"]:
        shutil.copyfile(p, root / p.name)
    shutil.copyfile(__file__, out / "noto04.py")
    shutil.copyfile(HERE / "noto04.md", out / "windows.md")
    (out / "READY").write_text(sums(out) + "\n")


def stage(src, dest):
    root = HERE / "input"
    from native08 import NEW, read, required, sha

    from airports.RJSM.export_lod_counts import inspect
    from targets.msfs2024.scaffold import stage_model

    term = root / "terminal"
    data = read(root / "sources.json")
    ref = data["sources"]
    assert len(ref) == 315 and data["package"] == NAME
    t = Path("PackageSources/scene/placement.xml")
    assert sha(src / t) == data["placement"] == NEW
    lib = Path("PackageSources/modelLib")
    scene = ET.parse(src / t)
    assert {
        p.relative_to(src).as_posix(): sha(p) for p in required(src / lib, scene)
    } == ref
    assert (
        len(scene.findall("ProjectedMesh")) == 38
        and len(scene.findall("SceneryObject")) == 232
    )
    for i, n in enumerate(COUNTS):
        for f in [term / "probe", term / "official" / TERM]:
            assert inspect(f / f"{TERM}_LOD{i}.gltf")["triangles"] == n
    dest.mkdir()
    for k in [*ref, t, "Project.xml", f"PackageDefinitions/{NAME}.xml"]:
        p = Path(k)
        if p.parent.name == TERM and p.suffix in (".gltf", ".bin"):
            continue
        if (
            p.parent.name == "texture"
            and p.name.startswith("T_RJSM_Terminal_")
            and p.suffix == ".png"
        ):
            continue
        (dest / p).parent.mkdir(exist_ok=True, parents=True)
        if p.parts[0] != "PackageSources":
            assert sha(root / p) == sha(src / p)
        shutil.copyfile(src / p, dest / p)
    stage_model(term, read(term / "manifest.json"), dest / lib, official=True)
    got = {
        p.relative_to(dest).as_posix(): sha(p)
        for p in required(dest / lib, ET.parse(dest / t))
    }
    assert got.keys() == ref.keys() and sha(dest / t) == NEW
    delta = {k for k in ref if got[k] != ref[k]}
    print(sorted(delta))
    assert {Path(k).name for k in delta if Path(k).parent.name != TERM} == {
        "T_RJSM_Terminal_Trim_ALBD.png",
        "T_RJSM_Terminal_Trim_EMIS.png",
    }
    assert all(Path(k).suffix in (".bin", ".gltf", ".png") for k in delta)
    for i in (0, 1):
        assert str((lib / TERM / f"{TERM}_LOD{i}.bin").as_posix()) in delta
    (dest.parent / "noto-sources.json").open("x").write(json.dumps(got, indent=2))


def audit(dest):
    from native08 import read, sha

    sdk = read(dest / "verification.json")["sdk"]
    assert (
        sdk["builds"] == 2
        and sdk["errors"] == sdk["warnings"] == 0
        and sdk["ktx2"] == 69
    )
    old = read(HERE / "input/verification.json")["sdk"]["sha256"]
    cur = sdk["sha256"]
    assert cur.keys() == old.keys() and len(cur) == 144
    for k, h in cur.items():
        assert sha(dest / "Packages" / NAME / k) == h
    change = {
        Path(k).name.lower()
        for k in cur
        if k.lower().endswith(".ktx2") and cur[k] != old[k]
    }
    assert change == {
        "t_rjsm_terminal_trim_albd.png.ktx2",
        "t_rjsm_terminal_trim_emis.png.ktx2",
    }, change
    print("PASS 144 files, 69 KTX2, two changed textures")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    if sys.argv[1] != "build":
        sys.path[:0] = [str(HERE / "input"), str(HERE / "input/tools")]
        from native08 import sha

        assert sha(HERE / "SHA256SUMS") == (HERE / "READY").read_text().strip()
        for row in (HERE / "SHA256SUMS").read_text().splitlines():
            h, k = row.split(maxsplit=1)
            assert sha(HERE / k) == h, k
    {"build": build, "stage": stage, "audit": audit}[sys.argv[1]](
        *(Path(p).resolve() for p in sys.argv[2:])
    )

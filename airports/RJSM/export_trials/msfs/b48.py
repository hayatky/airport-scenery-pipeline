# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace only the terminal in a pinned MS04-full package."""

import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from airports.RJSM.export_lod_counts import inspect
from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.msfs.check_b import ASSET, B47
from airports.RJSM.export_trials.shared import digest, finish, require_hash

BASE = "6390051d04da71abe27f401b3a5d0a338be2e14e8fabbdbbe7566d2b8994d5eb"
HERE = Path(__file__).parent
B48 = "32a59454870f8355c2d9c7a3cd09a5c6b28d9ada4a862903801c1da57efe4336"
NAME = ASSET + ".blend"


def tools(folder):
    # Only patch the embedded copies from the pinned archive; no global allowlist changes.
    check = folder / "check_b.py"
    text = check.read_text()
    text = (
        text[: text.index("B47 =")]
        + f'B48 = "{B48}"\nAPPROVED = {{B48: (112006, 32734, 4866, 594)}}\n'
        + text[text.index("ASSET =") :]
    )
    text = (
        text.replace(
            'version = "B47" if expected == APPROVED[B47] else "B46"', 'version = "B48"'
        )
        .replace(
            'version + " / walking pending"',
            'version + " / desk only / walking pending"',
        )
        .replace('if version == "B47":', 'if version == "B48":')
    )
    assert "B47" not in text and "B46" not in text
    check.write_text(text)
    stage = folder / "stage_b.py"
    stage.write_text(stage.read_text().replace("B47", "B48"))
    shutil.copyfile(HERE / "reuse_ground.py", folder / "reuse_ground.py")


def substitute(root, source):
    term = root / "terminal"
    require_hash(term / NAME, B47)
    require_hash(source / NAME, B48)
    assert {p.name: digest(p) for p in (term / "textures").glob("*.png")} == {
        p.name: digest(p) for p in (source / "textures").glob("*.png")
    }
    shutil.copyfile(source / NAME, term / NAME)
    plan = root / "plan.json"
    assert json.loads(plan.read_text())["terminal"] == B47
    plan.write_text(plan.read_text().replace(B47, B48))


def package(base, source, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    require_hash(base / "candidate.zip", BASE)
    require_hash(
        base / "tools.zip",
        "6a2543060ce33b7fc45a054cbf4b5ce808b2efbe70f215aa09a5ec0fbf620a16",
    )
    require_hash(
        source / "SHA256SUMS",
        "8247a6b7ecc0be1176fc33a7c0c371f566a3011f5e65552599dc96165a8670e4",
    )
    for line in (source / "SHA256SUMS").read_text().splitlines():
        h, key = line.split(maxsplit=1)
        require_hash(source / key, h)
    out.mkdir()
    for name in ("candidate", "tools"):
        with (
            tempfile.TemporaryDirectory() as tmp,
            zipfile.ZipFile(base / (name + ".zip")) as z,
        ):
            root = Path(tmp)
            z.extractall(root)
            if name == "candidate":
                substitute(root, source)
                project = root / "project"
                for p in [
                    project / "Project.xml",
                    project / "PackageDefinitions/rjsm-b47-ms04-full.xml",
                ]:
                    p.write_bytes(
                        p.read_bytes()
                        .replace(b"b47-ms04-full", b"b48-ms04-full")
                        .replace(b"B47 MS04", b"B48 MS04")
                    )
                    p.rename(p.with_name(p.name.replace("b47-", "b48-")))
                placement = project / "PackageSources/scene/placement.xml"
                require_hash(
                    placement,
                    "4c966863dd8fae4c5f69a94789ece0aa7b62641a161767a78e719ef09a9adf61",
                )
                shutil.copyfile(placement, out / "placement.xml")
            else:
                tools(root)
            files = {
                p.relative_to(root).as_posix(): p
                for p in root.rglob("*")
                if p.is_file()
            }
            changed = {
                k
                for k, p in files.items()
                if k not in z.namelist() or z.read(k) != p.read_bytes()
            }
            assert changed == (
                {
                    "terminal/" + NAME,
                    "plan.json",
                    "project/Project.xml",
                    "project/PackageDefinitions/rjsm-b48-ms04-full.xml",
                }
                if name == "candidate"
                else {"check_b.py", "stage_b.py", "reuse_ground.py"}
            ), changed
            assert len(files) == (209 if name == "candidate" else 22)
            archive(out, name, files)
    (out / "candidate-files.json").rename(out / "files.json")
    counts = [
        dict(lod=i, **inspect(source / "probe" / f"{ASSET}_LOD{i}.gltf"))
        for i in range(4)
    ]
    assert json.loads(json.dumps(counts)) == json.loads(
        (base / "standard-counts.json").read_text()
    )
    shutil.copyfile(base / "standard-counts.json", out / "standard-counts.json")
    for k in ("compare.jpg", "plan.png"):
        shutil.copyfile(source.parent / k, out / k)
    shutil.copyfile(HERE / "b48.md", out / "windows.md")
    finish(out, digest(out / "candidate.zip"))


if __name__ == "__main__":
    package(*map(Path, sys.argv[1:]))

# SPDX-License-Identifier: GPL-3.0-or-later
"""Windows: after successful MS04-full stage, copy sources only to a fresh project."""

import hashlib
import shutil
import sys
from pathlib import Path


def clone(project, patch, expected, out):
    scene = Path("PackageSources/scene/placement.xml")
    old = (project / scene).read_bytes()
    new = patch.read_bytes()
    if (
        hashlib.sha256(old).hexdigest()
        != "4c966863dd8fae4c5f69a94789ece0aa7b62641a161767a78e719ef09a9adf61"
    ):
        raise ValueError("Expected unchanged MS04 full placement")
    if (
        hashlib.sha256(new).hexdigest() != expected
        or not new.startswith(old.split(b"</FSData>")[0])
        or new == old
    ):
        raise ValueError("Unexpected MS05 XML")
    if project.resolve() in out.resolve().parents:
        raise ValueError("Use a sibling project")
    lib = project / "PackageSources/modelLib"
    if (
        len(list(lib.glob("*/*.gltf"))) != 69
        or len(list((lib / "texture").glob("*.png"))) != 66
    ):
        raise ValueError("Run the complete MS04 full reference checks first")
    out.mkdir()
    shutil.copytree(project / "PackageSources", out / "PackageSources")
    (out / scene).write_bytes(new)
    for file, h in {
        "Project.xml": "18c3a74b69095b5b886b205f0be5f54e7c409d909e6a72f1d3d4f07da9c2ef3f",
        "PackageDefinitions/rjsm-b47-ms04-full.xml": "88d4ad7476f60736fa432e4755389ef779e6c560b6e19959ba3c4d8909eafc45",
    }.items():
        data = (project / file).read_bytes()
        if hashlib.sha256(data).hexdigest() != h:
            raise ValueError(file)
        target = out / file.replace("ms04-full", "ms05")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(
            data.replace(b"ms04-full", b"ms05").replace(b"MS04 full", b"MS05")
        )


if __name__ == "__main__":
    clone(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]))

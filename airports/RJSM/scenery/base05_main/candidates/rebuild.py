# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["bpy==4.5.17","numpy==1.26.4","pillow==13.0.0"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build independent simulator inputs and check their content against pinned models."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
MODELS = {
    "XP-Arc-D": ("MainArc", ["--windows", "--full-span", "--flush"]),
    "XP-Gable-D": ("MainGable", []),
    "XP-East-C": ("MainEast", []),
    "MS-Arc-B": ("MainArc", ["--windows", "--full-span"]),
    "MS-Tower": ("MainTower", []),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def signature(folder):
    bpy.ops.wm.open_mainfile(
        filepath=str(folder / (folder.name + ".blend")),
        load_ui=False,
        use_scripts=False,
    )
    sig = {"manifest": digest((folder / "manifest.json").read_bytes())}
    for i in range(4):
        key = f"{i + 1}0_LOD{i}"
        mesh = []
        uv = []
        for obj in sorted(bpy.data.collections[key].all_objects, key=lambda o: o.name):
            m = obj.data
            mesh.append(
                (
                    obj.name,
                    [tuple(v) for v in obj.matrix_world],
                    [tuple(v.co) for v in m.vertices],
                    [(tuple(f.vertices), f.material_index) for f in m.polygons],
                    [mat.name for mat in m.materials],
                )
            )
            uv.append(
                (
                    obj.name,
                    [
                        (layer.name, [tuple(q.uv) for q in layer.data])
                        for layer in m.uv_layers
                    ],
                )
            )
        sig[key] = dict(mesh=digest(repr(mesh).encode()), uv=digest(repr(uv).encode()))
    for f in sorted((folder / "textures").glob("*.png")):
        sig[f.name] = digest(f.read_bytes())
    return sig


def run(script, *args):
    subprocess.run([sys.executable, "-B", str(script), *args], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=MODELS)
    args = parser.parse_args()
    expected = json.loads((HERE / "expected.json").read_text())
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for name, (model, flags) in MODELS.items():
        if args.only and args.only != name:
            continue
        dest = out / name / ("RJSM_B05" + model)
        dest.mkdir(parents=True)
        arc = model == "MainArc"
        manifest = (
            HERE.parent / model / "manifest.json" if arc else HERE / (model + ".json")
        )
        shutil.copyfile(manifest, dest / "manifest.json")
        run(HERE.parent / "textures.py" if arc else HERE / "atlas.py", dest, *flags)
        run(HERE.parent / "build.py" if arc else HERE / "geometry.py", *flags, dest)
        blend = dest / (dest.name + ".blend")
        raw = blend.with_suffix(".raw.blend")
        blend.rename(raw)
        run(
            HERE / "strict.py",
            blend,
            "--",
            "--all-lods",
            "--profile-family",
            "building",
            "--strict-warnings",
            "--output",
            dest.parent / "qa.json",
        )
        raw.unlink()
        for path in (Path.home(), dest):
            if bytes(path) in blend.read_bytes():
                raise ValueError(f"{name}: local path in Blender file")
        actual = signature(dest)
        (dest.parent / "signature.json").write_text(json.dumps(actual, indent=2) + "\n")
        diff = [
            k
            for k in sorted(actual.keys() | expected[name].keys())
            if actual.get(k) != expected[name].get(k)
        ]
        if diff:
            raise ValueError(f"{name}: {diff}")
        paths = [
            blend,
            dest / "manifest.json",
            *sorted((dest / "textures").glob("*.png")),
        ]
        (dest / "SHA256SUMS").write_text(
            "".join(
                f"{digest(f.read_bytes())}  {f.relative_to(dest).as_posix()}\n"
                for f in paths
            )
        )
        print(name, "MATCH", flush=True)


if __name__ == "__main__":
    main()

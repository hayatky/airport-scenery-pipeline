"""Host runner. Facility scripts provide draw(parts,lod) and edit_test(objects)."""

import json
import os
import shutil
import subprocess
import sys
from inspect import signature
from pathlib import Path

from . import msfs_night
from .atlas import trims
from .pbr import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def blender_bin():
    if override := os.getenv("BLENDER_BIN"):
        return override
    if sys.platform == "win32":
        default = (
            Path(os.getenv("PROGRAMFILES", "C:/Program Files"))
            / "Blender Foundation/Blender 4.5/blender.exe"
        )
    elif sys.platform == "darwin":
        default = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    else:
        return "blender"
    return str(default) if default.is_file() else "blender"


BLENDER = blender_bin()


def assert_no_personal_paths(blend_path):
    """Scan the entire saved stream, including UI state and unused string tails."""
    path = Path(blend_path)
    with path.open("rb") as raw:
        header = raw.read(7)
    if header.startswith(b"\x28\xb5\x2f\xfd"):
        try:
            from compression import zstd
        except ImportError:  # Python 3.11–3.13
            import zstandard as zstd

        stream = zstd.open(path, "rb")
    elif header == b"BLENDER":
        stream = path.open("rb")
    else:
        raise ValueError(f"Unknown blend format: {path.name}")

    home = Path.home()
    markers = [b"/Users/", b"\\Users\\"]
    if home != home.parent:
        markers.append(bytes(home))
    overlap = max(map(len, markers)) - 1
    tail = b""
    with stream:
        while chunk := stream.read(1024 * 1024):
            data = tail + chunk
            if any(marker in data for marker in markers):
                raise ValueError(f"Personal path in {path.name}")
            tail = data[-overlap:]


def prefixes(config):
    if "materials" in config:
        return config["materials"]
    result = {"Opaque": config["prefix"]}
    if config["has_glass"]:
        result["Glass"] = config["prefix"]
    return result


def inspect(base, work, config):
    assert_no_personal_paths(work / f"{config['asset']}.blend")
    report = work / "qa.json"
    subprocess.run(
        [
            *base,
            work / f"{config['asset']}.blend",
            "-P",
            ROOT / "tools/inspect_asset.py",
            "--",
            "--all-lods",
            "--profile-family",
            config["profile"],
            "--strict-warnings",
            "--output",
            report,
        ],
        check=True,
    )
    data = json.loads(report.read_text(encoding="utf-8"))
    for name, lod in data["lods"].items():
        m = lod["metrics"]
        if (
            not lod["passed"]
            or lod["warnings"]
            or any(
                m[k]
                for k in (
                    "missing_images",
                    "absolute_image_paths",
                    "unused_font_count",
                    "nested_collection_objects",
                    "unapplied_modifier_objects",
                )
            )
        ):
            raise ValueError((name, report))


def montage(folder, names, output):
    from PIL import Image, ImageDraw

    with Image.open(folder / f"{names[0]}.png") as first:
        w, h = first.size
    sheet = Image.new("RGB", (2 * w, ((len(names) + 1) // 2) * (h + 26)), "#20262b")
    for i, name in enumerate(names):
        x, y = i % 2 * w, i // 2 * (h + 26)
        with Image.open(folder / f"{name}.png") as im:
            sheet.paste(im, (x, y))
        ImageDraw.Draw(sheet).text((x + 8, y + h + 5), name, fill="white", font_size=15)
    sheet.save(folder / f"{output}.png")


def run(script, run_name, *, blender=None, review=True):
    """Run a facility script with an adjacent manifest in a fresh work directory."""
    from runpy import run_path

    from PIL import Image, ImageDraw

    blender = blender or blender_bin()
    script = Path(script).resolve()
    if not run_name or Path(run_name).name != run_name or run_name in {".", ".."}:
        raise ValueError(run_name)
    config = json.loads(script.with_name("manifest.json").read_text(encoding="utf8"))
    spec = run_path(str(script))
    work = HERE.parents[1] / "work" / run_name
    work.mkdir(parents=True, exist_ok=False)
    source = work / "source"
    source.mkdir()
    layouts = spec.get("ATLAS", trims())
    names = prefixes(config)
    generator = spec.get("generate", generate)
    options = (
        {"blender": blender} if "blender" in signature(generator).parameters else {}
    )
    for prefix in set(names.values()):
        role = next(r for r, p in names.items() if p == prefix)
        layout = layouts[role] if isinstance(layouts, dict) else layouts
        generator(source, prefix, layout, **options)
    base = [blender, "-b", "--factory-startup", "--python-exit-code", "1"]

    def invoke(mode, folder):
        subprocess.run(
            [*base, "-P", HERE / "scene.py", "--", mode, script, folder], check=True
        )

    invoke("build", work)
    inspect(base, work, config)
    for prefix in set(names.values()):
        subprocess.run(
            [
                sys.executable,
                ROOT / "tools/pack_textures.py",
                source,
                work / "packed",
                prefix,
                "--flip-normal-y",
            ],
            check=True,
        )
        role = next(r for r, p in names.items() if p == prefix)
        msfs_night.prepare(
            work / "packed/msfs2024",
            config["asset"],
            prefix,
            layouts[role] if isinstance(layouts, dict) else layouts,
        )
    copy = work / "edit_test"
    copy.mkdir()
    blend = work / f"{config['asset']}.blend"
    shutil.copy2(blend, copy / blend.name)
    shutil.copytree(source, copy / "source")
    role, key = spec.get("EDIT_CELL", ("Opaque", "band"))
    layout = layouts[role] if isinstance(layouts, dict) else layouts
    x, y, r, b = layout.cells[key]
    color = copy / "source" / f"{names[role]}_BaseColor.png"
    with Image.open(color) as im:
        paint = (
            (87, 115, 139)
            if im.getpixel((x, y))[:3] != (87, 115, 139)
            else (166, 84, 57)
        )
        ImageDraw.Draw(im).rectangle((x, y, r - 1, b - 1), paint)
        im.save(color)
    invoke("edit", copy)
    inspect(base, copy, config)
    with Image.open(copy / "gltf" / color.name) as im:
        if im.getpixel((x + layout.pad, y + layout.pad))[:3] != paint:
            raise ValueError("Edited texture missing from glTF")
    if review:
        invoke("review", work)
        montage(
            work / "review",
            ["day", "landside", "dusk", "night", "checker", "orientation"],
            "review",
        )
        montage(work / "review", [f"lod{i}" for i in range(4)], "lods")
    return work

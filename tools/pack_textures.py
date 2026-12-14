# SPDX-License-Identifier: GPL-3.0-or-later
"""Pack 8-bit <prefix>_<map>.png textures for both simulators."""

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageOps


def pack(
    source: Path,
    output: Path,
    prefix: str,
    *,
    f0=0.04,
    ao_strength=0.0,
    fill_missing=False,
    flip_normal_y=True,
):
    if not prefix or Path(prefix).name != prefix or "\\" in prefix:
        raise ValueError("Expected a filename prefix")
    if not (0 < f0 <= 1 and 0 <= ao_strength <= 1):
        raise ValueError("Expected 0 < F0 <= 1 and 0 <= AO strength <= 1")

    defaults = dict(
        Normal=(128, 128, 255), Roughness=178, Metallic=0, AO=255, Emissive=(0, 0, 0)
    )

    def read(role, mode):
        path = source / f"{prefix}_{role}.png"
        if fill_missing and role in defaults and not path.exists():
            return Image.new(mode, color.size, defaults[role])
        with Image.open(path, formats=["PNG"]) as im:
            if any(n & (n - 1) for n in im.size):
                raise ValueError(f"Not power of two: {path}")
            if mode == "L":
                return im.convert("RGB").getchannel("R")
            return im.convert(mode)

    color = read("BaseColor", "RGBA")
    normal = read("Normal", "RGB")
    rough, metal, ao = (read(name, "L") for name in ("Roughness", "Metallic", "AO"))
    emission = (
        read("Emissive", "RGB")
        if fill_missing or (source / f"{prefix}_Emissive.png").exists()
        else None
    )
    if any(
        im.size != color.size
        for im in (normal, rough, metal, ao, emission)
        if im is not None
    ):
        raise ValueError("All maps must have identical dimensions")
    xp = output / "xplane12"
    ms = output / "msfs2024"
    for folder in (xp, ms):
        folder.mkdir(parents=True, exist_ok=True)
    albedo = color
    if ao_strength:
        rgb = color.convert("RGB")
        shaded = ImageChops.multiply(rgb, ao.convert("RGB"))
        albedo = Image.blend(rgb, shaded, ao_strength)
        albedo.putalpha(color.getchannel("A"))
    albedo.save(xp / f"{prefix}.png")
    x, y, z = normal.split()
    reflectance = metal.point(
        [max(1, round(255 * f0 + (1 - f0) * m)) for m in range(256)]
    )
    Image.merge("RGBA", (x, y, reflectance, ImageOps.invert(rough))).save(
        xp / f"{prefix}_NML.png"
    )
    color.save(ms / f"{prefix}_ALBD.png")
    Image.merge("RGB", (ao, rough, metal)).save(ms / f"{prefix}_COMP.png")
    Image.merge("RGB", (x, ImageOps.invert(y) if flip_normal_y else y, z)).save(
        ms / f"{prefix}_NORM.png"
    )
    for path in (xp / f"{prefix}_LIT.png", ms / f"{prefix}_EMIS.png"):
        if emission is None:
            path.unlink(missing_ok=True)
        else:
            emission.save(path)
    metadata = dict(
        prefix=prefix,
        f0=f0,
        ao_strength=ao_strength,
        flip_normal_y=flip_normal_y,
        msfs_normal_y="-Y" if flip_normal_y else "+Y",
        emissive=emission is not None,
        size=color.size,
    )
    (output / f"{prefix}.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("prefix")
    parser.add_argument("--fill-missing", action="store_true")
    parser.add_argument("--f0", type=float, default=0.04)
    parser.add_argument("--ao-strength", type=float, default=0.0)
    parser.add_argument(
        "--flip-normal-y",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Invert green for MSFS only (default on)",
    )
    pack(**vars(parser.parse_args()))

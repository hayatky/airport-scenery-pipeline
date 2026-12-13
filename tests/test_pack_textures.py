# SPDX-License-Identifier: GPL-3.0-or-later
import json
import subprocess
import sys

import pytest
from PIL import Image

from tools.pack_textures import pack


@pytest.fixture
def source(tmp_path):
    for role, mode, color in [
        ("BaseColor", "RGBA", (200, 100, 50, 77)),
        ("Normal", "RGB", (45, 200, 225)),
        ("AO", "L", 0),
        ("Roughness", "L", 55),
        ("Emissive", "RGB", (240, 30, 0)),
    ]:
        Image.new(mode, (2, 1), color).save(tmp_path / f"T_{role}.png")
    metal = Image.new("L", (2, 1))
    metal.putpixel((1, 0), 255)
    metal.save(tmp_path / "T_Metallic.png")
    return tmp_path


def test_channels_and_repeatability(source):
    out = source / "packed"
    xp = out / "xplane12"
    ms = out / "msfs2024"
    pack(source, out, "T", ao_strength=0.5)
    with Image.open(xp / "T_NML.png") as nml:
        assert nml.getpixel((0, 0)) == (45, 200, 10, 200)
        assert nml.getpixel((1, 0)) == (45, 200, 255, 200)
    for path, pixel in [
        (xp / "T.png", (100, 50, 25, 77)),
        (ms / "T_ALBD.png", (200, 100, 50, 77)),
        (ms / "T_COMP.png", (0, 55, 255)),
        (ms / "T_NORM.png", (45, 55, 225)),
        (xp / "T_LIT.png", (240, 30, 0)),
        (ms / "T_EMIS.png", (240, 30, 0)),
    ]:
        with Image.open(path) as image:
            assert image.getpixel((1, 0)) == pixel
    before = {p: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    pack(source, out, "T", ao_strength=0.5)
    assert all(p.read_bytes() == data for p, data in before.items())
    (source / "T_Emissive.png").unlink()
    pack(source, out, "T")
    assert not (xp / "T_LIT.png").exists() and not (ms / "T_EMIS.png").exists()


@pytest.mark.parametrize("flip", [True, False])
def test_cli(source, flip):
    flag = "--flip-normal-y" if flip else "--no-flip-normal-y"
    subprocess.run(
        [
            sys.executable,
            "tools/pack_textures.py",
            source,
            source,
            "T",
            flag,
            "--f0",
            "0.06",
        ],
        check=True,
    )
    assert (
        json.loads((source / "T.json").read_text(encoding="utf-8"))["flip_normal_y"]
        is flip
    )
    with Image.open(source / "msfs2024/T_NORM.png") as image:
        assert image.getpixel((0, 0))[1] == (55 if flip else 200)
    with Image.open(source / "xplane12/T_NML.png") as image:
        assert image.getpixel((0, 0))[2] == 15


@pytest.mark.parametrize("size", [(3, 1), (2, 2)])
def test_invalid_maps(source, size):
    Image.new("L", size).save(source / "T_AO.png")
    with pytest.raises(ValueError):
        pack(source, source, "T")

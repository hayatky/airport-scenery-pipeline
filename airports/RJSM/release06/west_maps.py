# SPDX-License-Identifier: GPL-3.0-or-later
"""Pack the existing MSFS asphalt maps for the projected mesh exporter."""

import shutil
import sys
from pathlib import Path

from PIL import Image

folder = Path(sys.argv[1])
textures = folder / "textures"
payload = folder / "payload"
maps = payload / "maps"
maps.mkdir()
key = "RJSM_A01_asphalt_"
for suffix in ("NORM.png", "ALBD.png"):
    shutil.copyfile(textures / (key + suffix), maps / (key + suffix))
rough = Image.open(textures / (key + "Roughness.png"))
metal = Image.open(textures / (key + "Metallic.png"))
Image.merge("RGB", (Image.new("L", rough.size, 255), rough, metal)).save(
    maps / (key + "COMP.png")
)
for src in ("airports/RJSM/export_projected.py", "targets/msfs2024/asobo.py"):
    shutil.copy(src, payload)

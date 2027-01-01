# /// script
# dependencies = ["numpy", "pillow", "pyproj"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Paint one 1K atlas per model. Every input is procedural, outputs are image PBR."""

import json
import sys
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from PIL import Image
from placements import placements
from pyproj import Geod

variant = sys.argv[2]
asset = "RJSM_B07North" + variant
cfg = next(p for p in placements() if p["id"] == asset)
out = Path(sys.argv[1]) / asset
folder = out / "textures"
folder.mkdir(parents=True)
airport = Path(__file__).resolve().parents[2]
origin = json.loads((airport / "layout.json").read_text())["origin"]
x, y, _ = cfg["origin_enu_m"]
lon, lat, _ = Geod(ellps="WGS84").fwd(
    origin["lon"], origin["lat"], np.degrees(np.arctan2(x, y)), np.hypot(x, y)
)
prefix = f"T_{asset}_Opaque"
manifest = dict(
    asset=asset,
    guid=str(uuid5(NAMESPACE_URL, "urn:scenery:rjsm:" + asset)),
    package="rjsm-misawa",
    creator="RJSM",
    profile="building",
    min_size=[32, 14, 4, 0],
    materials={"Opaque": prefix},
    lod_materials=[["Opaque"] for _ in range(4)],
    placement=dict(
        lat=round(lat, 8),
        lon=round(lon, 8),
        heading=cfg["heading_deg"],
        approximate=True,
    ),
    verified_in_sim=False,
    msfs_night_emissive_scale=4,
)
(out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
rng = np.random.default_rng(704 + ["Arc", "Bay", "Hall"].index(variant))
base = np.empty((1024, 1024, 3))
metal = np.zeros((1024, 1024))
rough = np.zeros_like(metal)
height = np.zeros_like(metal)
roof, door = {
    "Arc": ((129, 139, 136), (94, 103, 99)),
    "Bay": ((107, 117, 109), (62, 72, 70)),
    "Hall": ((154, 157, 150), (109, 117, 120)),
}[variant]
# Four square panels: metal barrel, front elevation, rear cladding, trim strips.
colors = [
    roof,
    door,
    (133, 138, 132),
    (180, 179, 163),
    (58, 64, 62),
    (123, 122, 111),
    (193, 193, 183),
    (83, 90, 85),
    (60, 75, 82),
    (156, 161, 154),
    (105, 105, 98),
]
for k, color in enumerate(colors):
    w = 512
    h = 512 if k < 3 else 64
    ix = 512 if k == 1 or k >= 3 else 0
    iy = 0 if k < 2 else 512 + max(0, k - 3) * 64
    a = np.s_[iy : iy + h, ix : ix + w]
    Y, X = np.mgrid[:h, :w]
    u = (X - 8) / (w - 16)
    v = (Y - 8) / (h - 16)

    def noise(n, m, w=w, h=h):
        return np.asarray(
            Image.fromarray(rng.normal(size=(m, n)).astype("f")).resize(
                (w, h), Image.Resampling.BICUBIC
            )
        )

    g = noise(15, 9) * 3 + noise(115, 81) * 2 + rng.normal(size=(h, w)) * 2.1
    rough[a] = 186 + g
    if k == 0:
        # Weathering follows runoff; narrow standing seams run over the vault.
        seam = (v * 24 + 0.5) % 1 - 0.5
        g += noise(6, 105) * 4 + noise(25, 12) * 2
        g += np.where(abs(seam) < 0.05, -23, np.where(seam < -0.42, 9, 0))
        g -= 9 * (np.abs((u * 5 + 0.5) % 1 - 0.5) < 0.012)
        height[a] = np.exp(-210 * seam**2) * 0.55
        metal[a] = 31
        rough[a] = 152 + g
    elif k == 1:
        g += noise(125, 5) * 3
        seam = np.abs((u * 12 + 0.5) % 1 - 0.5)
        g -= 25 * (seam < 0.035) + 13 * (np.abs((v * 7 + 0.5) % 1 - 0.5) < 0.019)
        g -= 35 * np.clip((v - 0.81) * 5, 0, 1) + 22 * np.clip((0.31 - v) * 5, 0, 1)
        g -= 23 * np.clip((np.abs(u - 0.5) - 0.39) * 10, 0, 1)
        g += np.where(u < 0.5, 4, -3)
        height[a] = -0.39 * (seam < 0.042)
        metal[a] = 22
    elif k == 2:
        g += noise(154, 8) * 4 - 18 * (np.abs((u * 18 + 0.5) % 1 - 0.5) < 0.04)
        g -= 30 * np.clip((v - 0.77) * 4, 0, 1)
        g -= 12 * (np.abs(v - 0.52) < 0.006)
    else:
        g += noise(80, 3) * 3
        if k == 8:
            g += 32 * (0.6 - v) - 24 * (abs((u * 6 + 0.5) % 1 - 0.5) < 0.04)
            rough[a] = 84
        elif k == 7:
            g -= 24 * (v * 7 % 1 < 0.28)
        elif k in (3, 5, 9):
            g -= 14 * (np.abs((u * 6 + 0.5) % 1 - 0.5) < 0.012)
            g -= 12 * np.clip((v - 0.78) * 5, 0, 1)
    base[a] = color + g[:, :, None]
dy, dx = np.gradient(height + rng.normal(size=height.shape) * 0.018)
norm = np.stack([-dx, dy, np.ones_like(dx)], axis=-1)
norm /= np.linalg.norm(norm, axis=-1, keepdims=True)
for key, pixels in [
    ("BaseColor", base),
    ("Normal", (norm + 1) * 127.5),
    ("Metallic", metal),
    ("Roughness", rough),
    ("Emissive", np.zeros_like(base)),
]:
    Image.fromarray(np.clip(np.rint(pixels), 0, 255).astype("uint8")).save(
        folder / f"{prefix}_{key}.png"
    )

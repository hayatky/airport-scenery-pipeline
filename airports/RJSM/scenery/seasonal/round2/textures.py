# /// script
# dependencies = ["numpy", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Snow crust, slush, damp paving and relief from a shared metre-space mask."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

out = Path(sys.argv[-1])
(out / "textures").mkdir(parents=True)
rng = np.random.default_rng(6502)
W, H = 2048, 1024
row, col = np.indices((H, W), dtype=np.float32)
x = (col + 0.5) / 54 - 19
y = 13 - (row + 0.5) / 54


def noise(nx, ny):
    return np.asarray(
        Image.fromarray(rng.standard_normal((ny, nx)).astype("f")).resize(
            (W, H), Image.Resampling.BICUBIC
        )
    )


def clip(t):
    return np.clip(t, 0, 1)


def field(cx, cy, rx, ry):
    return 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2


grain = noise(W, H)
ripple = noise(540, 310)
cloud = noise(57, 31)
broken = noise(166, 92)
# Deepest drift west of the tower. Leave a dark diagonal melt channel.
body = np.maximum.reduce(
    [
        field(-11, 3.9, 5.25, 3.5),
        field(-8.7, 0.1, 2.7, 3.7),
        field(2, 5.4, 10, 2.22),
        field(13.8, 5.05, 5.3, 2.43),
    ]
)
body = np.minimum(body, (7.48 - y) * 2.8)
channel = clip((0.39 - np.abs(x + 11.75 - 0.72 * (y - 4.7))) * 4) * clip(
    (y - 2.5) * 0.65
)
body -= channel * 1.17
body = np.minimum(body, (np.hypot((x + 6) * 0.79, y - 1.61) - 0.96) * 1.4)
rail = np.minimum((y - 11.22) * 3.7, (11.96 - y) * 3.8) + 0.35 * np.sin(x * 1.13)
margin = (
    np.maximum(body, rail)
    + cloud * 0.19
    + broken * 0.18
    + ripple * 0.112
    + grain * 0.061
)
margin = np.minimum(margin, np.maximum((7.77 - y) * 4, (y - 10.91) * 4))
snow = clip((margin + 0.12) * 3.2)
ice = clip((margin + 0.29) * 2.1) * (1 - snow)
wet = clip(
    0.68
    + 0.23 * cloud
    + 0.09 * broken
    + 0.05 * ripple
    + 0.26 * np.sin(0.75 * x + 0.19 * y)
)
# Fine dirty edges, a dull granular crown, and darker partially flooded joints.
joint = np.minimum(
    abs((x + 18.45 + 0.205) % 0.41 - 0.205), abs((y + 3.711 + 0.198) % 0.396 - 0.198)
)
seam = clip((0.021 - joint) * 58)
depth = clip(margin * 0.92)
paver = 138 - 56 * wet + grain * 4 + broken * 3 + cloud * 5 - 19 * seam
crust = 184 + 42 * depth + 6 * broken + 5 * ripple + 5 * grain + 3 * cloud
value = paver * (1 - snow - ice) + crust * snow + (148 + 17 * broken + 12 * grain) * ice
relief = (0.11 * depth + 0.017 * snow) * clip(0.85 + 0.09 * cloud + 0.08 * broken)
relief *= clip((11.86 - y) * 5) * clip((y + 3.59) * 3) * clip((18.29 - abs(x)) * 3)
# Shared edge samples across the two panels.
np.save(out / "height.npy", relief.astype("f"))
micro = (
    (0.18 * grain + 0.55 * ripple + 0.80 * broken) * snow
    + ice * (0.32 * grain + 0.48 * ripple)
    - (1 - snow) * (0.24 * seam + 0.025 * grain)
)
dy, dx = np.gradient(micro)
normal = np.stack((-dx, dy, np.ones_like(dx)), axis=-1)
normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
for key, data in {
    "BaseColor": np.stack(
        (value - 8 * snow + 2 * ice, value + snow, value + 10 * snow + 4 * wet), axis=2
    ),
    "Roughness": (161 - 108 * wet) * (1 - snow - ice)
    + snow * (175 + 32 * depth)
    + ice * 96
    + 5 * grain,
    "Normal": 127.5 * (normal + 1),
    "Metallic": grain * 0,
    "Emissive": grain * 0,
}.items():
    Image.fromarray(data.round().clip(0, 255).astype("uint8")).convert("RGB").save(
        out / "textures" / f"T_RJSM_DeckThaw_Opaque_{key}.png"
    )

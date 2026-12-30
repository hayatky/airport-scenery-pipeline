# /// script
# dependencies = ["numpy","pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[-1]) / "textures"
root.mkdir(parents=True)
rng = np.random.default_rng(312)


def field(n):
    return np.array(
        Image.fromarray(rng.standard_normal((n, n)).astype("f")).resize(
            (512, 512), Image.Resampling.BICUBIC
        )
    )


fine = field(512)
lumps = field(56) + field(16) * 0.65
y, x = np.indices(fine.shape)
soil = np.maximum(0.0, field(13) + 0.5) * np.exp(
    -np.minimum(y % 256, 255 - y % 256) / 41
)
rgb = 218 + lumps * 4 + fine * 3 - 34 * soil
dy, dx = np.gradient(lumps * 32 + fine * 6)
for key, data in {
    "BaseColor": np.stack((rgb - 10 + soil * 6, rgb, rgb + 8 - 8 * soil), axis=-1),
    "Normal": np.stack((128 - dx, 128 + dy, 255 - (dx**2 + dy**2) / 510), axis=-1),
    "Roughness": 212 - 27 * soil + fine * 6,
    "Metallic": fine * 0,
    "Emissive": fine * 0,
}.items():
    Image.fromarray(data.clip(0, 255).astype("uint8")).convert("RGB").save(
        root / f"T_RJSM_SnowStudy_Opaque_{key}.png"
    )

# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
from uuid import UUID

import pytest
from PIL import Image

from airports.ROMY.scenery.tower.maps import CELLS, SIZE, generate
from targets.xplane12.check_obj import BOUNDS, validate

SCENERY = Path("airports/ROMY/scenery")
CONFIG = json.loads((SCENERY / "tower/manifest.json").read_text())


def test_tower_manifest():
    guid = UUID(CONFIG["guid"])
    assert guid.version == 4
    assert guid == UUID("95C94AE4-48A2-4C56-B788-5DB063069B6C")
    assert (
        CONFIG["guid"]
        != json.loads((SCENERY / "smoke_test/manifest.json").read_text())["guid"]
    )
    assert CONFIG["min_size"] == [35, 18, 6, 0]


def test_atlas(tmp_path):
    prefix = CONFIG["prefix"]
    generate(tmp_path, prefix)
    cells = list(CELLS.items())
    for i, (_, (x, y, r, b)) in enumerate(cells):
        assert 0 <= x < r - 16 and r <= SIZE and 0 <= y < b - 16 and b <= SIZE
        for _, (u, v, s, t) in cells[:i]:
            assert x >= s or y >= t or r <= u or b <= v
    for role in ("BaseColor", "Normal", "AO", "Roughness", "Metallic", "Emissive"):
        with Image.open(tmp_path / f"{prefix}_{role}.png") as im:
            assert im.size == (2048, 2048)
            for name, (x, y, r, b) in cells:
                if role == "BaseColor":
                    alpha = im.crop((x, y, r, b)).getchannel("A").getextrema()
                    if name.startswith("glass"):
                        assert 0 < alpha[0] <= alpha[1] < 255
                    else:
                        assert alpha == (255, 255)
                if role == "Emissive" and name in {"screen", "lamp", "night", "red"}:
                    assert im.crop((x, y, r, b)).getbbox()


@pytest.mark.parametrize("smoke", [True, False])
def test_obj_draw_order(tmp_path, smoke):
    for suffix in ("", "_NML", "_LIT"):
        (tmp_path / f"atlas{suffix}.png").touch()
    expected = (
        [(120, 12), (96, 12), (84, 12), (36, 0)]
        if smoke
        else [(45, 24), (36, 24), (27, 24), (8, 0)]
    )
    options = {} if smoke else dict(expected=expected, glass_region=(0.5, 0.625, 1, 1))
    glass = ".9 .9" if smoke else ".6 .7"
    header = [
        "I",
        "800",
        "OBJ",
        "TEXTURE atlas.png",
        "TEXTURE_NORMAL atlas_NML.png",
        "TEXTURE_LIT atlas_LIT.png",
        "NORMAL_METALNESS",
        "GLOBAL_specular 1",
        f"POINT_COUNTS 2 0 0 {sum(n * 3 for n, _ in expected)}",
        "VT 0 0 0 0 1 0 .1 .1",
        f"VT 1 0 0 0 1 0 {glass}",
    ]
    indices = []
    draws = []
    for i, (n, g) in enumerate(expected):
        draws.extend(
            [f"ATTR_LOD {BOUNDS[i]} {BOUNDS[i + 1]}", f"TRIS {len(indices)} {3 * n}"]
        )
        indices.extend(["IDX 0"] * (3 * (n - g)) + ["IDX 1"] * (3 * g))
    data = "\n".join(header + indices + draws)
    assert validate(data, tmp_path, "atlas", **options) == [n for n, _ in expected]
    with pytest.raises(ValueError, match="draw order"):
        validate(
            data.replace("IDX 0\nIDX 1", "IDX 1\nIDX 0", 1),
            tmp_path,
            "atlas",
            **options,
        )

"""GeographicLib WGS84 reference offsets and pixel-to-UV invariants."""

import json
from pathlib import Path

import pytest

from airports.RJNW.scenery._common import coords
from airports.RJNW.scenery._common.atlas import Atlas, trims


def test_local_axes_and_roundtrip():
    assert pytest.approx(336.77) == coords.HEADING
    lat, lon = coords.point(coords.ARP)
    east = coords.forward(100, 0)
    land = coords.forward(0, 100)
    assert east[0] > lat and east[1] > lon
    assert land[0] > lat and land[1] < lon
    for feature in coords.FEATURES:
        xy = coords.inverse(feature)
        assert coords.forward(*xy) == pytest.approx(
            coords.point(feature), rel=0, abs=1e-10
        )
    for bad in ((float("nan"), 0), (0, 10001)):
        with pytest.raises(ValueError):
            coords.forward(*bad)


def test_terminal_placement(tmp_path):
    center = "RJNW_Terminal"
    ends = coords.pier_ends(center)
    assert ends[3] == pytest.approx((-10.336599971, -40.672591102), abs=1e-6, rel=0)
    assert ends[4] == pytest.approx((41.542012623, -42.299400068), abs=1e-6, rel=0)
    original = Path(coords.__file__).parents[1] / "terminal/manifest.json"
    path = tmp_path / "manifest.json"
    path.write_bytes(original.read_bytes())
    with pytest.raises(ValueError, match="Pier error"):
        coords.update_placement(
            path, center, ends={**ends, 4: (ends[4][0] + 0.101, ends[4][1])}
        )
    assert path.read_bytes() == original.read_bytes()
    coords.update_placement(path, center, ends=ends)
    updated = json.loads(path.read_text())
    assert updated["guid"] == json.loads(original.read_text())["guid"]
    assert updated["placement"]["approximate"] is False
    assert updated["placement"]["heading"] == pytest.approx(336.77)
    assert coords.point(updated["placement"]) == coords.point(center)


def test_atlas_margins_orientation_and_aspect():
    atlas = Atlas(100, 5).band("sign", 10, 40).cell("wall", (0, 40, 100, 90))
    assert atlas.project("sign", [-2, 0, 0], [0, 0, 1]) == [
        (0.05, 0.65),
        (0.95, 0.65),
        (0.95, 0.85),
    ]
    origin, end = atlas.project("wall", [0, 1], [0, 1])
    assert end[0] - origin[0] == pytest.approx(end[1] - origin[1])
    with pytest.raises(ValueError, match="Collapsed"):
        atlas.project("wall", [0, 1], [0, 0])
    assert len(trims().cells) == 12


@pytest.mark.parametrize(
    "rect", [(4, 4, 19, 19), (-1, 0, 50, 50), (50, 10, 101, 60), (50, 2, 60, 33)]
)
def test_reject_overlap_outside_or_no_gutter(rect):
    atlas = Atlas(100, 5).cell("A", (0, 0, 45, 45))
    with pytest.raises(ValueError):
        atlas.cell("B", rect)
    assert list(atlas.cells) == ["A"]


@pytest.mark.parametrize(
    "name",
    [
        "NotoSansJP-Regular.ttf",
        "meiryob.ttc",
        "meiryo.ttc",
        "YuGothB.ttc",
        "yugothb.ttc",
    ],
)
def test_windows_font_search(tmp_path, monkeypatch, name):
    from airports.RJNW.scenery._common import fonts

    monkeypatch.delenv("RJNW_SIGN_FONT", raising=False)
    monkeypatch.setenv("WINDIR", str(tmp_path))
    folder = tmp_path / "Fonts"
    folder.mkdir()
    (folder / name).touch()
    (folder / "NotoSansJP-VF.ttf").touch()
    monkeypatch.setattr(Path, "is_dir", lambda self: self == folder)
    assert fonts.font_path() == folder / name
    override = tmp_path / "override.ttf"
    override.touch()
    monkeypatch.setenv("RJNW_SIGN_FONT", str(override))
    assert fonts.font_path() == override


def test_asobo_initializes_empty_scene_once(monkeypatch):
    import sys
    from types import SimpleNamespace

    from targets.msfs2024.asobo import enable_asobo

    class Presets(list):
        def add(self):
            self.append(SimpleNamespace())
            return self[-1]

    presets = Presets()
    enabled = set()

    def enable(module):
        assert module == "io_scene_gltf2_msfs_2024"
        assert not enabled
        enabled.add(module)
        return {"FINISHED"}

    bpy = SimpleNamespace(
        context=SimpleNamespace(
            scene=SimpleNamespace(msfs_multi_exporter_settings_presets=presets),
            preferences=SimpleNamespace(addons=enabled),
        ),
        ops=SimpleNamespace(preferences=SimpleNamespace(addon_enable=enable)),
    )
    monkeypatch.setitem(sys.modules, "bpy", bpy)
    export = SimpleNamespace()
    prefix = "io_scene_gltf2_msfs_2024.io.exp."
    monkeypatch.setitem(
        sys.modules, prefix + "msfs_export", SimpleNamespace(Export=export)
    )
    finish = object()
    monkeypatch.setitem(
        sys.modules,
        prefix + "textureLib.msfs_texturelib",
        SimpleNamespace(export_texturelib_with_gltf=finish),
    )
    assert enable_asobo() is finish
    assert enable_asobo() is finish
    assert len(presets) == 1
    assert export.msfs_export_settings is presets[0]
    assert presets[0].enable_msfs_extension

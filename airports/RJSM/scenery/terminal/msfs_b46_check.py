"""Check the isolated B46 envelope and retained terminal against a fresh control."""

import json
import sys
from pathlib import Path

import numpy as np
from lounge_lights_check import metadata
from PIL import Image, ImageChops
from xp_walk_check import read


def check_packing(folder, scene):
    # Multiple contributing sockets cause a warning even when their samplers agree.
    def packed(slot):
        texture = scene["textures"][slot["index"]]
        return folder / "probe" / scene["images"][texture["source"]]["uri"]

    for material in scene["materials"]:
        pbr = material["pbrMetallicRoughness"]
        base = packed(pbr["baseColorTexture"])
        original = folder / "textures" / base.name
        with Image.open(base) as a, Image.open(original) as b:
            assert a.mode == b.mode and a.tobytes() == b.tobytes()
        mr = packed(pbr["metallicRoughnessTexture"])
        with Image.open(mr) as pair:
            for channel, suffix in [("B", "Metallic"), ("G", "Roughness")]:
                with Image.open(
                    original.with_name(base.name.replace("BaseColor", suffix))
                ) as source:
                    assert not ImageChops.difference(
                        pair.getchannel(channel), source.convert("RGB").getchannel("R")
                    ).getbbox(), suffix
        print(
            "packed channels verified",
            material["name"],
            material.get("alphaMode", "OPAQUE"),
        )


config, src, dst = map(Path, sys.argv[1:])
p = json.loads(config.read_text())
assert p["walking_status"] == "pending"
west, east, back, bottom, head = [
    p[k] for k in ("west", "east", "back", "clear_bottom", "clear_head")
]
for path in (src / "textures").glob("*.png"):
    assert path.read_bytes() == (dst / "textures" / path.name).read_bytes()
for i in range(4):
    old, _, _ = read(src, i)
    new, t, _ = read(dst, i)
    print(
        i,
        "diff",
        sorted(
            k
            for k in old
            if old[k] != new.get(k) and not k.startswith(("Link", "Corridor"))
        ),
    )
    assert not any(
        k.startswith(("Link", "Corridor", "Gauge", "Study"))
        or k in {"SurveyClosure", "Trestle", "Passage", "Brace", "Headstock", "Plinth"}
        for k in t
    )
    g = json.loads((dst / f"probe/RJSM_Terminal_LOD{i}.gltf").read_text())
    assert g["samplers"] == [{"magFilter": 9729, "minFilter": 9987}]
    assert all(tex["sampler"] == 0 for tex in g["textures"])
    if i == 0:
        check_packing(dst, g)
    prim = [p for m in g["meshes"] for p in m["primitives"]]
    assert all("TANGENT" in p["attributes"] for p in prim)
    print(
        "counts",
        i,
        len(prim),
        sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for p in prim),
        sum(len(v) for v in t.values()),
    )
    for k, v in t.items():
        if k == "MSBaySeal":
            continue
        if k in {"Canopy", "ApronCanopy"}:
            assert v[:, :, 1].min() >= 14.9999 and v[:, :, 2].max() <= 3.9351
        sel = np.all(
            (
                v.max(1)
                > [
                    west + 0.0001,
                    back + 0.0001,
                    3.9351 if k in {"Canopy", "ApronCanopy"} else bottom + 0.0001,
                ]
            )
            & (v.min(1) < [east - 0.0001, 15.2099, head - 0.0001]),
            1,
        )
        if sel.any():
            print("INTERSECTION", i, k, v[sel].min((0, 1)), v[sel].max((0, 1)))
        assert not sel.any(), k
    allowed = set(
        [
            "AirReturn",
            "ApronBeam",
            "Brace",
            "Carpet",
            "Diffusers",
            "DoorJamb",
            "DoorReveal",
            "EastReturn",
            "Floor",
            "FloorSlab",
            "Foundation",
            "GatePartition",
            "HallMezzanine",
            "Headstock",
            "LobbyWall",
            "Plinth",
            "PortalEast",
            "PortalHeader",
            "PortalWest",
            "Recesses",
            "ReclaimRear",
            "RoomBulkhead",
            "Skirting",
            "StairLight",
            "TowerFloods",
            "TowerLamps",
            "Trestle",
            "Envelope",
            "Passage",
        ]
    )
    for k in old:
        if k not in allowed and not k.startswith(("Link", "Corridor")):
            assert old[k] == new[k], k
    assert metadata(src, i)[1] == metadata(dst, i)[1]
    if i == 3:
        continue
    assert "Baffle" in t
    assert np.allclose(t["Baffle"].min((0, 1)), [19.86, back - 0.12, 4.5])
    assert np.allclose(t["Baffle"].max((0, 1)), [east + 0.1, back, 7.4085])
    seal = t["MSBaySeal"].reshape(-1, 36, 3)
    print(
        "trim",
        [(v.min(0).round(4).tolist(), v.max(0).round(4).tolist()) for v in seal],
    )
    assert np.allclose(seal[2, :, 2].min(), p["trim_upper"])
    assert np.allclose(seal[3, :, 2].max(), p["trim_lower"])
    assert np.allclose(t["Liner"][:, :, 2].max(), bottom)
    for v in [15.12, 15.20]:
        mid = p["wall_x"] + (v - 15) * np.tan(np.radians(p["yaw_deg"]))
        assert (
            abs(seal[0, np.isclose(seal[0, :, 1], v), 0].max() - (mid - p["trim_half"]))
            < 0.00001
        )
        assert (
            abs(seal[1, np.isclose(seal[1, :, 1], v), 0].min() - (mid + p["trim_half"]))
            < 0.00001
        )
    for k in t:
        if not k.startswith(("MSBay", "Baffle", "Liner")):
            continue
        for box in t[k].reshape(-1, 36, 3):
            for name, v in t.items():
                if k == name:
                    continue
                sel = np.all(
                    (box.min(0) + 0.0001 < v.max(1)) & (box.max(0) - 0.0001 > v.min(1)),
                    1,
                )
                if sel.any():
                    raise AssertionError((dst, i, k, name))

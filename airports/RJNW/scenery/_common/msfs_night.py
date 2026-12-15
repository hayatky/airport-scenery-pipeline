"""RJNW night lighting applied only to packed MSFS textures and export UVs."""

# The beacon occupies only the bottom-left 23 x 23 pixels of the red trim.
# Copy full-resolution PBR patches above it for parts sharing exterior finishes.
# Source trim, square size, offset from top left of red, sRGB indirect light.
CAB = {
    "paint": (352, (0, 0), (105, 84, 61)),
    "metal": (96, (384, 0), (115, 91, 67)),
    "dark": (96, (384, 128), (90, 70, 51)),
    "seal": (96, (384, 256), (72, 56, 41)),
    "band": (96, (384, 384), (82, 64, 47)),
}


def patches(atlas):
    x, y, _, _ = atlas.cells["red"]
    for key, (size, (dx, dy), color) in CAB.items():
        u, _, _, v = atlas.cells[key]
        yield (u, v - size, u + size, v), (x + dx, y + dy), color


def cab_uv(objects):
    """Translate the interior charts without resizing or touching the blend."""
    from airports.RJNW.scenery.tower.build import ATLAS

    atlas = ATLAS["Opaque"]
    for obj in objects:
        if not obj.name.startswith(
            (
                "RJNW_Tower_Ceiling_",
                "RJNW_Tower_Console_",
                "RJNW_Tower_Controls_",
                "RJNW_Tower_Seats_",
            )
        ):
            continue
        for loop in obj.data.uv_layers.active.data:
            u, v = loop.uv
            x, y = u * atlas.size, (1 - v) * atlas.size
            for (a, b, r, d), (tx, ty), _ in patches(atlas):
                if a < x < r and b < y < d:
                    loop.uv = (u + (tx - a) / atlas.size, v - (ty - b) / atlas.size)
                    break
            else:
                raise ValueError(f"Cab UV outside reserved patch: {obj.name}")


def prepare(folder, asset, prefix, atlas):
    """Run once immediately after pack_textures, before Asobo loads the PNGs."""
    import json

    from PIL import Image

    path = folder / f"{prefix}_EMIS.png"
    if asset == "RJNW_Tower" and "red" in atlas.cells:
        for channel in ("ALBD", "COMP", "NORM"):
            file = folder / f"{prefix}_{channel}.png"
            with Image.open(file) as im:
                for src, dest, _ in patches(atlas):
                    im.paste(im.crop(src), dest)
                im.save(file)
        with Image.open(path) as im:
            im.paste((114, 3, 1), atlas.cells["red"])
            for (a, b, r, d), (x, y), color in patches(atlas):
                im.paste(color, (x, y, x + r - a, y + d - b))
            im.save(path)
        # Old packs would map ceilings and desks onto the red beacon.
        metadata = folder.parent / f"{prefix}.json"
        meta = json.loads(metadata.read_text(encoding="utf-8"))
        meta["msfs_cab_patches"] = True
        metadata.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        return
    if asset == "RJNW_Terminal":
        gains = {
            "floor": 1.25,
            "granite": 1.65,
            "blinds": 1.85,
            "windows": 1.55,
            "bronze": 1.25,
            "pillar": 1.18,
            "ceiling": 1.12,
        }
        # Threshold slabs, canopy piers and door frames have no baked light.
        fills = {"concrete": (49, 38, 27), "frame": (26, 21, 16)}
    elif asset in {"RJNW_Cargo", "RJNW_Power", "RJNW_Rescue"}:
        gains = {"glow": 1.22, "window": 1.45, "shutter": 1.32, "floor": 1.18}
        fills = {}
    elif asset == "RJNW_Hangar":
        gains = {}
        fills = {"glass": (74, 63, 49)}
    else:
        return
    if not atlas.cells.keys() & (gains.keys() | fills.keys()):
        return
    with Image.open(path) as im:
        for key, rect in atlas.cells.items():
            if key in gains:
                lut = [min(228, round(i * gains[key])) for i in range(256)]
                im.paste(im.crop(rect).point(lut * 3), rect)
            if key in fills:
                im.paste(fills[key], rect)
        im.save(path)

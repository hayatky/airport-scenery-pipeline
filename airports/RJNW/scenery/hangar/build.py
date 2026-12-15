"""Japan Aviation Academy apron, local +Y towards the training block."""

from airports.RJNW.scenery._common import coords, pbr
from airports.RJNW.scenery._common.atlas import trims

ORIGIN = "RJNW_JAA_Hangar_2"
ATLAS = trims()
ATLAS.cells["stone"] = (1365, 0, 2048, 424)
ATLAS.cell("sign", (1365, 424, 2048, 512), stretch=True)
SAMPLES = 5
SIGN = "日本航空学園"


def align_panels(parts):
    # Cap density on short faces. Long runs still fit inside the padded trim.
    for part in parts.values():
        for i, (indices, key) in enumerate(zip(part.faces, part.keys, strict=True)):
            if key not in {"roof", "wall"}:
                continue
            pts = [part.points[j] for j in indices]
            a, b, c = pts[:3]
            normal = (b - a).cross(c - a).normalized()
            if abs(normal.z) > 0.95:
                chart = {j: (v.x, v.y) for j, v in zip(indices, pts, strict=True)}
            elif abs(normal.z) < 0.01:
                chart = {
                    j: (-normal.y * v.x + normal.x * v.y, v.z)
                    for j, v in zip(indices, pts, strict=True)
                }
            else:
                continue
            u, v = zip(*chart.values(), strict=True)
            chart[-1] = (min(u) + 60, min(v))
            part.charts[i] = chart


def generate(folder, prefix, atlas):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    from airports.RJNW.scenery._common.fonts import font_path

    font = ImageFont.truetype(
        str(font_path()),
        60,
    )

    pbr.generate(
        folder,
        prefix,
        atlas,
        seed=123,
        finishes={
            "sign": "paint",
            "wall": "paint",
            "stone": "paint",
            "tile": "paint",
            "wood": "paint",
        },
    )
    for role in ("BaseColor", "Normal", "Emissive", "Roughness", "AO"):
        path = folder / f"{prefix}_{role}.png"
        im = Image.open(path)
        for key, offset in {
            "stone": (-175, -77, -6),
            "tile": (-185, -169, -146),
            "wood": (-167, -151, -123),
            "roof": (85, 71, 65),
            "wall": (16, 17, 21),
            "paint": (-5, 2, 14),
            "band": (-27, -54, -57),
        }.items():
            rect = atlas.cells[key]
            a = np.asarray(im.crop(rect)).astype(float)
            y, x = np.indices(a.shape[:2])
            if role == "BaseColor":
                a[:, :, :3] += offset
                if key == "wall":
                    height = np.maximum(0, y.max() - atlas.pad - y)
                    runoff = (0.5 + 0.5 * np.sin(x * 0.43 + np.sin(x * 0.08))) ** 6
                    dirt = 26 * np.exp(-height / 4) + 14 * runoff * np.exp(-height / 18)
                    a[:, :, :3] -= dirt[..., None] * [0.87, 0.97, 1.1]
            if key == "wall":
                phase = 2 * np.pi * x / 4.8
                flute = (1 + np.cos(phase)) / 2
                joint = np.exp(-((x % 24 - 12) ** 2) / 1.1)
                if role == "Normal":
                    slope = 0.36 * np.sin(phase) + 0.42 * np.gradient(joint, axis=1)
                    n = np.stack([slope, np.zeros_like(x), np.ones_like(x)], -1)
                    a = 127.5 + 127.5 * n / np.linalg.norm(n, axis=-1, keepdims=True)
                elif role == "BaseColor":
                    a[:, :, :3] -= (7 * flute + 20 * joint)[..., None]
                elif role == "AO":
                    a -= 48 * joint + 9 * flute
                elif role == "Roughness":
                    a += 14 * flute
            if key == "paint":
                # Thin pressed steel flutes, perimeter gasket and runoff at the foot.
                flute = np.cos(x * 0.32) ** 6
                seam = np.exp(-(((x - 13) / 3) ** 2)) + np.exp(
                    -(((x - x.max() + 13) / 3) ** 2)
                )
                if role == "Normal":
                    a[:, :, 0] += 27 * np.sin(x * 0.32) * np.cos(
                        x * 0.32
                    ) ** 5 + 44 * np.gradient(seam, axis=1)
                elif role == "BaseColor":
                    a[:, :, :3] -= (4 * flute + 33 * seam + 15 * (y / y.max()) ** 11)[
                        ..., None
                    ]
                elif role == "Roughness":
                    a += 12 * flute
            if role == "Emissive":
                if key in {"paint", "wall"}:
                    if key == "paint":
                        wash = np.exp(
                            -(((x / x.max() - 0.5) / 0.43) ** 2)
                            - ((y / y.max() - 0.14) / 0.52) ** 2
                        )
                    else:
                        # Wall UV charts span 60 metres across the trim.
                        u = 60 * (x - atlas.pad) / (x.max() - 2 * atlas.pad)
                        z = 60 * (y.max() - atlas.pad - y) / (x.max() - 2 * atlas.pad)
                        wash = np.exp(
                            -(((u % 9 - 4.5) / 3) ** 2) - ((z - 6) / 3.8) ** 2
                        )
                    a[:] = (0.14 + wash[..., None]) * [49, 39, 28]
                if key == "wood":
                    a[:] = (
                        np.array([224, 174, 105]) * (1 - 0.39 * y / y.max())[..., None]
                    )
                if key == "tile":
                    a[:] = (22, 29, 37)
                if key == "stone":
                    a[:] = (34, 58, 83)
            im.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), rect[:2])
        if role == "BaseColor":
            left, top, right, bottom = atlas.cells["sign"]
            draw = ImageDraw.Draw(im)
            for i, glyph in enumerate(SIGN):
                draw.text(
                    (
                        left
                        + atlas.pad
                        + (i + 0.5) * (right - left - 2 * atlas.pad) / 6,
                        (top + bottom) / 2,
                    ),
                    glyph,
                    font=font,
                    anchor="mm",
                    fill=(51, 143, 200, 255),
                )
        im.save(path)


def windows(p, lod, name, x, y, z, w, count, side):
    pitch = w / count
    if lod >= 2:
        p[name + "Ribbon"].box(x, y + side * 0.06, z, w, 0.15, 1.65, "band")
        return
    for j in range(count):
        u = x - w / 2 + pitch * (j + 0.5)
        width = pitch - 0.68
        p[name + "Rooms"].box(
            u,
            y + side * 0.086,
            z,
            width,
            0.19,
            1.65,
            "wood" if (j + round(z)) % 4 else "tile",
        )
        p["Glass"].box(
            u, y + side * 0.22, z + 0.036, width - 0.055, 0.032, 1.56, "glass"
        )
        p[name + "Sills"].box(
            u, y + side * 0.16, z - 0.1, width + 0.22, 0.44, 0.11, "metal"
        )
        p[name + "Hoods"].box(
            u, y + side * 0.18, z + 1.64, width + 0.21, 0.46, 0.12, "wall"
        )
        if not lod:
            for i in range(5):
                p[name + "Mullions"].box(
                    u + width * (i / 4 - 0.5),
                    y + side * 0.25,
                    z,
                    0.074,
                    0.11,
                    1.67,
                    "paint",
                )
            p[name + "Transom"].box(
                u, y + side * 0.263, z + 1.21, width, 0.09, 0.062, "paint"
            )


def doors(p, lod, name, x, y, w, h, main):
    # Backing is set behind the front plane of the cladding and the stepped lintel.
    top = h - 2.22 if main else h - 0.95
    clear = 6.38 if main else h * 0.63
    slot = 5.25 if main else 0
    p[name + "Reveal"].box(x, y + (1.43 if main else 0.62), 0.08, w, 0.17, top, "band")
    p[name + "Header"].box(x, y + 0.18, top, w, 0.63, h - top, "wall")
    for s in (-1, 1):
        p[name + "Lintels"].box(
            x + s * (w + slot) / 4,
            y + 0.16,
            clear,
            (w - slot) / 2,
            0.65,
            top - clear + 0.02,
            "wall",
        )
        p[name + "Jambs"].box(
            x + s * (w / 2 - 0.23), y + 0.16, 0.05, 0.47, 0.72, clear, "wall"
        )
    if main:
        p["TailGate"].box(
            x, y + 1.19, clear - 0.12, slot - 0.36, 0.14, top - clear - 0.13, "paint"
        )
        for s in (-1, 1):
            p["TailGuides"].box(
                x + s * (slot / 2 - 0.066),
                y + 0.16,
                clear,
                0.13,
                0.59,
                top - clear,
                "metal",
            )
        p["SlotShadow"].box(x, y + 0.5, top - 0.19, slot, 1.45, 0.19, "band")
        for s in (-1, 1):
            p["SlotReturn"].box(
                x + s * (slot / 2 - 0.09),
                y + 0.72,
                clear,
                0.17,
                1.1,
                top - clear,
                "metal",
            )
        if lod:
            p["Academy"].box(
                x, y - 0.164, h - 2.12, 18.36, 0.08, 1.9, "wall", front="sign"
            )
    if lod == 2:
        p[name + "Doors"].box(x, y + 0.36, 0.13, w - 1.1, 0.18, clear - 0.27, "paint")
        return
    n = 8
    pitch = (w - 1) / n
    for j in range(n):
        u = x + (j - (n - 1) / 2) * pitch
        v = y + 0.32 + 0.093 * (j % 2)
        p[name + "Doors"].box(u, v, 0.165, pitch - 0.11, 0.15, clear - 0.26, "paint")
        p[name + "Track"].box(u, v - 0.081, 0.19, pitch - 0.05, 0.063, 0.143, "metal")
        if not lod:
            p[name + "Seals"].box(
                u - pitch / 2 + 0.048,
                v - 0.08,
                0.18,
                0.085,
                0.061,
                clear - 0.27,
                "metal",
            )
            p[name + "Grips"].box(
                u - pitch / 2 + 0.23, v - 0.14, 1.14, 0.055, 0.125, 0.49, "metal"
            )
    for s in (-1, 1):
        p[name + "Light"].box(
            x + s * (w / 2 - 2), y - 0.32, h - 1.27, 0.6, 0.47, 0.24, "metal"
        )
        p[name + "Glow"].box(
            x + s * (w / 2 - 2), y - 0.32, h - 1.31, 0.5, 0.38, 0.05, "lamp"
        )
        u = x + s * (w / 2 - 2)
        p[name + "Brackets"].box(u, y - 0.42, h - 1.23, 0.16, 0.74, 0.19, "band")
        p[name + "Flood"].box(u, y - 0.81, h - 1.45, 0.95, 0.32, 0.52, "band")
        p[name + "Lens"].box(u, y - 0.975, h - 1.4, 0.84, 0.055, 0.37, "lamp")
    if main and not lod:
        for i, glyph in enumerate(SIGN):
            p["Academy"].extrude_text(
                glyph,
                x + (i - 2.5) * 3.06,
                y - 0.19,
                h - 1.21,
                1.52,
                1.51,
                0.13,
                "stone",
                resolution=2,
            )


def plant(p, lod, name, x, y, z):
    p[name + "Plant"].box(x, y, z, 2.5, 1.87, 1.26, "metal")
    p[name + "Louvers"].box(x, y - 0.95, z + 0.19, 2.16, 0.11, 0.88, "louver")
    if lod == 0:
        for s in (-1, 1):
            p[name + "Fans"].drum(x + s * 0.58, y, z + 1.24, 0.49, 0.12, "band", 16)
            for j in range(-3, 4):
                p[name + "Grates"].box(
                    x + s * 0.58 + j * 0.11, y, z + 1.36, 0.041, 0.72, 0.03, "metal"
                )


def block(p, lod, key, name, h, door_width=0):
    feature = "RJNW_JAA_" + key
    data = coords.FEATURES[feature]
    x, y = coords.inverse(feature, ORIGIN)
    w, d = data["width_m"], data["depth_m"]
    front, back = y - d / 2, y + d / 2
    north = key == "North"
    main = feature == ORIGIN
    if lod == 3:
        p[name].box(x, y, -0.8, w, d, h + 0.8)
        p[name + "Roof"].box(x, y, h - 0.02, w + 0.22, d + 0.24, 0.47, "roof")
        if door_width:
            p[name + "Doors"].box(
                x, front, 0.14, door_width, 0.2, 6.38 if main else h * 0.63, "paint"
            )
        if north or not door_width:
            p[name + "Ribbon"].box(x, front, 1, w - 0.8, 0.26, 1.8, "band")
        return
    p[name + "Skirt"].box(x, y, -0.8, w + 0.05, d + 0.09, 0.93, "concrete")
    setback = 1.55 if main else 0.69 if door_width else 0
    p[name].box(x, y + setback / 2, 0.1, w, d - setback, h - 0.12)
    if door_width:
        for s in (-1, 1):
            p[name + "Wings"].box(
                x + s * (w + door_width) / 4,
                front + setback / 2,
                0.12,
                (w - door_width) / 2,
                setback + 0.05,
                h - 0.13,
            )
        doors(p, lod, name, x, front, door_width, h, main)
    else:
        if north:
            for s in (-1, 1):
                windows(
                    p, lod, name, x + s * (w / 4 + 1.2), front, 1.08, w / 2 - 4.2, 6, -1
                )
        else:
            windows(p, lod, name, x - 5.05, front, 1.08, 15.45, 3, -1)
        if north:
            windows(p, lod, name, x, front, 5.17, w - 2, 13, -1)
    if not door_width or name == "East":
        windows(p, lod, name, x, back, 1.13, w - 8, round((w - 8) / 6.45), 1)
        if north:
            windows(p, lod, name, x, back, 5.2, w - 2, 13, 1)
    else:
        windows(p, lod, name, x, back, 3.56, w - 2, round(w / 6), 1)
    rise = 0.13 if north else 0.84
    for s in (-1, 1):
        p[name + "Roof"].beam(
            (x, y + s * (d / 2 + 0.12), h + 0.13),
            (x, y, h + 0.13 + rise),
            w + 0.12,
            "roof",
            0.22,
        )
        p[name + "Gutter"].box(
            x, y + s * (d / 2 + 0.14), h - 0.14, w + 0.22, 0.36, 0.43, "wall"
        )
        if lod < 2:
            for t in (-1, 1):
                p[name + "Leader"].drum(
                    x + t * (w / 2 - 0.31),
                    y + s * (d / 2 + 0.11),
                    0.12,
                    0.097,
                    h - 0.19,
                    "metal",
                    8,
                )
            if not lod:
                n = round(w / 1.25)
                for i in range(n):
                    u = x + w * ((i + 0.5) / n - 0.5)
                    p[name + "Ribs"].beam(
                        (u, y + s * (d / 2 + 0.1), h + 0.26),
                        (u, y, h + 0.26 + rise),
                        0.04,
                        "paint",
                        0.05,
                    )
        # Close the gable ends along the width.
        p[name + "Gable"].loft(
            [
                [
                    (x + s * (w / 2 - t), v, z)
                    for v, z in [
                        (front, h - 0.05),
                        (back, h - 0.05),
                        (y, h + rise + 0.08),
                    ]
                ]
                for t in (0, 0.16)
            ]
        )
    p[name + "Ridge"].box(x, y, h + rise + 0.24, w + 0.18, 0.36, 0.12, "metal")
    if lod == 2:
        return
    for s in (-1, 1):
        u = x + s * (w / 2 - 2.17)
        p[name + "Exit"].box(u, back + 0.08, 0.13, 1.43, 0.24, 2.4, "metal")
        p[name + "ExitPane"].box(u, back + 0.23, 1.26, 0.89, 0.07, 0.87, "band")
        p[name + "Porch"].box(u, back + 0.54, 2.69, 2.47, 1.31, 0.21, "paint")
        p[name + "PorchLamp"].box(u, back + 0.59, 2.59, 1.03, 0.15, 0.12, "lamp")
        if north or name == "East":
            for i in range(3):
                plant(
                    p,
                    lod,
                    name,
                    x + s * (w * 0.32 + i * 2.94),
                    y + d * 0.23,
                    h + rise * 0.47,
                )
    if main:
        for s in (-1, 1):
            u = x + s * (w / 2 - 1.64)
            p["ServiceDoors"].box(u, front - 0.08, 0.14, 1.27, 0.19, 2.37, "paint")
            p["Vision"].box(u, front - 0.2, 1.25, 0.71, 0.076, 0.81, "band")
            p["DoorDrip"].box(u, front - 0.24, 2.52, 1.54, 0.52, 0.09, "metal")
            if not lod:
                p["Handles"].box(
                    u + 0.46, front - 0.21, 1.04, 0.052, 0.12, 0.35, "metal"
                )
                for i in range(4):
                    p["GuideBolts"].box(
                        x + s * 2.52, front - 0.16, 6.77 + i, 0.16, 0.14, 0.21, "metal"
                    )
    if name == "Shop":
        p["ShopOverheadDoor"].box(x + 8.3, front - 0.37, 0.14, 8.8, 0.81, 4.8, "wall")
        p["ShopShutter"].box(x + 8.3, front - 0.81, 0.18, 8.36, 0.12, 4.43, "paint")
        for i in range(8):
            p["ShopVision"].box(
                x + 4.8 + i, front - 0.89, 1.57, 0.68, 0.05, 0.36, "band"
            )
        p["ShopPorch"].box(x + 8.3, front - 0.83, 4.91, 9.1, 1.78, 0.18, "metal")
    if name == "East":
        for s in (-1, 1):
            u = x + s * 36.5
            windows(p, lod, name, u, front - 0.02, 1.08, 8.45, 2, -1)
            for i in range(4):
                p["EastIntake"].box(
                    u + (i - 1.5) * 1.92, front - 0.08, 6.32, 1.71, 0.23, 1.6, "louver"
                )
        p["HeadHouse"].box(x, y, h + 0.24, 13, 12, 3.37)
        p["HeadRoof"].box(x, y, h + 3.59, 13.42, 12.45, 0.29, "roof")
        p["HeadVent"].box(x, y - 6.04, h + 1.5, 6, 0.15, 1.18, "louver")
    if north:
        p["SchoolLobby"].box(x - w / 2 - 0.1, y, 0.13, 0.28, 6.35, 2.89, "wood")
        p["Glass"].box(x - w / 2 - 0.27, y, 0.17, 0.05, 6.18, 2.75, "glass")
        for i in range(-2, 3):
            p["LobbyFrame"].box(
                x - w / 2 - 0.32, y + i * 1.55, 0.13, 0.1, 0.093, 2.84, "metal"
            )
        p["LobbyLight"].box(x - w / 2 - 3.1, y, 2.98, 0.21, 4.71, 0.15, "lamp")
        p["Entrance"].box(x - w / 2 - 3.5, y, 3.1, 7.24, 7.11, 0.37, "metal")
        for s in (-1, 1):
            p["EntrancePosts"].box(
                x - w / 2 - 6.6, y + s * 3, -0.8, 0.24, 0.24, 4, "paint"
            )


def draw(parts, lod):
    block(parts, lod, "Hangar_1", "West", 8.6, 41)
    block(parts, lod, "Hangar_2", "Main", 12.45, 38)
    block(parts, lod, "Hangar_3", "Shop", 7.55)
    block(parts, lod, "Hangar_4", "East", 10.35, 62)
    block(parts, lod, "North", "School", 9.6)
    if lod < 3:
        parts["Link"].box(24.2, 0, -0.8, 3, 30.9, 7.87, "wall")
        parts["LinkRoof"].box(24.2, 0, 7.04, 3.04, 31.3, 0.24, "roof")
        parts["Bridge"].box(18, 24, -0.8, 4.03, 16.5, 4.42, "wall")
        if lod < 2:
            for side in (-1, 1):
                parts["BridgeWindows"].box(
                    18 + side * 2.04, 24, 1.25, 0.15, 14.74, 1.58, "wood"
                )
                parts["Glass"].box(
                    18 + side * 2.14, 24, 1.29, 0.042, 14.63, 1.48, "glass"
                )
                for i in range(10):
                    parts["BridgeFrame"].box(
                        18 + side * 2.17,
                        16.7 + i * 1.62,
                        1.21,
                        0.12,
                        0.087,
                        1.64,
                        "paint",
                    )
        parts["BridgeCap"].box(18, 24, 3.59, 4.48, 16.65, 0.24, "roof")

    align_panels(parts)


def edit_test(objects):
    for v in objects["ShopMullions"].data.vertices:
        v.co.z *= 1.023
    for v in objects["HeadVent"].data.vertices:
        v.co.x += 0.5
    return "ShopMullions", "HeadVent"

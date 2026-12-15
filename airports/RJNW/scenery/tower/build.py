"""Noto CAB complex. Distances in metres, apron at -Y."""

from math import cos, sin, tau

from airports.RJNW.scenery._common import coords, pbr
from airports.RJNW.scenery._common.atlas import Atlas

X, Y = coords.inverse("RJNW_Tower", "RJNW_Annex")
DX, DY = -20.1, 2.2
REVIEW_WIDTH = 1120
SAMPLES = 6
ROLES = {"Distant": "Lod3"}
EDIT_CELL = ("Opaque", "band")


class TowerAtlas(Atlas):
    """Limit density on short trims and preserve the aspect of projected faces."""

    def project(self, key, us, vs):
        uv = super().project(key, us, vs)
        if key in self.stretch or key == "dome":
            return uv
        u0, v0 = min(u for u, v in uv), min(v for u, v in uv)
        density = (max(u for u, v in uv) - u0) * self.size / (max(us) - min(us))
        scale = min(
            1,
            (48 if key in {"pane", "window", "unlit", "stairs", "door"} else 28)
            / density,
        )
        return [(u0 + (u - u0) * scale, v0 + (v - v0) * scale) for u, v in uv]


ATLAS = {
    "Opaque": TowerAtlas(),
    "Glass": TowerAtlas(512, 8).band("pane", 0, 512, stretch=False),
    "Lod3": Atlas(512, 5)
    .band("facade", 0, 96)
    .cell("end", (0, 96, 178, 192), stretch=True)
    .cell("stairs", (178, 96, 240, 220), stretch=True)
    .cell("cab", (240, 96, 320, 220))
    .cell("dome", (320, 96, 512, 288))
    .band("paint", 288, 368, stretch=False)
    .band("dark", 368, 424, stretch=False)
    .band("roof", 424, 512, stretch=False),
}
for i, key in enumerate(
    (
        "wall",
        "concrete",
        "roof",
        "metal",
        "paint",
        "louver",
        "band",
        "dark",
        "window",
        "unlit",
        "lamp",
        "red",
        "display",
        "dome",
        "seal",
        "door",
    )
):
    y, x = divmod(i, 4)
    keys = {
        "display": ("afis", "radar", "weather"),
        "door": ("stairs", "door"),
        "concrete": ("concrete", "plinth"),
    }.get(key, (key,))
    for j, name in enumerate(keys):
        ATLAS["Opaque"].cell(
            name,
            (
                512 * x,
                512 * y + 512 * j // len(keys),
                512 * x + 512,
                512 * y + 512 * (j + 1) // len(keys),
            ),
            stretch=key == "display",
        )


def generate(folder, prefix, atlas):
    import numpy as np
    from PIL import Image, ImageDraw

    pbr.generate(
        folder,
        prefix,
        atlas,
        finishes={k: "paint" for k in atlas.cells if k not in pbr.FINISHES},
    )
    files = {
        k: folder / f"{prefix}_{k}.png"
        for k in ("BaseColor", "Emissive", "Normal", "Roughness", "Metallic", "AO")
    }
    maps = {k: Image.open(f).copy() for k, f in files.items()}
    colors = {
        "window": (40, 65, 78),
        "unlit": (37, 56, 68),
        "dark": (38, 48, 57),
        "seal": (22, 29, 33),
        "band": (55, 67, 75),
        "pane": (49, 68, 76),
        "cab": (32, 49, 58),
        "stairs": (34, 54, 65),
        "plinth": (183, 183, 174),
        "red": (216, 18, 8),
        "dome": (234, 239, 242),
        "door": (59, 82, 91),
    }
    for key, rect in atlas.cells.items():
        left, t, r, b = rect
        h, w = b - t, r - left
        y, x = np.mgrid[:h, :w]
        base = np.array(maps["BaseColor"].crop(rect)).astype(float)
        emit = np.zeros((h, w, 3))
        if key in {"wall", "band"}:
            # The office cladding starts at the lower UV margin, 28 px/m.
            u, z = (x - atlas.pad) / 28, (h - atlas.pad - y) / 28
            pitch = 50.9 / 18
            wash = np.exp(-(((u % pitch - pitch / 2) / 1.15) ** 2) - (z / 1.15) ** 2)
            if key == "band":
                wash = np.exp(-(((u - 3.55) / 2.6) ** 2) - ((z - 1.6) / 1.25) ** 2)
            emit = (0.18 + wash[..., None]) * [48, 37, 26]
        if key in colors:
            base[:, :, :3] = colors[key] + (base[:, :, :1] - 226) * 0.5
        if key == "wall":
            joint = np.maximum(0, 1 - abs((y + 20) % 40 - 20) / 3)
            base[:, :, :3] += np.array([13, 18, 30]) - joint[..., None] * 25
            normal = np.array(maps["Normal"].crop(rect))
            normal[:, :, 1] = np.clip(
                normal[:, :, 1].astype(float) - 90 * np.gradient(joint, axis=0), 0, 255
            )
            maps["Normal"].paste(Image.fromarray(normal), rect)
        if key == "roof" and atlas.size == 512:
            base[:, :, :3] = [120, 136, 143]
            maps["Normal"].paste((128, 128, 255), rect)
        elif key == "roof":
            # Damp standing seams with transverse sheet laps.
            lap = np.maximum(0, 1 - abs((y + 64) % 128 - 64) / 2)
            base[:, :, :3] += (6 - 24 * lap)[..., None]
        if key == "concrete":
            base[:, :, :3] += [38, 45, 51]
        if key == "plinth":
            # 28 pixels per metre, ground line 0.8 m above the skirt.
            z = (h - atlas.pad - y) / 28 - 0.8
            dirt = np.exp(-np.maximum(z, 0) * 10) * (
                0.83 + 0.12 * np.sin(x / 5) + 0.05 * np.sin(x)
            )
            base[:, :, :3] -= dirt[..., None] * [32, 34, 37]
            ao = Image.fromarray((255 - 34 * dirt).astype("uint8"))
            maps["AO"].paste(ao, rect)
        if key == "stairs":
            level = (
                (h - atlas.pad - y) / (h - 2 * atlas.pad) * 11.4
                if atlas.size == 512
                else (h - atlas.pad - y) / min(48, (h - 2 * atlas.pad) / 11.27)
            ) - 0.8
            light = 0.42 + 0.49 * ((level % 3.87) / 3.87)
            light[level % 3.87 < 0.23] *= 0.26
            emit[:] = light[..., None] * [128, 98, 65]
            maps["Roughness"].paste(54, rect)
        if key in ("window", "unlit", "door", "pane"):
            base[:, :, :3] += ((0.5 - y / h) * 28)[..., None]
            maps["Roughness"].paste(43, rect)
            if key == "pane":
                base[:, :, 3] = 113
            else:
                blind = (h - atlas.pad - y > 65) & ((h - y) % 6 < 2)
                base[blind, :3] += 23
                if key != "unlit":
                    emit[:] = np.array([105, 84, 57]) * (0.52 + 0.48 * y / h)[..., None]
                    emit[blind] *= 0.25
        if key in {"facade", "end"}:
            z = (h - atlas.pad - y) / (h - 2 * atlas.pad) * 8.63 - 0.8
            bay = (x - atlas.pad) / (w - 2 * atlas.pad) * (9 if key == "facade" else 3)
            base[:, :, :3] = [217, 219, 221]
            for floor, sill in enumerate((1.17, 4.66)):
                pane = (
                    (z >= sill) & (z < sill + 1.86) & (abs(bay - np.round(bay)) > 0.026)
                )
                base[pane, :3] = [32, 55, 68]
                base[pane & (abs(4 * bay - np.round(4 * bay)) < 0.025), :3] = [
                    92,
                    106,
                    116,
                ]
                emit[pane & ((np.floor(bay) + floor - 1) % 3 != 0)] = [97, 77, 52]
        if key == "cab":
            maps["Roughness"].paste(50, rect)
        if key == "red":
            emit[:] = [255, 12, 3]
        if key in {"afis", "radar", "weather"}:
            base[:, :, :3] = [9, 19, 25]
            screen = Image.new("RGB", (w, h), (17, 35, 42))
            draw = ImageDraw.Draw(screen)
            cyan, green, amber = (89, 166, 187), (92, 182, 138), (212, 153, 70)
            draw.rectangle((18, 16, 493, 36), fill=(40, 75, 88))
            draw.text(
                (28, 20),
                {
                    "afis": "AFIS    FLIGHT STRIPS",
                    "weather": "METAR   RJNW   WIND / QNH",
                    "radar": "TRK    020 NM",
                }[key],
                fill=cyan,
            )
            if key == "afis":
                for j in range(5):
                    t0 = 41 + 23 * j
                    draw.rectangle(
                        (20, t0, 490, t0 + 18),
                        fill=(28, 57, 69) if j % 2 else (35, 68, 77),
                    )
                    draw.text(
                        (38, t0 + 3),
                        f"JA{214 + j * 32}    {13 + j:02}45Z     RWY 25      {240 + j * 5} / 08     {'ARR' if j % 2 else 'DEP'}",
                        fill=amber if j == 2 else cyan,
                    )
            elif key == "weather":
                for j in range(6):
                    draw.line((20, 45 + j * 20, 325, 45 + j * 20), fill=(41, 66, 74))
                for j, color in enumerate((green, amber, cyan)):
                    draw.line(
                        [
                            (
                                22 + i * 5,
                                64 + j * 31 + 9 * sin(i / 6 + j) + 4 * sin(i * 1.8),
                            )
                            for i in range(61)
                        ],
                        fill=color,
                        width=2,
                    )
                for j, label in enumerate(
                    ("250 / 08 KT", "VIS  10 KM", "QNH 1015", "TEMP  14 C")
                ):
                    draw.text((355, 48 + 26 * j), label, fill=cyan)
            else:
                draw.line(
                    [
                        (22, 139),
                        (91, 94),
                        (143, 111),
                        (185, 55),
                        (247, 74),
                        (306, 53),
                        (378, 91),
                        (475, 67),
                    ],
                    fill=(48, 94, 101),
                    width=2,
                )
                draw.line((96, 149, 400, 44), fill=(80, 108, 118))
                for j, (u, v) in enumerate(
                    ((94, 78), (211, 108), (326, 78), (399, 127))
                ):
                    draw.line(
                        (u - 16, v + 6, u, v, u + 12, v - 12), fill=green, width=2
                    )
                    draw.text(
                        (u + 14, v - 18), f"{301 + j * 41}  {25 + j * 5:03}", fill=green
                    )
            emit = np.asarray(screen)
        if key == "lamp":
            emit[:] = [175, 134, 87]
        if key in ("band", "dark"):
            maps["Metallic"].paste(130, rect)
            maps["Roughness"].paste(93, rect)
        maps["BaseColor"].paste(
            Image.fromarray(base.clip(0, 255).astype("uint8")), rect
        )
        maps["Emissive"].paste(Image.fromarray(emit.astype("uint8")), rect)
    for k, im in maps.items():
        im.save(files[k])


def ring(z, r, n=16, x=X, y=Y):
    return [
        (x + r * sin((i - 0.5) * tau / n), y - r * cos((i - 0.5) * tau / n), z)
        for i in range(n)
    ]


def shell(part, key, *profiles, n=16):
    part.loft([ring(z, r, n) for z, r in profiles], key)


def rail(part, points, height=1.03, double=True):
    for a, b in zip(points, points[1:] + points[:1], strict=True):
        x, y, z = a
        part.beam(a, (x, y, z + height), 0.055)
        for dz in (height, 0.48) if double else (height,):
            part.beam((x, y, z + dz), (b[0], b[1], z + dz), 0.055)


def office(p, lod):
    segments = 3
    for i in range(segments):
        length = 50.9 / segments
        x = (i - (segments - 1) / 2) * length
        p["Foundation"].box(x, 0, coords.SKIRT, length, 17.1, 1.13, "plinth")
    p["Office"].box(0, 0, 0.33, 50.3, 16.52, 7.35, "paint")
    for z, h in ((0.31, 0.87), (3.02, 1.65), (6.51, 1.29)):
        for i in range(segments):
            p["Cladding"].box(
                (i - (segments - 1) / 2) * length, 0, z, length, 17.1, h, "wall"
            )
        if lod < 2:
            p["Drips"].box(0, 0, z + 0.03, 50.96, 17.16, 0.06, "metal")
    for i in range(3):
        p["Roof"].box((i - 1) * 16.8, 0, 7.79, 16.8, 16.63, 0.075, "roof")
    for side in (-1, 1):
        for z in (1.17, 4.66):
            for end in (False, True):
                length = 16.54 if end else 50.34
                count = 3 if end else 9
                width = length / count

                def panel(obj, u, v, b, w, d, h, key, side=side, end=end):
                    if end:
                        p[obj].box(side * (25.15 + v), u, b, d, w, h, key)
                    else:
                        p[obj].box(u, side * (8.26 + v), b, w, d, h, key)

                for i in range(count):
                    # Count bays from the viewer's left, as on the LOD3 facade.
                    bay = i if (side == 1) == end else count - 1 - i
                    key = "unlit" if (bay - 1 + (z > 3)) % 3 == 0 else "window"
                    u = (i + 0.5) * width - length / 2
                    if lod == 2:
                        # A closed wedge hides its back inside the wall. The
                        # exposed paint between adjacent panes forms the piers.
                        half = (width - 0.29) / 2
                        profile = ((u - half, 0.04), (u + half, 0.04), (u, -0.14))
                        p["Ribbon"].loft(
                            [
                                [
                                    (side * (25.15 + d), v, t)
                                    if end
                                    else (v, side * (8.26 + d), t)
                                    for v, d in profile
                                ]
                                for t in (z, z + 1.86)
                            ],
                            key,
                        )
                    else:
                        panel("Ribbon", u, 0.045, z, width - 0.008, 0.12, 1.86, key)
                if lod < 2:
                    for i in range(count * (4 if lod == 0 else 1) + 1):
                        major = lod == 1 or i % 4 == 0
                        panel(
                            "Piers" if major else "Mullions",
                            i * width / (4 if lod == 0 else 1) - length / 2,
                            0.13,
                            z,
                            0.29 if major else 0.063,
                            0.27 if major else 0.098,
                            1.9,
                            "paint" if major else "metal",
                        )
                    panel("Sills", 0, 0.16, z, length, 0.28, 0.09, "metal")
                    if not lod:
                        panel(
                            "Transoms", 0, 0.12, z + 1.42, length, 0.08, 0.056, "metal"
                        )
    p["Entry"].box(8, -8.61, -0.1, 5.3, 0.27, 3.11, "door")
    p["Canopy"].box(8, -9.85, 3, 7.1, 3.25, 0.24, "band")
    for x in (5.1, 10.9):
        p["Columns"].box(x, -11.15, -0.8, 0.19, 0.19, 3.8, "metal")
    for x in (-23, -17, 12, 20):
        p["Balconies"].box(x, -8.97, 4.09, 3.38, 1.35, 0.15, "metal")
        p["Balconies"].box(x, -9.57, 4.22, 3.38, 0.16, 0.92, "paint")
        if lod == 2:
            continue
        for side in (-1, 1):
            p["Balconies"].box(x + side * 1.61, -8.96, 4.22, 0.16, 1.12, 0.92, "paint")
        if not lod:
            p["AC"].box(x, -8.86, 4.23, 2.18, 0.75, 1.02, "metal", front="louver")
    if lod == 2:
        return
    vhf = p["VHF"]
    vhf.drum(4, -2, 7.83, 0.14, 5.61, "metal", 8)
    vhf.box(4, -2, 13.37, 4.05, 0.13, 0.13, "metal")
    for dx in (-1.95, -0.76, 0.76, 1.95):
        vhf.drum(4 + dx, -2, 13.43, 0.062, 1.48, "metal", 6)
        if not lod:
            vhf.drum(4 + dx, -2, 13.42, 0.103, 0.36, "dark", 8)
            vhf.beam((4, -2, 12.7), (4 + dx, -2, 13.42), 0.067)
    for x in (5.42, 6.75, 8, 9.25, 10.58):
        p["EntryFrame"].box(x, -8.77, 0.02, 0.085, 0.09, 2.98, "metal")
    p["EntryFrame"].box(8, -8.79, 2.36, 5.3, 0.1, 0.12, "metal")
    p["Soffit"].box(8, -10.2, 2.97, 5, 0.13, 0.04, "lamp")
    if not lod:
        for x in (7.9, 8.1):
            p["EntryHandles"].box(x, -8.87, 0.85, 0.04, 0.055, 0.66, "metal")
            for z in (0.86, 1.46):
                p["EntryHandles"].box(x, -8.8, z, 0.04, 0.16, 0.04, "metal")
        p["Threshold"].box(8, -8.93, -0.24, 5.55, 0.92, 0.29, "concrete")
        p["EntryFrame"].box(8, -8.8, 0.26, 5.3, 0.1, 0.16, "metal")
        for sign in (-1, 1):
            p["CableTray"].box(18 + sign * 1.84, 0.72, 7.86, 0.23, 2.34, 0.19, "band")
        p["CableTray"].box(13.9, -0.42, 7.86, 12.24, 0.33, 0.19, "metal")
        p["ServiceHatch"].box(6.6, -0.42, 7.83, 2.46, 2.1, 0.45, "paint")
        p["ServiceHatch"].box(6.6, -0.42, 8.25, 2.59, 2.22, 0.13, "metal")
    for x in (-14, 16, 20):
        p["Plant"].box(x, 3, 7.85, 3, 2.4, 1.49, "metal", front="louver", back="louver")
        if not lod:
            for dx in (-0.72, 0.72):
                p["Fans"].drum(x + dx, 3, 9.33, 0.58, 0.12, "dark", 16)
                p["Fans"].drum(x + dx, 3, 9.44, 0.16, 0.07, "metal", 12)
                for i in range(4):
                    a = i * tau / 8
                    p["Fans"].beam(
                        (x + dx - 0.57 * cos(a), 3 - 0.57 * sin(a), 9.46),
                        (x + dx + 0.57 * cos(a), 3 + 0.57 * sin(a), 9.46),
                        0.034,
                    )
    if not lod:
        for side in (-1, 1):
            p["Coping"].box(0, side * 8.4, 7.79, 50.82, 0.22, 0.32, "paint")
            p["Coping"].box(side * 25.3, 0, 7.79, 0.22, 16.59, 0.32, "paint")
        rail(
            p["RoofRail"],
            [
                (x, y, 7.85)
                for x, y in (
                    [(x, -6.9) for x in range(-24, 25, 3)]
                    + [(24, y) for y in (-4.6, -2.3, 0, 2.3, 4.6)]
                    + [(x, 6.9) for x in range(24, -25, -3)]
                    + [(-24, y) for y in (4.6, 2.3, 0, -2.3, -4.6)]
                )
            ],
        )


def tower(p, lod):
    shell(p["Shaft"], "concrete", (7.68, 3.77), (14.76, 3.77), (15.33, 4.64), n=12)
    p["Stairs"].box(X, -7.75, -0.8, 5.58, 4.02, 11.27, "stairs")
    p["StairCap"].box(X, -7.75, 10.44, 5.89, 4.21, 0.3, "paint")
    if lod == 2:
        for i in range(-2, 3):
            p["Curtain"].box(X + i * 0.92, -9.8, 0, 0.12, 0.14, 10.46, "band")
    if lod < 2:
        for i in range(-3, 4):
            p["Curtain"].box(X + i * 0.92, -9.8, 0, 0.093, 0.14, 10.46, "band")
        for i in range(1, 8):
            p["Curtain"].box(X, -9.79, i * 1.29, 5.6, 0.12, 0.065, "metal")
        for sign in (-1, 1):
            for z in (11.47, 13.72):
                p["ShaftLights"].box(
                    X + sign * 0.59, Y - 3.65, z, 0.58, 0.12, 0.81, "window"
                )
        if not lod:
            for z in (9.2, 11.47, 13.72):
                for sign in (-1, 1):
                    p["ShaftLights"].box(
                        X + sign * 0.59, Y + 3.65, z, 0.58, 0.12, 0.81, "unlit"
                    )
                    p["ShaftLights"].box(
                        X + sign * 3.65, Y, z, 0.12, 0.75, 0.81, "unlit"
                    )
            for z in (10.9, 13.32, 14.62):
                shell(p["Joints"], "paint", (z, 3.8), (z + 0.085, 3.8))
            for sign in (-1, 1):
                for i in range(4):
                    p["Curtain"].box(
                        X + sign * 2.8, -9.7 + i * 0.98, 0.03, 0.1, 0.1, 10.42, "band"
                    )
    shell(p["Gallery"], "paint", (15.29, 5.49), (15.62, 5.49))
    shell(p["Sill"], "band", (15.61, 4.48), (16.29, 4.48))
    if lod < 2:
        rail(p["Railing"], ring(15.61, 5.31, 24 if not lod else 12), 0.98, not lod)
        shell(p["Deck"], "metal", (15.61, 5.44), (15.66, 5.44))
    low, high = ring(16.26, 4.42), ring(19.2, 5.57)
    # One closed tinted volume avoids doubled edges between neighbouring panes.
    p["Glass"].loft([low, high], "pane")
    for i, (a, b) in enumerate(zip(low, high, strict=True)):
        p["CabPosts"].beam(a, b, 0.15, "dark", 0.22)
        if not lod:
            p["Gaskets"].beam(
                (a[0], a[1], 16.29),
                (low[i - 1][0], low[i - 1][1], 16.29),
                0.093,
                "seal",
            )
    shell(p["Fascia"], "band", (19.15, 5.86), (19.39, 5.86))
    if lod < 2:
        shell(p["CabRoof"], "dark", (19.38, 5.72), (19.45, 5.72))
    p["Antenna"].drum(X, Y, 19.38, 0.095, 2.82, "metal", 8)
    p["Beacon"].drum(X, Y, 22.19, 0.19, 0.32, "red", 8)
    if lod == 2:
        return
    for sign in (-1, 1):
        p["Radio"].drum(X + sign * 2.47, Y + 0.61, 19.44, 0.065, 1.62, "metal", 8)
        p["Radio"].drum(X + sign * 2.47, Y + 0.61, 19.44, 0.19, 0.25, "dark", 8)
    for i in range(-1, 2):
        x = X + 1.82 * i
        y = Y - 2.53 + 0.48 * abs(i)
        p["Console"].box(x, y, 16.28, 1.82, 0.96, 0.79, "dark")
        p["Console"].box(x, y, 17.06, 1.86, 1.1, 0.092, "metal")
        for j in range(2):
            mx = x + (j - 0.5) * 0.84
            key = ("afis", "weather", "radar")[(2 * i + j) % 3]
            p["Monitors"].box(mx, y, 17.24, 0.825, 0.094, 0.47, "seal")
            p["Monitors"].box(
                mx, y, 17.26, 0.78, 0.105, 0.426, "seal", front=key, back=key
            )
            p["Monitors"].box(mx, y, 17.14, 0.085, 0.07, 0.12, "metal")
        for offset in (-1.85, 1.85):
            p["Downlights"].drum(x, Y + offset, 19.036, 0.23, 0.045, "band", 10)
            p["Downlights"].drum(x, Y + offset, 19.028, 0.188, 0.02, "lamp", 10)
        if not lod:
            p["Controls"].box(x, y - 0.31, 17.14, 1.4, 0.23, 0.049, "seal")
            p["Seats"].drum(x, y + 1.24, 16.28, 0.11, 0.54, "metal", 8)
            p["Seats"].box(x, y + 1.24, 16.8, 0.6, 0.61, 0.11, "dark")
            p["Seats"].box(x, y + 1.52, 16.84, 0.6, 0.1, 0.8, "band")
            for j in range(5):
                p["Indicators"].box(
                    x - 0.45 + 0.12 * j, y - 0.482, 16.92, 0.058, 0.025, 0.028, "lamp"
                )
    if not lod:
        shell(p["Ceiling"], "paint", (19.06, 5.37), (19.16, 5.37))
        p["Radio"].beam((X - 1.1, Y, 20.68), (X + 1.1, Y, 20.68), 0.09)
        for sign in (-1, 1):
            p["Radio"].drum(X + sign * 1.05, Y, 20.36, 0.042, 1.04, "paint", 8)


def radome(p, lod):
    n = (36, 16, 10, 5)[lod]
    steps = (20, 9, 5, 3)[lod]
    dome = p["Distant" if lod == 3 else "Radome"]
    start, first = len(dome.points), len(dome.faces)
    dome.loft(
        [
            ring(13.46 + 2.13 * sin(a), 2.13 * cos(a), n, DX, DY)
            for a in [-1.14 + 2.59 * i / steps for i in range(steps + 1)]
        ],
        "dome",
    )
    # Two polar charts, split at the nearest latitude to the equator.
    split = round(steps * 1.14 / 2.59)
    for top, rows in enumerate((range(split + 1), range(split, steps + 1))):
        chart = {}
        for row in rows:
            latitude = -1.14 + 2.59 * row / steps
            radius = tau / 4 + (-1 if top else 1) * latitude
            for i in range(n):
                angle = (i - 0.5) * tau / n
                chart[start + row * n + i] = (
                    radius * sin(angle),
                    (1 if top else -1) * radius * cos(angle),
                )
        dome.charts[first + top] = chart
        for row in rows[:-1]:
            for i in range(n):
                dome.charts[first + 2 + row * n + i] = chart
    if lod >= 2:
        dome.box(DX, DY, 7.76, 2.36, 2.36, 3.86, "paint")
        return
    dome.box(DX, DY, 10.7, 5, 5, 0.24, "metal")
    dome.drum(DX, DY, 10.92, 1.52, 0.93, "paint", n)
    corners = [
        (DX + i * 1.72, DY + j * 1.72, 7.83)
        for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))
    ]
    for a, b in zip(corners, corners[1:] + corners[:1], strict=True):
        dome.beam(a, (*a[:2], 10.74), 0.19)
        dome.beam(a, (*b[:2], 10.74), 0.109)
        if not lod:
            dome.beam(b, (*a[:2], 10.74), 0.098)
    if not lod:
        rail(
            p["DomeRail"],
            [
                (DX + i * 2.35, DY + j * 2.35, 10.92)
                for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))
            ],
        )


def draw(parts, lod):
    if lod == 3:
        m = parts["Distant"]
        m.loft(
            [
                [
                    (x, y, z)
                    for x, y in (
                        (-25.45, -8.55),
                        (25.45, -8.55),
                        (25.45, 8.55),
                        (-25.45, 8.55),
                    )
                ]
                for z in (-0.8, 7.83)
            ],
            "roof",
            sides={0: "facade", 1: "end", 2: "facade", 3: "end"},
        )
        m.box(X, -8.1, -0.8, 5.6, 3.3, 11.4, "stairs")
        first = len(m.faces)
        m.loft(
            [
                ring(z, r)
                for z, r in ((7.78, 3.77), (16.27, 4.42), (19.15, 5.86), (19.45, 5.86))
            ],
            "dark",
        )
        for i in range(16):
            m.keys[first + 2 + i] = "paint"
            m.keys[first + 18 + i] = "cab"
    else:
        office(parts, lod)
        tower(parts, lod)
    radome(parts, lod)


def edit_test(objects):
    for i, v in enumerate(objects["CabPosts"].data.vertices):
        group = objects["CabPosts"].data.vertices
        # Each beam consists of two independent four-corner profiles.
        if i % 4 == 0:
            center = sum((group[j].co.copy() for j in range(i, i + 4)), v.co * 0) / 4
        v.co = center + (v.co - center) * 1.25
    for name in ("Antenna", "Beacon"):
        for v in objects[name].data.vertices:
            v.co.x += 0.42
    return "CabPosts", "Antenna"

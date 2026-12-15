"""West service yard. X across the sheds, Y along each row of doors."""

from math import cos, sin, tau

from airports.RJNW.scenery._common import coords, pbr
from airports.RJNW.scenery._common.atlas import trims

ORIGIN = "RJNW_Garage_Snow"
ATLAS = trims()
SAMPLES = 5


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
            chart[-1] = (min(u) + 44, min(v))
            part.charts[i] = chart


def generate(folder, prefix, atlas):
    import numpy as np
    from PIL import Image

    pbr.generate(
        folder,
        prefix,
        atlas,
        finishes={"wood": "paint", "tile": "roof", "stone": "paint", "glass": "paint"},
    )
    # Use the spare stone cell for rolled tank skins with two rows of fasteners.
    for role in ("BaseColor", "Normal", "Roughness", "Emissive"):
        path = folder / f"{prefix}_{role}.png"
        im = Image.open(path)
        for key, shift in {
            "wood": (4, -42, -155),
            "wall": (14, 18, 26),
            "roof": (71, 60, 58),
            "tile": (78, 69, 62),
            "band": (-28, -51, -54),
            "glass": (-178, -144, -113),
            "stone": (10, 13, 25),
            "lamp": (0, 0, 0),
        }.items():
            rect = atlas.cells[key]
            a = np.asarray(im.crop(rect)).astype(float)
            y, x = np.indices(a.shape[:2])
            if role == "BaseColor":
                a[:, :, :3] += shift
                if key == "wall":
                    height = np.maximum(0, y.max() - atlas.pad - y)
                    runoff = (0.5 + 0.5 * np.sin(x * 0.43 + np.sin(x * 0.08))) ** 6
                    dirt = 26 * np.exp(-height / 4) + 14 * runoff * np.exp(-height / 18)
                    a[:, :, :3] -= dirt[..., None] * [0.87, 0.97, 1.1]
            if key == "stone":
                radius = (x % 36 - 18) ** 2 + (y % 112 - 12) ** 2
                rivet = np.exp(-radius / 9)
                lap = np.exp(-((y % 112 - 6) ** 2) / 5)
                if role == "Normal":
                    dy, dx = np.gradient(rivet * 1.4 - lap * 0.6)
                    n = np.stack([-dx, dy, np.ones_like(dx)], -1)
                    a = 127.5 + 127.5 * n / np.linalg.norm(n, axis=-1, keepdims=True)
                elif role == "BaseColor":
                    a[:, :, :3] -= (25 * rivet + 13 * lap)[..., None]
                elif role == "Roughness":
                    a -= 50 * rivet
            if role == "Emissive" and key == "lamp":
                a[:] = (255, 192, 113)
            if role == "Emissive" and key == "glass":
                a[:] = np.array([123, 111, 86]) * (1 - 0.47 * y / y.max())[..., None]
            im.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), rect[:2])
        im.save(path)


def shed(p, lod, feature, name, height, bays, side):
    x, y = coords.inverse(feature, ORIGIN)
    data = coords.FEATURES[feature]
    w, d = data["width_m"], data["depth_m"]
    snow = name == "Snow"
    face = x + side * w / 2
    start = y - d / 2
    office = 9 if snow else 5
    step = (d - office) / bays
    if lod == 3:
        p[name].box(x, y, -0.8, w, d, height + 0.8)
        p[name + "Roof"].box(x, y, height - 0.02, w + 0.45, d + 0.2, 0.32, "roof")
        p[name + "Bays"].box(
            face,
            start + (d - office) / 2,
            0.12,
            0.31,
            d - office,
            5.7 if snow else height - 1.6,
            "band" if snow else "tile",
        )
        return
    p[name + "Footing"].box(x, y, -0.8, w + 0.08, d + 0.08, 0.91, "concrete")
    # West-facing snow bays are open through to the rear wall.
    if snow and lod < 2:
        p[name].box(
            x - side * (w / 2 - 0.12),
            y - office / 2,
            0.08,
            0.24,
            d - office - 0.2,
            height - 0.34,
        )
        p[name].box(x, start + 0.12, 0.09, w, 0.24, height - 0.36)
        p[name].box(x, start + d - office / 2, 0.1, w - 0.045, office, height - 0.35)
        p[name].box(x, start + d - office, 0.11, w - 0.09, 0.23, height - 0.42)
        p["SnowHeader"].box(face - side * 0.19, y, 5.82, 0.4, d, height - 6.68)
    else:
        p[name].box(x - side * 0.1, y, 0.1, w - 0.2, d, height - 0.4)
    splits = [(0, d, 0)] if name == "GSE" else [(0, 0.39 * d, -0.7), (0.39 * d, d, 0)]
    if name == "Warehouse":
        splits = [(0, 13, -0.95), (13, d, 0)]
    for a, b, dz in splits:
        z = height + dz
        mid = start + (a + b) / 2
        if dz:
            # The lower roof defines the eave. Keep masonry below both roof planes.
            for v in p[name].points:
                if v.z > z - 0.37:
                    v.z = z - 0.37
        p[name + "Fascia"].box(x, mid, z - 0.42, w + 0.32, b - a + 0.05, 0.46, "paint")
        if len(splits) > 1 and not dz:
            p[name + "Step"].box(x, mid, height - 1.42, w - 0.06, b - a - 0.06, 1.08)
        for s in (-1, 1):
            p[name + "Gables"].loft(
                [
                    [
                        (u, start + (a if s < 0 else b) - s * t, h)
                        for u, h in [(x - w / 2, z), (x + w / 2, z), (x, z + 0.59)]
                    ]
                    for t in (0.005, 0.13)
                ]
            )
            p[name + "Roof"].beam(
                (x + s * (w / 2 + 0.24), mid, z + 0.07),
                (x, mid, z + 0.62),
                b - a,
                "roof",
                0.16,
            )
        p[name + "Cap"].box(x, mid, z + 0.67, 0.32, b - a, 0.1, "metal")
        if lod == 0:
            for j in range(round(b - a)):
                t = start + a + (j + 0.5) * (b - a) / round(b - a)
                for s in (-1, 1):
                    p[name + "Seams"].beam(
                        (x + s * (w / 2 + 0.24), t, z + 0.16),
                        (x, t, z + 0.71),
                        0.046,
                        "paint",
                        0.06,
                    )
    if snow:
        if lod == 0:
            for j in range(148):
                p["SnowFolds"].box(
                    face - 1.97, start + j * d / 148, 6.26, 0.31, 0.084, 0.17, "metal"
                )
            for j in range(2):
                p["SnowClerestory"].box(
                    face - 0.025,
                    start + d - 3.8 - j * 4.3,
                    6.66,
                    0.16,
                    3,
                    0.84,
                    "glass",
                )
                for k in (-1, 0, 1):
                    p["SnowClerestoryBars"].box(
                        face - 0.13,
                        start + d - 3.8 - j * 4.3 + k * 0.73,
                        6.64,
                        0.08,
                        0.085,
                        0.89,
                        "paint",
                    )
        p["SnowShed"].box(face - 0.85, y, 5.98, 2.42, d + 0.5, 0.22, "metal")
        p["SnowLip"].box(face - 2.02, y, 6.15, 0.13, d + 0.54, 0.23, "paint")
    for j in range(bays + 1):
        t = start + j * step
        p[name + "Piers"].box(
            face - side * 0.12,
            t,
            0.09,
            0.46,
            0.34,
            5.88 if snow else height - 1.55,
            "paint",
        )
        if lod == 0:
            p[name + "Guards"].drum(face + side * 0.66, t, -0.8, 0.092, 1.72, "wood", 8)
            p[name + "Stripes"].drum(
                face + side * 0.66, t, 0.62, 0.095, 0.12, "band", 8
            )
            if snow:
                p["SnowBraces"].beam((face, t, 4.82), (face - 1.8, t, 6), 0.14)
                p["SnowTrusses"].box(x, t, 5.62, w, 0.18, 0.33, "metal")
        if j == bays:
            break
        t += step / 2
        h = 5.78 if snow else height - 1.62
        if not snow or lod == 2:
            p[name + "Recess"].box(
                face - side * 0.1, t, 0.13, 0.24, step - 0.31, h, "band"
            )
            if not snow:
                p[name + "Door"].box(
                    face + side * 0.05, t, 0.19, 0.08, step - 0.49, h - 0.2, "tile"
                )
                p[name + "Lights"].box(
                    face + side * 0.11, t, 2.04, 0.06, step * 0.66, 0.38, "glass"
                )
                if lod == 2:
                    continue
                for k in (-1, 0, 1):
                    p[name + "Rails"].box(
                        face + side * 0.15,
                        t + k * step * 0.16,
                        2.02,
                        0.04,
                        0.055,
                        0.43,
                        "paint",
                    )
        if lod < 2:
            p[name + "Lamp"].box(
                face - side * 0.55 if snow else face + side * 0.26,
                t,
                h + 0.12,
                0.28,
                1.52,
                0.085,
                "lamp",
            )
            p[name + "Vents"].box(x - side * w / 2, t, 3.82, 0.17, 1.65, 0.8, "louver")
            if snow:
                p["SnowRearWindows"].box(
                    x + w / 2 - 0.12, t, 2.5, 0.30, step * 0.68, 1.2, "glass"
                )
                rear = x + w / 2 - 0.12
                for k in range(-2, 3):
                    p["RearBars"].box(
                        rear, t + k * step * 0.17, 2.45, 0.38, 0.086, 1.32, "paint"
                    )
                for z in (2.4, 3.69):
                    p["RearSills"].box(rear, t, z, 0.46, step * 0.71, 0.11, "metal")
                for dx in (-4.7, 3.9):
                    p["SnowInterior"].box(x + dx, t, 5.58, 3.8, 0.54, 0.17, "lamp")
    for s in (-1, 1):
        p[name + "Office"].box(
            x + s * (w / 2 - 0.06),
            start + d - office / 2,
            1.26,
            0.38,
            office * 0.7,
            1.62,
            "glass",
        )
        if lod < 2:
            for j in range(6):
                p[name + "Mullions"].box(
                    x + s * (w / 2 + 0.15),
                    start + d - office * (0.85 - 0.14 * j),
                    1.21,
                    0.08,
                    0.09,
                    1.74,
                    "paint",
                )
            p[name + "Sills"].box(
                x + s * w / 2,
                start + d - office / 2,
                1.18,
                0.5,
                office * 0.74,
                0.12,
                "metal",
            )
    if lod < 2:
        for sign in (-1, 1):
            t = y + sign * (d / 2 + 0.07)
            p[name + "Exit"].box(x - w * 0.29, t, 0.11, 1.32, 0.19, 2.45, "metal")
            p[name + "ExitLight"].box(
                x - w * 0.29, t + sign * 0.13, 2.72, 0.93, 0.23, 0.12, "lamp"
            )
            p[name + "Grille"].box(x, t, 3.65, 2.4, 0.16, 1.1, "louver")
            for s in (-1, 1):
                p[name + "Drain"].drum(
                    x + s * (w / 2 - 0.3), t, 0.08, 0.105, height - 1.05, "metal", 8
                )


def tank(p, lod, x, y):
    # Nominal 100 m³ cylinder. Shell, roof and fittings are visual estimates.
    n = (48, 24, 12, 8)[lod]
    r = 2.4
    height = 100 / (tau / 2 * r * r)
    p["Foundation"].box(x, y, -0.8, 12, 13, 1.02, "concrete")
    for s in (-1, 1):
        p["Bund"].box(x + s * 5.87, y, 0.2, 0.26, 13, 1.12, "concrete")
        p["Bund"].box(x, y + s * 6.37, 0.2, 11.48, 0.26, 1.12, "concrete")
    body = p["Tank"]
    body.drum(x, y, 0.2, r, height, "stone", n)
    wrap = {
        row * n + i: (i * tau * r / n, row * height)
        for row in range(2)
        for i in range(n)
    }
    wrap[-1] = (tau * r, 0)
    end = wrap.copy()
    end[-2] = (0, 0)
    end[0] = (tau * r, 0)
    end[n] = (tau * r, height)
    for i in range(n):
        body.charts[i + 2] = wrap if i < n - 1 else end
    if lod >= 2:
        return
    z = 0.2 + height
    p["TankCap"].drum(x, y, z - 0.02, r + 0.08, 0.14, "paint", n)
    p["Hatch"].drum(x, y, z + 0.1, 0.43, 0.21, "metal")
    for i in range(16):
        a, b = i * tau / 16, (i + 1) * tau / 16
        u, v = x + 2.27 * cos(a), y + 2.27 * sin(a)
        p["RailPosts"].box(u, v, z + 0.1, 0.055, 0.055, 1, "metal")
        p["Rails"].beam(
            (u, v, z + 1.1), (x + 2.27 * cos(b), y + 2.27 * sin(b), z + 1.1), 0.055
        )
    if not lod:
        for s in (-1, 1):
            p["Ladder"].box(
                x + 2.53, y + s * 0.32, 0.21, 0.06, 0.06, height + 1.1, "metal"
            )
            for h in (1, 3, 5):
                p["Ladder"].box(x + 2.4, y + s * 0.32, h, 0.32, 0.06, 0.06, "metal")
        for i in range(18):
            p["Rungs"].box(x + 2.53, y, 0.52 + i * 0.31, 0.055, 0.67, 0.05, "metal")


def fuel(p, lod):
    x, y = coords.inverse("RJNW_Fuel", ORIGIN)
    tank(p, lod, x, y + 19)
    p["Canopy"].box(x, y, 5.45, 12.4, 18.5, 1.35, "metal")
    p["RoofTrim"].box(x, y, 6.78, 12.59, 18.68, 0.14, "wall")
    p["PumpHouse"].box(x - 9.4, y - 4, -0.8, 4, 6, 4.65)
    for s in (-1, 1):
        for t in (-5, 5):
            p["Columns"].box(x + s * 1.82, y + t, -0.8, 0.36, 0.36, 6.31, "band")
    if lod == 3:
        return
    p["Island"].box(x, y, -0.8, 4.5, 14, 1.02, "concrete")
    p["PumpHouseRoof"].box(x - 9.4, y - 4, 3.82, 4.38, 6.38, 0.23, "roof")
    p["PumpWindow"].box(x - 7.4, y - 4, 1.1, 0.12, 3, 1.37, "glass")
    if lod < 2:
        p["PumpEntry"].box(x - 9.4, y - 7, 0.09, 1.36, 0.15, 2.38, "metal")
        p["PumpPane"].box(x - 9.4, y - 7.1, 1.35, 0.92, 0.1, 0.77, "glass")
        p["PumpLamp"].box(x - 9.4, y - 7.18, 2.78, 1.15, 0.32, 0.12, "lamp")
        for t in (-1.5, -0.5, 0.5, 1.5):
            p["PumpFrames"].box(x - 7.31, y - 4 + t, 1.06, 0.09, 0.077, 1.47, "paint")
        for s in (-1, 1):
            p["FasciaLip"].box(x + 6.18 * s, y, 5.43, 0.13, 18.58, 0.13, "band")
            for j in range(32):
                p["FasciaFolds"].box(
                    x + s * 6.22, y - 9 + j * 0.58, 5.53, 0.054, 0.057, 1.21, "metal"
                )
    for s in (-1, 1):
        u = x + s * 1.36
        p["Supply"].cylinder((u, y - 5, 4.28), (u, y + 14, 4.28), 0.135, "metal", 10)
        p["Riser"].drum(u, y + 14, 1.67, 0.135, 2.72, "metal", 10)
        p["Feed"].cylinder((u, y + 14, 1.74), (u, y + 17.2, 1.74), 0.135, "metal", 10)
        for t in (-5, 5):
            v = y + t
            p["Knee"].beam((x + s * 1.82, v, 3.85), (x + s * 3.6, v, 5.4), 0.17, "band")
            p["Drop"].drum(u, v, 1.18, 0.13, 3.19, "metal", 10)
            p["Meter"].box(u, v, 1.38, 0.61, 0.86, 0.86, "metal")
            if lod < 2:
                p["Dial"].cylinder(
                    (u + s * 0.3, v, 1.86), (u + s * 0.39, v, 1.86), 0.25, "paint", 16
                )
                p["Needle"].beam(
                    (u + s * 0.4, v, 1.86), (u + s * 0.4, v - 0.12, 1.98), 0.034, "band"
                )
                p["ReelMount"].box(u, v + 0.6, 0.2, 0.29, 1.4, 1.04, "band")
                p["Reel"].cylinder(
                    (u - 0.33, v + 1.06, 1.23),
                    (u + 0.33, v + 1.06, 1.23),
                    0.54,
                    "band",
                    16,
                )
                for k in (-1, 1):
                    p["Flange"].cylinder(
                        (u + k * 0.32, v + 1.06, 1.23),
                        (u + k * 0.39, v + 1.06, 1.23),
                        0.61,
                        "metal",
                        16,
                    )
                p["Coupling"].cylinder(
                    (u, v + 1.06, 1.23),
                    (u + s * 0.54, v + 1.06, 1.23),
                    0.16,
                    "wood",
                    10,
                )
                if not lod:
                    for k in range(6):
                        p["Coils"].cylinder(
                            (u - 0.3 + k * 0.1, v + 1.06, 1.23),
                            (u - 0.22 + k * 0.1, v + 1.06, 1.23),
                            0.56,
                            "band",
                            20,
                        )
        if lod < 2:
            for t in (-6, 0, 6):
                p["CanopyLamp"].box(x + s * 3.7, y + t, 5.27, 0.63, 2.6, 0.19, "lamp")
    for t in (-5, 5):
        p["Crossbeam"].box(x, y + t, 4.01, 4, 0.27, 0.19, "band")
        p["Girder"].box(x, y + t, 5.12, 12.25, 0.32, 0.36, "band")
    if lod < 2:
        for t in (-6, 6):
            for s in (-1, 1):
                p["Bollards"].drum(x + 2.5 * s, y + t, -0.8, 0.12, 1.87, "wood", 10)
        for j in range(-6, 7):
            p["Soffit"].box(x, y + j * 1.4, 5.41, 12.32, 0.09, 0.08, "metal")


def draw(parts, lod):
    shed(parts, lod, ORIGIN, "Snow", 8.35, 8, -1)
    shed(parts, lod, "RJNW_Warehouse", "Warehouse", 6.55, 8, -1)
    shed(parts, lod, "RJNW_Garage_GSE", "GSE", 6.15, 10, 1)
    fuel(parts, lod)

    align_panels(parts)


def edit_test(objects):
    for v in objects["SnowMullions"].data.vertices:
        v.co.z = 1.21 + (v.co.z - 1.21) * 1.04
    for v in objects["PumpHouse"].data.vertices:
        v.co.y += 0.25
    return "SnowMullions", "PumpHouse"

"""Generate the terminal's authoring maps without photographic inputs."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = Path(sys.argv[1]) / "textures"
out.mkdir(parents=True)
rng = np.random.default_rng(1985)
# sRGB, roughness, metalness, bounced light relative to albedo, grain
palette = [
    ("e3daca", 183, 0, 0, 4),
    ("413b39", 102, 160, 0, 2),
    ("b5c2c6", 90, 205, 0, 3),
    ("677a86", 155, 25, 0, 4),
    ("f4f0e5", 194, 0, 0.39, 3),
    ("605751", 235, 0, 0.29, 14),
    ("fefcf3", 138, 0, 1, 1),
    ("343237", 110, 100, 0.13, 2),
    ("d79ea9", 118, 0, 0.32, 4),
    ("899ac0", 134, 0, 0.32, 4),
    ("ff1711", 114, 0, 1, 4),
    ("efe7da", 156, 0, 0.28, 3),
    ("243462", 114, 0, 0.86, 1),
    ("158365", 146, 0, 0.83, 1),
    ("bcb4a9", 205, 0, 0, 8),
    ("284458", 102, 0, 0.22, 3),
]


def save(role, images):
    for key, img in images.items():
        img.save(out / f"T_RJSM_Terminal_{role}_{key}.png")


def pixels(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def grain(n, size):
    return np.array(
        Image.fromarray(rng.normal(size=(n, n)).astype("f")).resize(
            (size, size), Image.Resampling.BICUBIC
        )
    )


def atlas():
    size = 512
    maps = {
        k: Image.new(mode, (2048, 2048))
        for k, mode in [
            ("BaseColor", "RGB"),
            ("Roughness", "L"),
            ("Metallic", "L"),
            ("Normal", "RGB"),
            ("Emissive", "RGB"),
        ]
    }
    y, x = np.mgrid[:size, :size]
    for i, (hexcolor, r, m, e, g) in enumerate(palette):
        color = list(bytes.fromhex(hexcolor))
        field = grain(size, size) * 0.7 + grain(50, size) * 0.3 + grain(9, size) * 0.46
        h = field * g * 0.009
        if i == 5:
            # Alternating pile direction in 50 cm modular carpet.
            a, b = (x - 16) % 60, (y - 16) % 60
            warp = np.where(((x - 16) // 60 + (y - 16) // 60) % 2, a, b)
            field += (
                0.4 * np.cos(warp * 1.8)
                + 0.55 * grain(8, size)
                - 0.48 * ((a == 0) | (b == 0))
            )
            h += 0.09 * field
        if i in (8, 9):
            # Soft border shading at the rolled edge; shallow embossing around the pad.
            edge = np.minimum.reduce([x - 16, y - 16, 495 - x, 495 - y])
            seam = np.exp(-(((edge - 17) / 3.4) ** 2))
            field += (
                grain(240, 512) * 0.54
                - 4 * seam
                - 3 * np.exp(-np.maximum(edge, 0) / 13)
            )
            h = field * 0.014 - 0.12 * seam
        if i == 1:
            field += np.sin(y * 0.72) * 0.24 + grain(96, 512) * 0.64
            h = field * 0.008
        if i == 0:
            field -= np.exp(-y / 40) * (3 + grain(80, size))
        dy, dx = np.gradient(h)
        normal = np.stack((-dx, dy, np.ones_like(h)), axis=2)
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        base = pixels(color + field[:, :, None] * g)
        if i in (12, 13):
            draw = ImageDraw.Draw(base)
            font = ImageFont.truetype(sys.argv[2], 54)
            if i == 12:
                draw.rectangle((12, 80, 500, 93), fill="#de4542")
                draw.text((34, 106), "搭乗口   GATE", fill="white", font=font)
                draw.line((32, 230, 480, 230), fill="#c8dcff", width=3)
                draw.text((36, 286), "東京  羽田", fill="white", font=font)
                draw.text(
                    (36, 366),
                    "TOKYO   HND",
                    fill="white",
                    font=ImageFont.truetype(sys.argv[2], 36),
                )
            else:
                draw.text((256, 245), "非常口  →", anchor="mm", fill="white", font=font)
        pos = (i % 4 * size, i // 4 * size)
        for key, img in [
            ("BaseColor", base),
            ("Normal", pixels(128 + 127 * normal)),
            ("Roughness", pixels(r + field * g)),
            ("Metallic", Image.new("L", base.size, m)),
            ("Emissive", pixels(np.array(base) * e * [1, 0.973, 0.927])),
        ]:
            maps[key].paste(img, pos)
    accent(maps)
    signs_and_tiles(maps)
    pavement(maps)
    interior(maps)
    facade(maps)
    save("Trim", maps)


def interior(maps):
    # Abstract sky panel. No photos, logos or airline artwork.
    y, x = np.mgrid[:256, :512]
    sky = pixels(
        [27, 82, 151]
        + (y[:, :, None] / 255) * [158, 133, 84]
        + grain(15, 512)[:256, :, None] * 2
    )
    pen = ImageDraw.Draw(sky)
    for i, color in enumerate(["#8eabca", "#6282ab", "#466a89"]):
        pts = [
            (j, 191 + 17 * i + 12 * np.sin(j * 0.039 + i) + 6 * np.sin(j * 0.09 + i))
            for j in range(0, 522, 6)
        ]
        pen.polygon([*pts, (512, 256), (0, 256)], fill=color)
    for role, im in [
        ("BaseColor", sky),
        ("Emissive", pixels(np.asarray(sky) * 0.7)),
        ("Roughness", Image.new("L", sky.size, 126)),
        ("Metallic", Image.new("L", sky.size, 0)),
    ]:
        maps[role].paste(im, (1024, 256))
    # Former cladding cell. The first 128 rows remain cladding.
    for index, (text, bg, fg, gain) in enumerate(
        [
            ("出口   Exit   ↑", "#372d27", "#fff9d4", 0.99),
            ("手荷物受取所    Baggage Claim", "#333b40", "#fff5de", 0.88),
            ("ご案内      Information", "#25608d", "#ffffff", 0.68),
            ("手荷物のお預け    Bag Drop", "#eeede8", "#292829", 0.86),
        ]
    ):
        im = Image.new("RGB", (512, 54), bg)
        draw = ImageDraw.Draw(im)
        draw.text(
            (256, 25),
            text,
            font=ImageFont.truetype(sys.argv[2], 30),
            fill=fg,
            anchor="mm",
        )
        pos = (1536, 128 + index * 54)
        maps["BaseColor"].paste(im, pos)
        maps["Emissive"].paste(pixels(np.asarray(im) * gain), pos)
        maps["Metallic"].paste(Image.new("L", im.size, 0), pos)
    for i, (rgb, rough, metal, emission) in enumerate(
        [
            ([241, 233, 209], 32, 0, 0.47),
            ([192, 213, 121], 37, 0, 0.45),
            ([93, 104, 134], 115, 0, 0.38),
            ([135, 182, 193], 86, 15, 0.55),
        ]
    ):
        noise = grain(128, 128) * 2 + grain(9, 128) * 3
        y, x = np.mgrid[:128, :128]
        if i == 2:
            noise += np.sin(y * 0.83) * 1.7 - 16 * (
                (abs(x - 64) < 3) & (abs(y - 64) < 16)
            )
        if i == 3:
            noise += np.cos(y / 68) * 28 + 10 * np.cos(x / 16)
        pos = (1536 + i * 128, 352)
        base = pixels(rgb + noise[:, :, None])
        maps["BaseColor"].paste(base, pos)
        maps["Emissive"].paste(pixels(np.array(base) * emission), pos)
        maps["Roughness"].paste(pixels(rough + noise * 0.41), pos)
        maps["Metallic"].paste(Image.new("L", base.size, metal), pos)
        maps["Normal"].paste(Image.new("RGB", base.size, (128, 128, 255)), pos)


def pavement(maps):
    # 300 mm modules. Rotate the long strip in UV, with tangent normals in atlas axes.
    for guide, x0, y0, w, h in [
        (False, 1548, 565, 240, 60),
        (True, 1805, 560, 200, 40),
        (True, 1805, 615, 221, 13),
    ]:
        y, x = np.mgrid[-8 : h + 8, -8 : w + 8]
        pitch = h if guide else 30
        a = ((x + 0.5) / pitch % 1) * 0.3
        b = ((y + 0.5) / pitch % 1) * 0.3
        if guide:
            raised = np.clip((0.021 - abs(b % 0.075 - 0.0375)) * 112, 0, 1) * np.clip(
                (0.144 - abs(a - 0.15)) * 100, 0, 1
            )
        else:
            raised = np.clip(
                (0.017 - np.hypot(a % 0.06 - 0.03, b % 0.06 - 0.03)) * 140, 0, 1
            )
        seam = np.minimum.reduce((a, b, 0.3 - a, 0.3 - b)) < 0.006
        dy, dx = np.gradient(raised - seam * 0.35)
        pos = (x0 - 8, y0 - 8)
        base = pixels(
            [216, 158, 54]
            + (raised * 26 - seam * 42 + rng.normal(0, 5, a.shape))[:, :, None]
        )
        maps["BaseColor"].paste(base, pos)
        maps["Emissive"].paste(pixels(np.array(base) * [0.34, 0.32, 0.30]), pos)
        maps["Roughness"].paste(pixels(194 - raised * 17), pos)
        maps["Metallic"].paste(Image.new("L", base.size), pos)
        maps["Normal"].paste(
            pixels(
                np.stack((128 - dx * 97, 128 + dy * 97, np.full_like(a, 245)), axis=2)
            ),
            pos,
        )


def accent(maps):
    # Sixteen local trims in former plinth cell; +V follows height.
    colors = [
        ("bcb4a9", "100e0b"),
        ("d4d0c6", "695741"),
        ("818892", "615448"),
        ("d5cfc3", "8a7251"),
        ("278973", "145442"),
        ("d3a347", "8c6320"),
        ("b84230", "48110c"),
        ("823f38", "150a06"),
        ("e8ded1", "ac9574"),
        ("aea7a0", "564734"),
        ("f5e9d5", "c99856"),
        ("967967", "3f3025"),
        ("453f3b", "0e0b09"),
        ("cad0cf", "211e1b"),
        ("39434a", "0e1218"),
        ("f9f5ea", "fff4cf"),
    ]
    v, u = np.mgrid[:128, :128]
    for idx, (base, light) in enumerate(colors):
        grainmap = grain(128, 128) * 3 + grain(9, 128) * 2
        ramp = 0.25 + 0.75 * np.exp(-(((v - 21) / 72) ** 2))
        if idx in (4, 5, 6, 10, 15):
            ramp = np.ones_like(ramp)
        if idx == 7:
            grainmap += np.where(
                ((u + (v // 16 % 2) * 16) % 32 < 1) | (v % 16 == 0), -32, 0
            )
        pos = (1024 + (idx % 4) * 128, 1536 + (idx // 4) * 128)
        maps["BaseColor"].paste(
            pixels(list(bytes.fromhex(base)) + grainmap[:, :, None]), pos
        )
        maps["Emissive"].paste(
            pixels(list(bytes.fromhex(light)) * ramp[:, :, None]), pos
        )
    im = Image.new("RGB", (480, 84), "#198052")
    ImageDraw.Draw(im).text(
        (240, 40),
        "非常口  →",
        anchor="mm",
        font=ImageFont.truetype(sys.argv[2], 58),
        fill="white",
    )
    for key in ("BaseColor", "Emissive"):
        maps[key].paste(im, (1550, 1952))
    # Long strips for distant letters and window rhythm.
    for slot, (label, fg, bg) in enumerate(
        [
            ("MISAWA", "#ff2414", "#34343a"),
            ("三沢空港", "#d54028", "#e6ded2"),
            ("出発 DEPARTURE", "#90ffe2", "#144635"),
            ("到着 ARRIVAL", "#fff1ad", "#865b13"),
            ("送迎デッキ入口", "#ffffea", "#28312e"),
            ("", "", ""),
        ]
    ):
        im = Image.new("RGB", (512, 80), bg or "#e3daca")
        draw = ImageDraw.Draw(im)
        if slot == 5:
            for i in range(14):
                draw.rectangle((12 + i * 35, 12, 34 + i * 35, 67), fill="#323b40")
        else:
            draw.text(
                (256, 37),
                label,
                font=ImageFont.truetype(sys.argv[2], 48 if slot >= 2 else 58),
                anchor="mm",
                fill=fg,
            )
        pos = (512, 1536 + slot * 80)
        maps["BaseColor"].paste(im, pos)
        maps["Emissive"].paste(
            pixels(np.array(im) * [0.92, 0.045, 0.8, 0.8, 0.6, 0.05][slot]), pos
        )


def signs_and_tiles(maps):
    # 8 airside/curbside identification strips below the light diffuser.
    for row, (label, base, ink, light) in enumerate(
        [
            ("1    ご予約・航空券       Ticketing", "#293536", "#fffef5", 0.85),
            ("2    搭乗手続き          Check-in", "#293536", "#fffef5", 0.85),
            ("3    手荷物お預け       Baggage", "#293536", "#fffef5", 0.85),
            ("到着口      Arrivals", "#2f302e", "#f7e8ac", 0.86),
            ("レンタカー      CAR RENTAL", "#f9c423", "#302c30", 0.75),
            ("↑  出発ロビー       Departure Lobby", "#21272a", "#6df1bc", 0.84),
            ("お手洗      Toilets    →", "#202931", "#fffcf0", 0.96),
            ("自動ドア            AUTO DOOR", "#f2f1e7", "#30445c", 0.35),
        ]
    ):
        im = Image.new("RGB", (512, 64), base)
        draw = ImageDraw.Draw(im)
        draw.text(
            (256, 30),
            label,
            font=ImageFont.truetype(sys.argv[2], 28),
            anchor="mm",
            fill=ink,
        )
        pos = (1024, 512 + 64 * row)
        maps["BaseColor"].paste(im, pos)
        maps["Emissive"].paste(pixels(np.asarray(im) * light), pos)
    # 2 m interior tile module, dark stone bands, marine blue seating, deck paving.
    for i, (rgb, n, rough, e) in enumerate(
        [
            ([219, 210, 184], 20, 121, 0.33),
            ([134, 122, 108], 20, 135, 0.29),
            ([30, 66, 121], 0, 112, 0.04),
            ([154, 154, 145], 5, 202, 0.01),
        ]
    ):
        y, x = np.mgrid[:256, :256]
        a = (x - 8) % max(1, 240 // max(1, n))
        b = (y - 8) % max(1, 240 // max(1, n))
        seam = ((a == 0) | (b == 0)) if n else np.zeros_like(x, dtype=bool)
        field = grain(256, 256) * 3 + grain(36, 256) * 2 + grain(n or 3, 256) * 4
        base = pixels(rgb + (field - 52 * seam)[:, :, None])
        pos = (1024 + i % 2 * 256, 1024 + i // 2 * 256)
        dy, dx = np.gradient(field * 0.01 - 0.19 * seam)
        maps["BaseColor"].paste(base, pos)
        maps["Normal"].paste(
            pixels(
                np.stack((128 - dx * 127, 128 + dy * 127, np.full_like(x, 253)), axis=2)
            ),
            pos,
        )
        maps["Roughness"].paste(pixels(rough + field + 47 * seam), pos)
        maps["Emissive"].paste(pixels(np.array(base) * e * [1, 0.967, 0.906]), pos)
    # Three lighting profiles: cool apron, recessed road soffit and vertical road edge.
    noise = grain(512, 512) * 2
    for offset, h, rgb, energy in [
        (0, 256, [128, 140, 146], 121),
        (256, 128, [206, 199, 183], 93),
        (384, 128, [232, 226, 216], 77),
    ]:
        y, x = np.mgrid[-1 : 1 : complex(0, h), -1:1:512j]
        value = noise[offset : offset + h].copy()
        if offset == 384:
            value -= np.exp(-(((abs(x) - 0.314) / 0.005) ** 2)) * 45 + 8 * np.exp(
                -(((y + 0.88) / 0.18) ** 2)
            )
            falloff = np.exp(-5 * x * x - 4 * (y - 0.38) ** 2)
        else:
            falloff = np.exp(-4 * x * x - 2.45 * y * y)
        pos = (1536, 1024 + offset)
        maps["BaseColor"].paste(pixels(rgb + value[:, :, None]), pos)
        maps["Emissive"].paste(
            pixels(energy * falloff[:, :, None] * [1, 0.86, 0.66] + [9, 8, 7]), pos
        )
    display = Image.new("RGB", (512, 288), "#0c2048")
    panel = ImageDraw.Draw(display)
    for i, text in enumerate(
        (
            "出発案内    Departures",
            "東京  羽田      Tokyo",
            "大阪  伊丹      Osaka",
            "札幌  丘珠      Sapporo",
        )
    ):
        panel.text(
            (24, 12 + i * 69),
            text,
            font=ImageFont.truetype(sys.argv[2], 31),
            fill="#fff9db",
        )
        panel.line(
            (15, 68 + i * 69, 497, 68 + i * 69),
            width=3,
            fill="#ce3240" if i == 0 else "#47648c",
        )
    for key in ("BaseColor", "Emissive"):
        maps[key].paste(display, (1536, 646))
    # The red lettering uses a small lens only. The dark metal frame has a brushed finish.
    for key, c in [
        ("BaseColor", (204, 17, 14)),
        ("Emissive", (253, 10, 7)),
        ("Roughness", 112),
    ]:
        maps[key].paste(c, (1540, 516, 1572, 548))


def facade(maps):
    # The lower half of the original wall cell. All dirt masks are local to a sheet.
    local = np.random.default_rng(3205)
    for i in range(4):
        y, x = np.mgrid[:128, :256]
        u = (x - 8) / 240
        v = (y - 8) / 112
        dust = local.normal(0, 1.2, x.shape)
        run = np.zeros_like(u)
        for _ in range(16):
            c = local.uniform(0.02, 0.98)
            run += (
                local.uniform(1, 6)
                * np.exp(-(((u - c) / local.uniform(0.003, 0.016)) ** 2))
                * np.exp(-np.maximum(v, 0) * local.uniform(3, 10))
            )
        relief = np.zeros_like(v)
        if i < 2:
            joint = np.minimum(
                abs((u * 2 + 0.5) % 1 - 0.5) * 120,
                abs((v * 3 + 0.5) % 1 - 0.5) * 37.33 if i else 200,
            )
            relief = -0.75 * np.exp(-((joint / 1.14) ** 2))
            value = dust - run - 9 * np.exp(-np.maximum(1 - v, 0) * 23) + relief * 62
            rgb = [231, 226, 217] + value[:, :, None]
            rough = 178 + dust + run
            metal = 0
            glow = [0, 0, 0]
        elif i == 2:
            base = np.exp(-np.maximum(1 - v, 0) * 5)
            value = 2 * dust - run - base * (25 + 3 * dust)
            rgb = [183, 179, 172] + value[:, :, None]
            rough = 198 + value * 0.3
            metal = 0
            glow = [16, 14, 13]
        else:
            lines = local.normal(0, 1.25, (128, 1))
            value = (
                lines
                + dust
                - 31 * np.exp(-np.maximum(1 - v, 0) * 10)
                + 8 * np.sin(8 * v)
            )
            rgb = [203, 207, 209] + value[:, :, None]
            rough = 89 + lines * 2 + dust
            metal = 174
            glow = [18, 18, 18]
        pos = (256 * (i % 2), 256 + 128 * (i // 2))
        dy, dx = np.gradient(relief + 0.006 * dust)
        norm = np.stack((-dx, dy, np.ones_like(x)), axis=2)
        norm /= np.linalg.norm(norm, axis=2, keepdims=True)
        maps["BaseColor"].paste(pixels(rgb), pos)
        maps["Normal"].paste(pixels(128 + 127 * norm), pos)
        maps["Metallic"].paste(Image.new("L", (256, 128), metal), pos)
        maps["Roughness"].paste(pixels(rough), pos)
        maps["Emissive"].paste(Image.new("RGB", (256, 128), tuple(glow)), pos)


def glazing():
    y, x = np.mgrid[:512, :512]
    u = (x - 268) / 232
    v = (y - 12) / 488
    edge = np.exp(-np.maximum(np.minimum.reduce((u, v, 1 - u, 1 - v)), 0) * 35)
    veil = grain(13, 512)
    exterior = x >= 256
    alpha = np.where(exterior, 43 + edge * 19 + veil * 1.6, 23)
    normal = np.stack(
        (
            128 + 2.4 * np.sin(6.28 * u),
            128 + 1.9 * np.sin(6.28 * v),
            np.full_like(y, 255),
        ),
        axis=2,
    )
    return {
        "BaseColor": pixels(
            np.dstack(
                (
                    np.where(exterior, 93, 133),
                    np.where(exterior, 137, 178),
                    np.where(exterior, 158, 192),
                    alpha,
                )
            )
        ),
        "Normal": pixels(np.where(exterior[:, :, None], normal, [128, 128, 255])),
        "Roughness": pixels(np.where(exterior, 24 + edge * 29 + veil * 2, 50)),
        "Metallic": Image.new("L", (512, 512), 0),
        "Emissive": Image.new("RGB", (512, 512)),
    }


atlas()
save("Glass", glazing())

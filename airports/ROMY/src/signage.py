"""Original vector scenery on the backlit advertising boards."""

for name, col in [
    ("shallows", "36D4C8"),
    ("reef", "099DB8"),
    ("lagoon", "197CA9"),
    ("sky", "57B6E6"),
    ("cloud", "F7FCF3"),
    ("sunset", "EF8263"),
    ("dawn", "FFBD73"),
    ("foam", "A5F3DD"),
    ("headland", "1A6978"),
    ("indigo", "264572"),
    ("bougainvillea", "C6336B"),
]:
    mat(name, col, 0.42, 0.02, 0, 0, 0.6)


def poster(x, y, z, w, h, title, a=0):
    box(x, y, z, w, 0.106, h, "iron", a)
    udir = V((cos(a), sin(a), 0))
    normal = V((sin(a), -cos(a), 0))
    pos = V((x, y, z))

    def p(u, v, f):
        return pos + udir * (u * w) + V((0, 0, h * v)) + normal * f

    def poly(coords, m, f):
        face([p(u, v, f) for u, v in coords], m)

    def band(x1, x2, y1, y2, m, f):
        poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], m, f)

    def disc(u, v, r, s, m, f):
        poly(
            [(u + r * h / w * cos(t * pi / 18), v + s * sin(t * pi / 18)) for t in range(36)], m, f
        )

    def streak(t, pts, m, f):
        for (u, v), (u1, v1) in zip(pts, pts[1:]):
            poly([(u, v), (u1, v1), (u1, v1 + t), (u, v + t)], m, f)

    rng = random.Random(title + str(round(x)))
    dusk = title in ["美ら海  MIYAKO", "バス乗車券", "Drink", "島 豚"] or x < -33
    band(-0.491, 0.491, 0.024, 0.978, "sunset" if dusk else "sky", 0.056)
    band(-0.491, 0.491, 0.025, 0.48, "dawn" if dusk else "lagoon", 0.058)
    band(-0.491, 0.491, 0.025, 0.385, "sunset" if dusk else "reef", 0.059)
    band(-0.491, 0.491, 0.025, 0.284, "wine" if dusk else "shallows", 0.06)
    disc(-0.236, 0.574, 0.114, 0.114, "cloud" if dusk else "dawn", 0.062)
    for u, v in [(-0.18, 0.72), (0.32, 0.56), (-0.422, 0.588)]:
        for k in range(6):
            disc(
                u + 0.017 * (k - 2),
                v + 0.006 * k,
                0.053,
                0.016 + 0.017 * sin(k * pi / 5),
                "cloud",
                0.063 + k * 0.0003,
            )
    poly(
        [
            (-0.49, 0.465),
            (-0.49, 0.538),
            (-0.41, 0.552),
            (-0.33, 0.518),
            (-0.28, 0.499),
            (-0.18, 0.48),
            (-0.09, 0.47),
        ],
        "headland",
        0.068,
    )
    poly(
        [(0.49, 0.436), (0.49, 0.548), (0.37, 0.487), (0.31, 0.496), (0.205, 0.482), (0.1, 0.446)],
        "indigo",
        0.069,
    )
    for i in range(52):
        u = rng.uniform(-0.464, 0.41)
        v = rng.uniform(0.08, 0.41)
        band(
            u,
            u + rng.uniform(0.006, 0.068),
            v,
            v + rng.uniform(0.002, 0.008),
            "dawn" if dusk else rng.choice(["foam", "shallows", "cloud"]),
            0.071 + i * 0.00004,
        )
    if title in ["伊良部大橋", "レンタカー", "宮古ブルー   MIYAKO"]:
        road = [
            (-0.484 + i * 0.044, 0.386 + 0.12 * (i / 22) ** 2 + 0.07 * exp(-(((i - 11) / 3) ** 2)))
            for i in range(23)
        ]
        for i, (u, v) in enumerate(road[:-1]):
            band(u - 0.003, u + 0.003, v - 0.059 - 0.128 * i / 22, v, "cloud", 0.075)
            band(
                u - 0.005,
                u + 0.005,
                v - 0.06 - 0.128 * i / 22,
                v - 0.049 - 0.128 * i / 22,
                "indigo",
                0.077,
            )
        streak(0.028, road, "cloud", 0.079)
        streak(0.006, road, "indigo", 0.081)
    else:
        poly(
            [
                (0.49, 0.34),
                (0.395, 0.218),
                (0.27, 0.207),
                (0.21, 0.149),
                (0.037, 0.09),
                (-0.28, 0.027),
                (0.49, 0.027),
            ],
            "cloud",
            0.074,
        )
        poly(
            [
                (0.49, 0.297),
                (0.395, 0.187),
                (0.27, 0.186),
                (0.214, 0.128),
                (0.038, 0.064),
                (-0.15, 0.026),
                (0.49, 0.026),
            ],
            "dawn",
            0.075,
        )
        for i in [0, 1]:
            u, v = 0.312 + 0.112 * i, 0.63 - 0.13 * i
            poly(
                [
                    (u + 0.084, 0.134),
                    (u + 0.061, 0.132),
                    (u + 0.022, 0.357),
                    (u - 0.005, v),
                    (u + 0.003, v),
                    (u + 0.037, 0.354),
                ],
                "brown",
                0.079 + i * 0.001,
            )
            for j in range(10):
                t = pi * j / 5
                dx, dz = 0.21 * cos(t) * h / w, 0.169 * sin(t)
                poly(
                    [
                        (u, v),
                        (u + 0.38 * dx - 0.038 * dz, v + 0.41 * dz + 0.042),
                        (u + 0.67 * dx, v + 0.82 * dz + 0.018),
                        (u + dx, v + dz - 0.056),
                        (u + 0.69 * dx, v + 0.69 * dz - 0.034),
                        (u + 0.41 * dx, v + 0.33 * dz - 0.015),
                    ],
                    "headland" if j % 2 else "indigo",
                    0.082 + j * 0.00032 + i * 0.004,
                )
    band(-0.491, 0.491, 0.741, 0.98, "cloud", 0.094)
    band(-0.491, 0.491, 0.734, 0.746, "dawn" if dusk else "foam", 0.095)
    txt(
        title,
        *p(0, 0.862, 0.101),
        h * 0.202,
        "wine" if dusk else "navy",
        a,
        min(0.86 * w, len(title) * h * 0.239),
    )

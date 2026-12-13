for key, col in [
    ("frond", "537531"),
    ("young", "8BAE42"),
    ("fan", "365A29"),
    ("blade", "72933D"),
    ("hibiscus", "C0325A"),
    ("green", "285131"),
    ("broad", "486A32"),
    ("banyan", "667F32"),
    ("bark", "786849"),
    ("lichen", "837963"),
    ("turf", "769045"),
    ("pebble", "C6A774"),
]:
    mat(key, col, 0.78, 0, 2.7 if key != "turf" else 0.34, 0.015)
group("60 | Palms • avenue")


def palm_mesh():
    lean = U(-0.7, 0.7)
    h = 6.5

    def trunk(t):
        return (lean * t**2, 0.28 * sin(t * pi), h * t)

    for j in range(49):
        a = j / 49
        b = (j + 1) / 49
        r = 0.148 + 0.185 * exp(-a * 13) + 0.036 * a
        rod(trunk(a), trunk(b), r, "bark" if j % 3 else "lichen", 10, r + 0.018)
        rod(trunk(a), V(trunk(a)) + V((0, 0, 0.019)), r + 0.023, "brown", 10)
    for i in range(22):
        a = pi2 * (i * 0.382)
        f = V((cos(a), sin(a), 0))
        s = V((-f.y, f.x, 0))
        up = V((0, 0, 1))
        rise = 1.8 - i * 0.12
        reach = U(2.8, 4.1) * (1 - 0.56 * exp(-i * 0.31))

        def point(t):
            return (
                V((lean, 0, h))
                + f * reach * t
                + up * (rise * t + 1.15 * sin(pi * t) - 1.12 * t * t)
                + s * 0.27 * sin(t * 4)
            )

        for j in range(8):
            rod(
                point(j / 8),
                point((j + 1) / 8),
                0.049 * (1 - j / 10),
                "banyan",
                5,
                0.045 * (1 - j / 10),
            )
        m = pick(["blade", "fan", "frond", "broad"]) if i > 5 else "young"
        for j in range(2, 28):
            for k in [-1, 1]:
                t = (j + U(0, 0.6)) / 28
                p = point(t)
                size = (0.14 + 0.57 * sin(pi * t) ** 0.6) * (1 - t * 0.36) * U(0.76, 1.19)
                q = p + (s * k + f * 0.47 - up * (0.53 + 0.36 * t)) * size
                c = (p + q) * 0.5 + up * 0.14
                solid(
                    [p - f * 0.056, p + f * 0.055, c - f * 0.073, c + f * 0.043, q],
                    [(0, 1, 3, 2), (2, 3, 4)],
                    pick([m, m, m, "blade"]),
                )
    for j in range(12):
        oval(
            lean + U(-0.24, 0.24),
            U(-0.23, 0.23),
            h - U(0.1, 0.52),
            0.159,
            0.14,
            0.178,
            pick(["olive", "bark"]),
            7,
            4,
        )


palms = [prototype("Cocos • " + str(i), palm_mesh) for i in range(3)]


def palm(x, y, q=1):
    place(pick(palms), x, y, -0.02, U(0, pi2), q)


def crown(small=False):
    h = U(2.2, 3.13)
    post(0, 0, -0.16, 0.184, h + 0.2, "bark", 10, 0.105)
    for i in range(8):
        a = i * pi / 4
        rod((0, 0, 0.54), (0.37 * cos(a), 0.37 * sin(a), 0), 0.101, "bark", 7, 0.066)
    tone = pick(["frond", "broad", "fan", "green"])
    for j in range(15 if not small else 8):
        a = j * 2.4
        r = U(0.44, 1.67)
        x = cos(a) * r
        y = sin(a) * r
        z = h + 1.76 - 0.5 * r + U(-0.51, 0.51)
        m = pick([tone, tone, "broad", "fan", "frond"])
        mid = (x * 0.5, y * 0.42, h * 0.77)
        rod((0, 0, h * 0.46), mid, 0.1, "bark", 6, 0.064)
        rod(mid, (x, y, z), 0.064, "bark", 6, 0.033)
        oval(x, y, z, 1.01, 1.024, 0.92, m, 11, 7, 0.15)
        for k in range(650 if not small else 18):
            b = U(0, pi2)
            c = U(-1.4, 1.41)
            p = V((x + 1.09 * cos(c) * cos(b), y + 1.09 * cos(c) * sin(b), z + 1.01 * sin(c)))
            d = V((cos(b), sin(b), U(-0.71, 0.87))) * U(0.139, 0.316)
            u = V((-sin(b), cos(b), U(-0.51, 0.58))) * 0.097
            tint = pick([tone, m, "blade", "banyan", "broad"])
            face([p, p + d * 0.53 + u, p + d, p + d * 0.56 - u], tint)
            if not small:
                for ang in [-0.84, 0.91]:
                    v = V((cos(b + ang), sin(b + ang), U(-0.54, 0.63))) * 0.214
                    face(
                        [p, p + v * 0.49 + u * 0.71, p + v, p + v * 0.5 - u * 0.71],
                        pick([tone, m, "blade", "banyan", "broad"]),
                    )


trees = [prototype("Calophyllum " + str(i), crown) for i in range(4)]
lowtrees = [prototype("Grove " + str(i), lambda: crown(True)) for i in range(6)]


def tree(x, y, q=1, far=False, z=-0.06):
    place(pick(lowtrees if far else trees), x, y, z, U(0, pi2), (q, q, q * U(0.82, 1.23)))


def hedge_unit(flower):
    oval(0, 0, 0.52, 0.826, 0.558, 0.492, "green", 17, 11, 0.093)
    for i in range(214):
        a = U(0, pi2)
        b = U(-0.62, 1.45)
        u = V((0.86 * cos(a) * cos(b), 0.61 * sin(a) * cos(b), 0.55 + 0.54 * sin(b)))
        v = u + V((U(-0.16, 0.16), U(-0.13, 0.13), U(0.07, 0.23)))
        w = V((cos(a), sin(a), 0.23)) * 0.057
        face([u, (u + v) * 0.5 + w, v, (u + v) * 0.5 - w], pick(["frond", "blade", "fan", "broad"]))
        if flower and i % 3 == 1:
            for j in range(5):
                p = v + V((0.04 * cos(j * pi2 / 5), 0.04 * sin(j * pi2 / 5), 0.018))
                oval(*p, 0.052, 0.054, 0.051, flower, 5, 3)
            oval(*v, 0.024, 0.024, 0.065, "gold", 6, 3)


hedges = [
    prototype("Hedge " + str(m), lambda: hedge_unit(m)) for m in [None, "hibiscus", "cherry", "iv"]
]


def hedge(x, y, q=1, t=0, a=0, z=0.03):
    place(hedges[t], x, y, z, a, q)


for s in [-1, 1]:
    for x in [15, 28, 56, 76, 127, 148]:
        palm(x * s, -60.65, U(0.91, 1.15))
    for x in [11, 28, 34, 114, 124, 139]:
        tree(x * s, -55, U(1.13, 1.39))
    for j in range(24):
        x = 7.3 + j * 1.27
        hedge(s * x, -50.86, 0.83, 1 if j % 4 == 1 else 0)
        hedge(s * x, -62.1, 1.1, 0)
    for j in range(6):
        x = 27.1 + j * 1.9
        hedge(s * x, -58, U(1, 1.8), pick([0, 1, 1, 3]), z=0.326)
    for x in range(55, 154, 3):
        if 84 < x < 120:
            continue
        hedge(s * x, -60.34, U(1.3, 2.1), 0)
group("61 | Forecourt • flower walk")
part("Stone and terracotta paving")
box(0, -56.77, -0.044, 76, 16.58, 0.163, "pebble")
for x in [-28, -14, 0, 14, 28]:
    for y in [-53.2, -60.4]:
        for r in [2.8, 3.38, 3.87]:
            ribbon(arc(x, y, r, 0, 360, 60), 0.061, 0.126, "brown")
for k in [-1, 1]:
    box(27.5 * k, -56.83, 0.12, 19, 11, 0.17, "coral")
    box(27.5 * k, -56.83, 0.29, 18.46, 10.5, 0.065, "turf")
    for x in [7, 17]:
        for j in range(5):
            for m in range(2):
                box(k * x, -54.16 + j * 0.105, 0.56 + m * 0.066, 2.82, 0.081, 0.066, "wood")
            box(k * x, -53.8, 1.02 + j * 0.115, 2.82, 0.083, 0.083, "wood")
        for u in [-1, 1]:
            box(k * x + u, -53.91, 0.1, 0.086, 0.5, 0.47, "iron")
            box(k * x + u, -53.76, 0.55, 0.07, 0.06, 0.96, "iron")
    for i in range(8):
        for j in range(4):
            x = k * (0.27 + i * 0.51)
            y = -51 - j * 0.52
            z = 0.12 + (3 - j) * 0.194
            box(x, y, 0.12, 0.51, 0.53, z - 0.09, "coral")
            post(x, y, z, 0.161, 0.275, "clay", 10, 0.232)
            post(x, y, z + 0.239, 0.245, 0.057, "terracotta")
            hedge(x, y, (0.31, 0.41, 0.38), 2 if j != 2 else 3, z=z + 0.29)
    tree(6.41 * k, -52.4, 0.76)
    hedge(6.44 * k, -52.2, 1.19, 1)
    for u in [0, 1, 2]:
        x = 22 * k
        if u == 0:
            post(x, -57, 0.341, 3.27, 0.235, "coral", 12)
            post(x, -57, 3.5, 3.54, 0.21, "shell", 12)
            post(x, -57, 3.71, 3.61, 1.88, "terracotta", 12, 0.14)
            for a in seq(0, pi2, 12)[:-1]:
                rod((x + 3.64 * cos(a), -57 + 3.64 * sin(a), 3.74), (x, -57, 5.64), 0.087, "ridge")
                if round(a * 6 / pi) % 2:
                    post(x + 2.77 * cos(a), -57 + 2.77 * sin(a), 0.5, 0.13, 3, "wood")
part("Flagstaff")
for x in [-4.6, 0, 4.6]:
    post(x, -50.13, 0.13, 0.32, 0.46, "stone", 16)
    post(x, -50.13, 0.59, 0.104, 11.86, "metal", 12, 0.045)
    oval(x, -50.13, 12.48, 0.106, 0.103, 0.103, "gold")
group("62 | South entrance • monument")
part("Limestone plinth / sign")
box(0, -137, 0.01, 25, 10, 0.45, "coral")
for s in [-1, 1]:
    post(12.5 * s, -137, 0.02, 5, 0.44, "coral", 32)
    post(12.5 * s, -137, 0.46, 4.64, 0.09, "turf", 32)
    tree(12.3 * s, -136.5, 1.22, False, 0.55)
    for x, y in arc(s * 12.5, -137, 3.97, -91 if s > 0 else 89, 90 if s > 0 else 270, 9):
        hedge(x, y, 1.35, 1, z=0.53)
for i in range(24):
    box(i - 11.5, -142, 0.06, 0.96, 0.24, 0.4, "shell", U(-0.1, 0.1))
oval(4.37, -140.39, 1.65, 3.41, 1.05, 1.81, "lichen", 34, 27, 0.107)
box(4.36, -141.46, 1.061, 5.27, 0.34, 1.46, "stone")
box(4.36, -141.643, 1.12, 5.15, 0.063, 1.35, "coral")
txt("宮 古 空 港", 4.36, -141.714, 1.87, 1.13, "ink", 0, 4.53, thick=0.053)
txt("M I Y A K O   A I R P O R T", 4.36, -141.707, 1.333, 0.232, "slate", 0, 3.96, thick=0.017)
for s in [-1, 1]:
    for z in [1.26, 2.36]:
        rod((4.36 + s * 2.45, -141.674, z), (4.36 + s * 2.45, -141.738, z), 0.039, "metal", 12)
for s in [-1, 1]:
    box(0.87 * s, -140, 0.45, 0.39, 0.45, 6.95, "shell")
for p, q in zip(arc(0, 7.4, 0.87, 0, 180), arc(0, 7.4, 0.87, 0, 180)[1:]):
    span((p[0], -140, p[1]), (q[0], -140, q[1]), 0.45, 0.39, "shell")
box(0, -140, 5.69, 1.41, 0.38, 1.41, "teal")
for r, m, d in [(0.68, "metal", 0.23), (0.58, "iv", 0.25)]:
    rod((0, -140, 6.39), (0, -140 - d, 6.39), r, m, 32)
for i in range(12):
    a = i * pi / 6
    rod(
        (0.44 * cos(a), -140.28, 6.39 + 0.44 * sin(a)),
        (0.53 * cos(a), -140.28, 6.39 + 0.53 * sin(a)),
        0.025,
        "iron",
    )
for x, h in [(-0.24, 0.24), (0.38, 0.15)]:
    rod((0, -140.31, 6.39), (x, -140.31, 6.39 + h), 0.031, "ink")
for j in range(3):
    for x in range(-11, 12, 2):
        hedge(x, -137 + j * 1.42, U(1.2, 2.1), pick([0, 0, 1, 1]), z=0.44)
for k in [-1, 1]:
    for i in range(15):
        x = k * (36 + 10 * i)
        tree(x, -142, U(1, 2.25), True)
        tree(x + U(-2, 2), -135, U(1, 1.75), True)
        palm(x, -131, U(0.76, 1.14))

group("63 | Forecourt • paving, red ixora & seaside grove")
for k, col in [
    ("sandstone", "D0B993"),
    ("ochre", "B66142"),
    ("crema", "EADCC1"),
    ("blush", "D6AD94"),
    ("oyster", "C1B297"),
    ("honey", "C79D73"),
    ("jade", "497344"),
]:
    mat(k, col, 0.72, 0, 10, 0.002)
part("Fan paving • concentric stone setts")


# A non-intersecting pair of concentric patterns at the heart of the plaza.
def fan(x, y, R):
    post(x, y, 0.119, 0.226, 0.014, "ochre", 24)
    for j in range(1, round(R / 0.164)):
        a = 0.07 + j * 0.164
        b = a + 0.155
        n = round(pi2 * (a + b) * 0.5 / 0.27)
        for i in range(n):
            h = pi2 / n
            t = (i + 0.5 * (j % 2)) * h
            color = pick(["crema", "sandstone", "crema", "oyster", "crema", "blush", "sandstone"])
            if j in [4, 17, 20]:
                color = pick(["ochre", "ochre", "honey"])
            points = [
                (x + r * cos(w), y + r * sin(w))
                for r, w in [(a, t), (b, t), (b, t + h * 0.956), (a, t + h * 0.956)]
            ]
            pad(points, 0.119, 0.013 + U(0, 0.0015), color)


for x in [-14, -7, 0, 7, 14]:
    for y in [-53.51, -60.56]:
        fan(x, y, 3.5)
for j in range(39):
    for i in range(67):
        x = -17.83 + i * 0.534 + (j % 2) * 0.267
        y = -64.65 + 0.397 * j
        if (
            min((x - u) ** 2 + (y - v) ** 2 for u in [-14, -7, 0, 7, 14] for v in [-53.51, -60.56])
            < 3.65**2
        ):
            continue
        box(x, y, 0.119, 0.522, 0.386, 0.011, pick(["crema", "sandstone", "blush", "oyster"]))
part("Painted planter kerb")
for s in [-1, 1]:
    box(s * 21.69, -50.53, 0.042, 31.93, 0.44, 0.41, "iv")
    box(s * 21.69, -50.51, 0.449, 31.96, 0.48, 0.044, "coral")
    box(s * 21.69, -51.84, 0.118, 31.96, 2.28, 0.17, "turf")
    box(s * 21.69, -52.91, 0.11, 31.96, 0.15, 0.21, "iv")
    for j in range(24):
        hedge(s * (5.28 + 1.361 * j), -51.86, U(0.93, 1.24), pick([1, 1, 2, 0]), z=0.275)
    for x in [8.64, 13.77, 18.27, 26.71, 31.94, 36.1]:
        palm(x * s, -51.56, U(0.81, 1.23))
    for j in range(11):
        x = s * U(27.61, 34.8)
        y = U(-60.07, -53.3)
        tree(x, y, U(0.78, 1.56), False, 0.28)
    for x in [12.8, 17.35, 28.5, 34.15]:
        tree(x * s, -60.44, U(0.93, 1.32))
    for y in [-59.73, -57.32, -53.57]:
        palm(s * 34.66, min(-53.22, max(-60.29, y)), U(1.07, 1.27))
    for i in range(11):
        x = 23.8 + i * 1.35
        hedge(s * x, -61.23, 1.09, 0, z=0.341)
    for i in range(3):
        for a in [0, pi * 2 / 3, pi * 4 / 3]:
            xx = s * [6.41, 11, 28][i]
            yy = [-52.4, -55, -55][i]
            rod(
                (xx + cos(a) * 0.87, yy + sin(a) * 0.87, 0.127),
                (xx + cos(a) * 0.154, yy + sin(a) * 0.154, 2.44),
                0.043,
                "wood",
            )
        post(xx, yy, 1.93, 0.218, 0.19, "bark", 10)
    # Tile ridges and circular bench in each garden pavilion.
    x = 22 * s
    for j in range(48):
        a = j * pi2 / 48
        rod(
            (x + cos(a) * 3.53, -57 + sin(a) * 3.53, 3.773),
            (x + cos(a) * 0.16, -57 + sin(a) * 0.16, 5.613),
            0.061,
            "sienna",
            7,
        )
    for a in [0, pi]:
        for i in range(8):
            t = a + (i - 4) * pi / 12
            for r in [1.98, 2.09, 2.2, 2.31]:
                span(
                    (x + r * cos(t), -57 + r * sin(t), 1.07),
                    (x + r * cos(t + pi / 12), -57 + r * sin(t + pi / 12), 1.07),
                    0.091,
                    0.061,
                    "wood",
                )
            if i % 2 == 0:
                post(x + 2.16 * cos(t), -57 + 2.16 * sin(t), 0.56, 0.075, 0.49, "iron")
    for a in seq(0, pi2, 6)[:-1]:
        span((x, -57, 3.44), (x + 2.91 * cos(a), -57 + 2.91 * sin(a), 3.44), 0.124, 0.18, "wood")
for x in [-4.6, 0, 4.6]:
    for z in [1.31, 1.55]:
        box(x, -50.246, z, 0.07, 0.13, 0.032, "tin")
    rod((x, -50.31, 1.4), (x, -50.2, 12.39), 0.008, "iv", 5)
    rod((x, -50.31, 1.55), (x, -50.08, 12.39), 0.008, "iv", 5)

mat("road", "565A5B", 0.84, 0, 0.23, 0.019)
mat("drive", "686969", 0.77, 0, 0.29, 0.014)
mat("kerb", "BDBCB1", 0.81, 0, 1.6, 0.012)
for key, h in [
    ("pearl", "F3F3EA"),
    ("jet", "252B34"),
    ("steel", "929BA2"),
    ("honda", "9C3434"),
    ("lagoon paint", "5D9AAB"),
    ("lemon", "F3CC5C"),
]:
    mat(key, h, 0.235, 0.34)


run("vehicles")


group("70 | Road fleet")
cars = [
    prototype("Rental " + m + str(v), lambda: carpaint(m, v))
    for v in [0, 1]
    for m in ["pearl", "steel", "jet", "lagoon paint", "honda"]
]
taxi = prototype("Cab", lambda: carpaint("lemon"))


def car(x, y, a=0, cab=False, z=0.013):
    obj = pick(cars[:3] + cars[:2] + cars[:1] + cars + [cars[5]] * 6)
    place(taxi if cab else obj, x, y, 0.024 if cab else z, a, U(0.88, 1.03))


def bus(x, y):
    # Low-floor city bus with inset twin-leaf doors, wheel arches and destination box.
    part("Island bus", 0.009)

    def skin(levels, color):
        start = len(verts)
        shell_stack(levels, color)
        for j in range(start, len(verts)):
            u, v, h = verts[j]
            verts[j] = (u + x, v + y, h)

    skin(
        [
            (1.176, 5.004, 5.017, 0.241, 0.239),
            (1.246, 5.183, 5.18, 0.242, 0.331),
            (1.264, 5.184, 5.154, 0.251, 1.271),
            (1.237, 5.155, 5.142, 0.232, 1.447),
        ],
        "iv",
    )
    skin(
        [
            (1.25, 5.17, 5.139, 0.219, 1.372),
            (1.244, 5.132, 5.126, 0.23, 2.67),
            (1.196, 5.078, 5.102, 0.254, 2.947),
        ],
        "tinted",
    )
    skin(
        [
            (1.221, 5.118, 5.127, 0.22, 2.851),
            (1.244, 5.12, 5.137, 0.213, 2.998),
            (1.201, 5.07, 5.084, 0.231, 3.14),
            (1.079, 4.934, 4.91, 0.262, 3.236),
        ],
        "render",
    )
    box(x, y, 3.212, 1.94, 4.62, 0.335, "al")
    for s in [-1, 1]:
        u = x + s * 1.275
        for v in [-3.21, 2.781]:
            alloy(x + s * 1.196, y + v, 0.511, 0.485, s, True)
            for a, b in zip(arc(v, 0.51, 0.548, 0, 180, 20), arc(v, 0.51, 0.548, 0, 180, 20)[1:]):
                rod((u, y + a[0], a[1]), (u, y + b[0], b[1]), 0.064, "tyre", 7)
        box(u, y, 1.132, 0.041, 9.87, 0.229, "teal")
        box(u, y, 1.029, 0.042, 9.84, 0.081, "gold")
        box(u, y, 1.359, 0.036, 9.83, 0.057, "metal")
        box(u, y, 2.789, 0.039, 9.911, 0.071, "coal")
        box(u, y, 2.907, 0.046, 9.91, 0.055, "tin")
        for i in range(9):
            v = -4.89 + i * 1.214
            box(u, y + v, 1.409, 0.06, 0.071, 1.41, "coal")
            box(u, y + v, 2.287, 0.05, 1.16 if i < 8 else 0.1, 0.045, "coal")
            if i in (2, 3, 5, 6):
                box(u, y + v, 0.351, 0.03, 0.016, 0.611, "tin")
                box(u + s * 0.019, y + v + 0.273, 0.849, 0.026, 0.147, 0.054, "metal")
        for j in range(13):
            box(u, y - 4.503, 0.393 + j * 0.042, 0.052, 0.772, 0.021, "slate")
        for v in [-4.776, -2.336, 2.04, 4.31]:
            box(u, y + v, 0.754, 0.091, 0.137, 0.055, "indicator")
        for j in range(13):
            box(x + 0.973 * s, y - 1.93 + j * 0.286, 3.252, 0.046, 0.044, 0.205, "iron")
        if s == -1:
            for v in [-0.89, 4.107]:
                for k in [-1, 1]:
                    w = y + v + k * 0.307
                    box(u - 0.026, w, 0.347, 0.057, 0.607, 2.41, "grille")
                    for h, d in [(0.514, 0.596), (1.366, 1.234)]:
                        box(u - 0.068, w, h, 0.033, 0.506, d, "window shade")
                    box(u - 0.086, w, 1.134, 0.027, 0.59, 0.127, "teal")
                box(u - 0.084, y + v, 0.302, 0.043, 1.34, 0.064, "al")
                for k in [-1, 1]:
                    box(u - 0.074, y + v + 0.63 * k, 0.347, 0.044, 0.044, 2.39, "al")
        else:
            box(u, y + 0.273, 0.241, 0.048, 4.88, 0.089, "tin")
        box(x + s * 0.81, y + 5.187, 0.719, 0.43, 0.083, 0.269, "grille")
        for k in [-1, 1]:
            rod(
                (x + s * 0.811 + k * 0.091, y + 5.229, 0.849),
                (x + s * 0.811 + k * 0.091, y + 5.266, 0.849),
                0.071,
                "lens",
                12,
            )
        box(x + s * 0.886, y + 5.243, 1.014, 0.302, 0.045, 0.077, "indicator")
        rod((x + 1.072 * s, y + 4.931, 2.81), (x + 1.55 * s, y + 5.48, 2.818), 0.036, "coal")
        rod((x + 1.55 * s, y + 5.48, 2.818), (x + 1.55 * s, y + 5.48, 2.214), 0.028, "coal")
        box(x + 1.55 * s, y + 5.452, 2.07, 0.233, 0.11, 0.403, "coal")
        box(x + 1.55 * s, y + 5.386, 2.094, 0.185, 0.028, 0.342, "rim")
        box(x + 1.109 * s, y - 5.118, 0.457, 0.172, 0.163, 0.882, "enamel red")
        for z, m in [(0.568, "lens"), (0.719, "indicator"), (0.927, "lens")]:
            box(x + 1.109 * s, y - 5.209, z, 0.162, 0.026, 0.088, m)
        txt(
            "宮古島   空港バス",
            x + 1.32 * s,
            y + (1.49 if s == -1 else 0.48),
            1.245,
            0.246,
            "iv",
            s * pi / 2,
            2.94,
        )
        rod((x + s * 0.17, y + 5.211, 1.43), (x + 0.88 * s, y + 5.195, 1.64), 0.021, "grille")
        rod((x + s * 0.94, y + 5.2, 1.662), (x + s * 0.223, y + 5.21, 1.583), 0.015, "coal")
    box(x, y + 5.147, 2.398, 2.17, 0.119, 0.421, "grille")
    txt("宮古空港", x, y + 5.224, 2.616, 0.307, "amber", pi, 1.58)
    box(x, y + 5.181, 0.526, 1.021, 0.131, 0.523, "iron")
    for i in range(4):
        box(x, y + 5.253, 0.623 + i * 0.104, 0.946, 0.037, 0.031, "metal")
    box(x, y + 5.28, 0.459, 0.466, 0.061, 0.205, "teal")
    box(x, y + 5.18, 1.407, 0.052, 0.048, 1.01, "coal")
    for k in [-1, 1]:
        for i in range(4):
            box(x + k * 0.921, y - 5.171, 2.3 + i * 0.125, 0.129, 0.041, 0.054, "metal")
    box(x, y - 5.164, 2.385, 1.26, 0.087, 0.372, "coal")
    txt("宮古空港", x, y - 5.221, 2.574, 0.227, "amber", width=1.023)
    box(x, y - 5.157, 1.402, 1.91, 0.081, 0.107, "teal")
    for i in range(7):
        box(x, y - 5.153, 0.75 + i * 0.084, 1.669, 0.079, 0.048, "tin")
    box(x, y - 5.151, 0.451, 0.461, 0.123, 0.224, "teal")
    box(x, y - 5.157, 0.333, 2.182, 0.144, 0.108, "al")


def streetlight(x, y, k=1):
    post(x, y, 0.01, 0.291, 0.54, "cement")
    post(x, y, 0.54, 0.124, 7.86, "metal", 10, 0.076)
    for a, b in zip(arc(0, 0, 1.4, 0, 90, 10), arc(0, 0, 1.4, 0, 90, 10)[1:]):
        rod(
            (x, y + k * (1.4 - a[0]), 8.4 + a[1]),
            (x, y + k * (1.4 - b[0]), 8.4 + b[1]),
            0.074,
            "metal",
        )
    oval(x, y + k * 1.69, 9.8, 0.26, 0.68, 0.141, "tin")
    oval(x, y + k * 1.69, 9.72, 0.21, 0.55, 0.098, "iv")


def arrow(x, y, a):
    box(x, y, 0.032, 0.21, 2.92, 0.011, "chalk", a)
    face(
        [
            (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a), 0.048)
            for u, v in [(-0.67, 0.61), (0, 2.24), (0.67, 0.61), (0, 1.21)]
        ],
        "iv",
    )


for x in [-62, -51, -30, -23, -14, 23, 30, 51, 66]:
    car(x, -41.52, -pi / 2, False)
for i in range(6):
    car(54 + i * 5.17, -53.96, -pi / 2, True)
group("71 | Drop-off and bus stops")
part("Curb return")
box(0, -44.29, -0.073, 373, 12.51, 0.089, "road")
box(0, -35.61, -0.064, 142, 7.05, 0.191, "paving")
box(0, -38.99, 0.126, 142, 0.32, 0.047, "kerb")
for y in [-39.65, -49.56]:
    box(0, y, 0.023, 371, 0.154, 0.008, "iv")
for x in range(-174, 177, 6):
    box(x, -44.81, 0.021, 3, 0.122, 0.012, "iv")
    if x % 24 == 0:
        arrow(x, -42.7, -pi / 2)
for k in [-1, 1]:
    for j in range(16):
        box(k * 41.85, -39.62 - j * 0.691, 0.043, 5.6, 0.376, 0.013, "chalk")
    for x in [36.54, 47.21]:
        post(x * k, -38.47, 0.12, 0.11, 0.96, "metal")
        post(x * k, -38.47, 1.07, 0.119, 0.061, "gold")
    for j in range(12):
        u = k * (6.1 + 4.8 * j)
        post(u, -38.56, 0.127, 0.097, 0.86, "metal")
        post(u, -38.56, 0.91, 0.104, 0.071, "iv")
    for x in [18, 54, 81, 147]:
        streetlight(x * k, -50.67)
for x, name in [
    (-60, "一般車"),
    (-29, "出発口   Departures"),
    (12, "タクシー   TAXI"),
    (53, "路線バス   BUS"),
]:
    box(x, -38.59, 3.3, 5.81, 0.18, 0.78, "teal")
    txt(name, x, -38.71, 3.68, 0.42, "display", 0, 4.82)
    for k in [-1, 1]:
        post(x + k * 2.37, -38.59, 4.08, 0.036, 0.65, "metal")
    post(x - 2.6, -38.31, 0.13, 0.056, 2.54, "metal")
    box(x - 2.6, -38.33, 1.12, 0.73, 0.16, 1.63, "render")
    box(x - 2.6, -38.44, 2.04, 0.61, 0.08, 0.57, "blue")
    for i in range(8):
        box(x - 2.6, -38.42, 1.24 + i * 0.083, 0.52, 0.054, 0.018, "slate")
box(98, -58.07, 0.008, 26.6, 15.16, 0.019, "drive")
box(65.47, -55, -0.037, 39.86, 9.27, 0.064, "drive")
for u in [91, 97, 103]:
    bus(u, -57.26)
    for k in [-1, 1]:
        box(u + k * 2.07, -57.86, 0.03, 0.124, 11.91, 0.008, "iv")
    for s in [-1, 1]:
        box(u + s * 0.754, -61.12, 3.175, 0.174, 1.01, 0.116, "al")
    for k in [-1, 1]:
        box(u, -57.26 + k * 3.82, 3.216, 1.43, 1.12, 0.216, "al")
        for j in range(7):
            box(u, -57.26 + k * 3.82 + j * 0.114 - 0.342, 3.43, 1.04, 0.057, 0.021, "iron")
part("Covered walk")
box(0, -68, -0.065, 209, 5.77, 0.191, "kerb")
for s in [-1, 1]:
    box(s * 41.85, -59, -0.061, 5.76, 18, 0.191, "paving")
    for j in [-1, 1]:
        box(s * 41.85 + j * 2.79, -59, 0.13, 0.182, 18, 0.04, "iv")
    for j in [-1, 1]:
        box(s * 52, -68.1 + j * 2.82, 0.131, 104, 0.14, 0.032, "iv")
    for x in [2.4, 19.76, 64.4]:
        for i in range(4):
            u = s * (x + i * 0.72)
            box(u, -36, 0.14, 0.58, 1.04, 0.092, "metal")
            for k in [-1, 1]:
                post(u + 0.269 * k, -36, 0.21, 0.027, 0.76, "metal")
                rod((u + 0.269 * k, -36, 0.93), (u + 0.269 * k, -35.63, 1.1), 0.026, "metal")
                rod((u + 0.269 * k, -35.63, 1.1), (u - 0.269 * k, -35.63, 1.1), 0.025, "metal")
                for y in [-36.4, -35.65]:
                    rod((u + 0.22 * k, y, 0.217), (u + 0.28 * k, y, 0.217), 0.084, "iron")
            box(u, -36, 0.77, 0.54, 0.46, 0.17, "tin")
group("72 | Public parking")
part("Roads and boundary")
box(0, -99, -0.078, 375, 58, 0.098, "drive")
for k in [-1, 1]:
    box(k * 185, -79, -0.07, 11, 71, 0.094, "road")
    box(k * 140, -61, -0.066, 91, 21, 0.071, "drive")
    box(k * 21, -133, -0.071, 11, 21, 0.088, "road", -0.25 * k)
    for j in range(3):
        pt = arc(k * 171, -108, 14 - j * 0.25, -90 if k == 1 else -180, 0 if k == 1 else -90)
        ribbon(pt, 0.119, 0.033, "iv")
    for x in [24, 62, 100, 138, 170]:
        streetlight(k * x, -119, 1)
        streetlight(k * x, -75, -1)
    for y in [-84, -102, -120]:
        arrow(181 * k, y, 0 if k > 0 else pi)
    for x in [47, 89, 131, 163]:
        arrow(k * x, -122, pi / 2)
        arrow(k * x, -73, -pi / 2)
for i in range(16):
    box(-170 + i * 22.3, -121, 0.024, 6.2, 0.122, 0.008, "iv")
part("Stalls • 400")
count = 0
for x0 in [-166, -132, -98, -64, -30, 6, 40, 74, 108, 142]:
    for j in range(10):
        x = x0 + 2.58 * j
        for i, y in enumerate([-79.6, -92, -97.9, -110.21]):
            k = 1 if i in [0, 2] else -1
            for v in [-1, 1]:
                box(x + v * 1.26, y, 0.027, 0.086, 5.23, 0.006, "chalk")
                box(x + 0.476 * v, y + 1.83 * k, 0.02, 0.67, 0.21, 0.127, "kerb")
            box(x, y + 2.58 * k, 0.027, 2.54, 0.102, 0.006, "iv")
            if x0 in [-64, 40] and j < 3 and i == 0:
                box(x, y, 0.036, 2.34, 4.9, 0.007, "blue")
                ribbon(arc(x, y, 0.64, 0, 360), 0.103, 0.046, "chalk")
                txt("P", x, y, 0.051, 1.35, "chalk", 0, 0.73, True)
            if random.random() < 0.756:
                car(
                    x + U(-0.123, 0.123),
                    y - 0.11 * k + U(-0.082, 0.082),
                    (pi if k < 0 else 0) + U(-0.027, 0.027),
                    False,
                    0.04 if x0 in [-64, 40] and j < 3 and i == 0 else 0.017,
                )
            count += 1
    for y in [-85.8, -104.1]:
        arrow(x0 + 10, y, pi / 2 if y < -100 else -pi / 2)
assert count == 400
C["Stalls"] = count
for i in range(10):
    x = -169 + i * 34
    box(x, -96, 0.026, 3.2, 35, 0.135, "kerb")
    box(x, -96, 0.161, 2.88, 34.79, 0.051, "turf" if "turf" in palette else "olive")
    post(x, -94, 0.19, 0.095, 2.71, "metal")
    box(x, -94, 2.31, 1.1, 0.16, 1.1, "teal")
    txt("ABCDEFGHIJ"[i], x, -94.1, 2.85, 1, "chalk")
    for y in [-80, -86, -100, -108]:
        if "trees" in globals():
            place(trees[(i + y) % 4], x, y, 0.16, U(0, pi2), (0.57, 0.64, 0.71))
        else:
            post(x, y, 0.17, 0.082, 2.84, "brown")
for x in [-41.85, 41.85]:
    for j in range(9):
        box(x, -71.39 - j * 0.587, 0.046, 4, 0.31, 0.012, "iv")
part("Parking gate")
for s in [-1, 1]:
    x = s * 20.12
    box(x, -128, 0.08, 2.17, 6.78, 0.26, "kerb")
    box(x, -128, 0.31, 1.76, 3.28, 2.83, "iv")
    glazing(x, -128, 1.21, 3.31, 1.44, pi / 2, 1.6, "smoke")
    box(x, -128, 3.16, 7, 5.01, 0.36, "teal")
    for k in [-1, 1]:
        box(x + 1.22 * k, -127, 0.1, 0.62, 0.63, 1.49, "orange")
        if s * k > 0:
            box(x + 2.89 * k, -127, 1.33, 3.21, 0.116, 0.134, "iv")
        else:
            box(x + 1.61 * k, -127, 1.34, 0.133, 0.116, 2.01, "iv")
        for i in range(5):
            if s * k > 0:
                box(x + k * (1.62 + i * 0.61), -127, 1.32, 0.31, 0.14, 0.17, "cherry")
            else:
                box(x + k * 1.61, -127, 1.45 + i * 0.383, 0.15, 0.14, 0.19, "cherry")
    txt("P    駐車場", x, -130.54, 3.34, 0.28, "display", 0, 3.12)
group("73 | Airport approach roads")
part("Prefectural road and roundabout")


def approach_lane(pts, w, m, z):
    start = len(verts)
    ribbon(pts, w, 0, m)
    for i in range(start, len(verts)):
        x, y, _ = verts[i]
        verts[i] = (x, y, land(x + offset.x, y + offset.y) + z)


path = [
    (-1100, -43),
    (-1012, -48),
    (-880, -51),
    (-646, -66),
    (-491, -68),
    (-348, -109),
    (-271, -146),
    (-203, -161),
    (-128, -166),
    (0, -166),
    (150, -166),
    (291, -172),
    (419, -192),
    (677, -276),
    (1040, -429),
]
path = interp(path, 7.5)
approach_lane(path, 21, "road", 0.146)
for y in [-9.9, -0.16, 0.16, 9.9]:
    approach_lane([(u, v + y) for u, v in path], 0.164, "iv" if abs(y) > 1 else "gold", 0.161)
for p, q in zip(path[::2], path[1::2]):
    a, b = V(p), V(q)
    n = ceil((b - a).length / 10)
    for j in range(n):
        for d in [-5, 5]:
            approach_lane(
                [a.lerp(b, j / n) + V((0, d)), a.lerp(b, (j + 0.72) / n) + V((0, d))],
                0.143,
                "iv",
                0.184,
            )
south = interp([(0, -151), (0, -170), (-51, -327), (-72, -511), (-87, -1047), (-151, -1921)], 5)
approach_lane(south, 15, "road", 0.159)
for u in [-7, 0.1, 7]:
    approach_lane([(x + u, y) for x, y in south], 0.15, "iv" if abs(u) > 1 else "gold", 0.187)
box(0, -147.29, -0.04, 47, 14, 0.058, "road")
box(0, -133.61, -0.042, 42.33, 13.54, 0.052, "drive")
for s in [-1, 1]:
    box(s * 20.67, -137, -0.04, 11.8, 21, 0.056, "drive")
for s in [-1, 1]:
    ribbon(
        [(x * s, y) for x, y in [(10, -160), (13, -150), (22, -139), (29, -131), (40, -124)]],
        10,
        0.004,
        "road",
    )
    for x in range(36, 270, 38):
        streetlight(x * s, -153, -1)
    for i in range(8):
        box(s * 29, -175 + i * 2.43, 0.022, 5.01, 1.13, 0.007, "iv")
    for i in range(9):
        car(s * (44 + i * 12.2 + U(-3, 3)), -166 + s * pick([2.56, 7.2]), pi / 2 * s, z=0.003)
    for i in range(7):
        box(s * 5.32, -182 - i * 0.84, 0.019, 4.91, 0.39, 0.01, "chalk")
    post(s * 24.2, -150, 0.01, 0.077, 1.87, "metal")
    box(s * 24.2, -150, 1.12, 0.2, 1.1, 0.51, "blue")
    box(s * 24, -150, 1.64, 0.24, 1.14, 0.07, "iv")
for u in [-18, 18]:
    post(u, -151, 0.01, 0.151, 6.39, "metal")
    box(u, -151, 4.97, 6.26, 0.2, 1.47, "blue")
    txt("宮古空港    Miyako Airport", u, -151.13, 5.69, 0.54, "chalk", 0, 5.79)

group("74 | Staff parking & service entries")
part("Staff lots")
for x, w, y in [(-98, 33, -22), (-88, 28, 8), (82, 14, -21), (132, 29, -27), (167, 34, -26)]:
    box(x, y, -0.014, w, 17, 0.039, "drive")
    n = int((w - 1) / 2.72)
    for k in [-1, 1]:
        for i in range(n):
            u = x + (i - n / 2) * 2.72
            box(u, y + k * 5.76, 0.026, 0.11, 5, 0.011, "iv")
            a = u + 1.36
            blocked = (x == 132 and k > 0 and abs(a - 130) < 4.44) or (
                x == 167 and k > 0 and abs(a - 158) < 4.51
            )
            if random.random() < 0.69 and not blocked:
                car(u + 1.36, y + k * 5.63, 0 if k > 0 else pi, z=0.022)
        box(x, y + 8.32 * k, 0.023, w, 0.17, 0.143, "kerb")
    box(x, y, 0.033, w, 0.113, 0.009, "gold")
for x in [-192, -122, -70, 73, 104, 158, 195]:
    box(x, -17.7, -0.071, 7.2, 46.9, 0.077, "road")
    for k in [-1, 1]:
        box(x + 3.19 * k, -18, 0.012, 0.126, 39, 0.013, "iv")
for s in [-1, 1]:
    box(173 * s, -42.5, -0.074, 58, 9, 0.093, "drive")
    box(189 * s, -96, -0.078, 9.8, 112.4, 0.097, "road")
    for y in [-67, -82, -98, -116]:
        streetlight(194 * s, y)
part("Compound markings")
for x in [81, 102, 116, 147, 177, 199]:
    box(x, 24, 0.01, 0.114, 16, 0.017, "iv")
for y in [27, 19.96]:
    box(144, y, 0.013, 120, 0.127, 0.014, "iv")
for i in range(15):
    box(98 + i * 7.1, 23.66, 0.014, 3, 0.16, 0.012, "iv")
for x in [-103, 79]:
    box(x, 12, 0.03, 4.21, 4.77, 2.94, "render")
    glazing(x, 9.54, 1.15, 4, 1.26, 0, 1.21, "smoke")
    box(x, 12, 2.94, 5.4, 5.42, 0.29, "tin")
    post(x + 2.98, 12, 0.04, 0.185, 1.35, "gold")
    box(x + 5.65, 12, 1.18, 5.36, 0.15, 0.18, "iv")
    for j in range(7):
        box(x + 3.28 + 0.72 * j, 12, 1.17, 0.31, 0.19, 0.21, "cherry")

group("75 | Arcade • passenger services")
part("Ceiling, purlins and protection rails", 0.004)
for x in [i * s for s in [-1, 1] for i in range(2, 104, 5)]:
    box(x, -68.09, 3.49, 0.123, 5.45, 0.146, "metal")
    for v in [-70.36, -65.84]:
        if abs(x) == 42:
            continue
        post(x + 0.218, v, 0.13, 0.059, 3.34, "al")
        for j in [0.432, 2.23, 3.02]:
            post(x + 0.218, v, j, 0.071, 0.052, "tin")
    for k in [-1, 1]:
        span((x, -68.09, 4.62), (x, -68.09 + 2.64 * k, 3.31), 0.147, 0.19, "render")
        if abs(x) != 42:
            span((x, -68.09 + 2.23 * k, 2.52), (x, -68.09 + 1.31 * k, 3.32), 0.181, 0.159, "iv")
    box(x, -68.06, 3.185, 1.57, 0.297, 0.127, "tin")
    box(x, -68.06, 3.163, 1.46, 0.244, 0.06, "led")
    if abs(x) % 10 == 2:
        area(x, -68.04, 3.02, 3.2, 1.01, 54)
for k in [-1, 1]:
    for t in [0.752, 1.402, 2.06, 2.75]:
        box(0, -68.1 + t * k, 4.68 - t * 0.531, 207.93, 0.104, 0.122, "iv")
    box(0, -68.1 + 2.72 * k, 3.246, 208, 0.177, 0.137, "al")
    box(0, -68.1 + 2.72 * k, 3.07, 208, 0.099, 0.044, "stone")
    for j in range(16):
        x = k * (2 + 5 * j)
        if 36 < abs(x) < 49 or abs(x) < 5:
            continue
        for v in [-70.36, -65.84]:
            if v < -68 and j % 3:
                continue
            for z in [0.27, 0.85]:
                rod((x, v, z), (x + k * 4.98, v, z), 0.037, "metal")
            post(x + k * 2.5, v, 0.13, 0.039, 0.724, "metal")
        if j % 4 == 1:
            x += 2.48 * k
            for v in range(5):
                box(x, -65.978 - v * 0.082, 0.547, 3.34, 0.076, 0.068, "wood")
                box(x, -65.94, 0.75 + v * 0.083, 3.34, 0.064, 0.076, "wood")
            for h in [-1.45, 0, 1.45]:
                box(x + h, -66.14, 0.125, 0.07, 0.49, 0.429, "slate")
                box(x + h, -65.93, 0.523, 0.062, 0.08, 0.59, "slate")
for i in range(-100, 101):
    box(i, -68, 0.127, 0.009, 5.53, 0.005, "stone")
for i in range(6):
    box(0, -70.5 + i, 0.127, 207.98, 0.009, 0.005, "stone")
for i in [-1, 1]:
    u = 41.85 * i
    for j in range(5):
        box(u + (j - 2) * 0.055, -58.98, 0.134, 0.032, 17.92, 0.008, "gold")
    for y in [-49.86, -65.8]:
        for j in range(7):
            for k in range(6):
                post(u - 0.216 + j * 0.093, y - 0.202 + k * 0.089, 0.132, 0.027, 0.017, "gold", 8)
    for y in [-62, -54, -43]:
        box(u, y, 4.34, 1.83, 0.341, 0.09, "tin")
        box(u, y, 4.301, 1.71, 0.302, 0.056, "led")
    x = i * 32.21
    for y in [-70.38, -65.84]:
        box(x, y, 2.32, 3.63, 0.154, 0.61, "teal")
        txt("↑   旅客ターミナル   Terminal", x, y - 0.086, 2.62, 0.29, "display", 0, 3.11)
        txt("P   駐車場   Parking", x, y + 0.086, 2.62, 0.307, "display", pi, 2.81)
        for k in [-1, 1]:
            post(x + k * 1.22, y, 2.911, 0.022, 0.491, "iron")
    for j in [0, 1]:
        x = i * (51.54 + j * 1.3)
        box(x, -66.124, 0.135, 1.175, 0.804, 1.892, "render" if j else "cherry")
        box(x, -66.539, 0.264, 1.134, 0.047, 1.682, "iv")
        box(x, -66.589, 0.484, 0.91, 0.086, 0.23, "iron")
        box(x, -66.596, 1.017, 1.044, 0.094, 0.886, "led")
        for k in range(3):
            box(x, -66.681, 0.992 + 0.29 * k, 1.06, 0.141, 0.039, "metal")
            for n in range(10):
                v = x - 0.451 + 0.1 * n
                post(
                    v,
                    -66.703,
                    1.048 + 0.29 * k,
                    0.041,
                    0.141,
                    pick(["teal", "blue", "green", "cherry", "orange", "gold"]),
                )
                post(v, -66.703, 1.189 + 0.29 * k, 0.023, 0.044, "iv")
                rod((v, -66.758, 1.024 + 0.29 * k), (v, -66.784, 1.024 + 0.29 * k), 0.018, "blue")
        box(x + 0.367, -66.596, 0.764, 0.27, 0.048, 0.181, "slate")
        box(x + 0.359, -66.624, 0.807, 0.109, 0.024, 0.055, "amber")
    # Recessed signs and ticket validators on both parking islands.
    x = i * 20.12
    for k in [-1, 1]:
        glazing(x + 0.886 * k, -128, 1.15, 2.86, 1.51, pi / 2, 0.89, "navy")
        box(x + 0.989 * k, -128, 1.124, 0.24, 2.941, 0.067, "al")
        box(x + 1.22 * k, -127.337, 0.726, 0.55, 0.057, 0.76, "slate")
        box(x + 1.22 * k, -127.375, 1.12, 0.378, 0.042, 0.21, "window shade")
        box(x + 1.22 * k, -127.404, 0.919, 0.275, 0.041, 0.042, "coal")
        post(x + k * 1.22, -127, 1.59, 0.077, 0.129, "stop")
        post(x + k * 3.05, -130.12, 0.07, 0.07, 2.83, "iron")
        box(x + k * 3.05, -130.12, 2.335, 0.652, 0.198, 0.559, "coal")
        rod(
            (x + k * 3.05, -130.21, 2.6),
            (x + k * 3.05, -130.272, 2.6),
            0.167,
            "go" if i * k < 0 else "stop",
            24,
        )
        box(x + k * 3.05, -130.12, 2.917, 0.786, 0.67, 0.053, "al")
    for y in [-129.671, -126.328]:
        glazing(x, y, 1.19, 1.63, 1.47, 0, 0.781, "navy")
    box(x, -128, 3.53, 7.129, 5.142, 0.084, "al")

run("verge")

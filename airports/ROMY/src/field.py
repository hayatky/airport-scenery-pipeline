for a in [
    ("bitumen", "545459", 0.83, 0, 0.077, 0.012),
    ("pale asphalt", "727374", 0.88, 0, 0.116, 0.011),
    ("mastic", "393A3E", 0.76, 0, 0.16, 0.008),
    ("runway paint", "F3F0DB", 0.77, 0, 2, 0.006),
    ("rubber", "39383B", 0.9, 0, 1.34, 0.009),
    ("mark", "F7BD32", 0.6, 0, 0.61, 0.008),
    ("verge", "7C884A", 0.95, 0, 0.067, 0.073),
    ("strip", "869448", 0.97, 0, 0.064, 0.063),
    ("mown", "979F5D", 0.95, 0, 0.059, 0.064),
    ("concrete A", "B5B0A4", 0.83, 0, 0.24, 0.01),
    ("concrete B", "A7A69F", 0.83, 0, 0.21, 0.013),
    ("concrete C", "B1ACA6", 0.83, 0, 0.23, 0.011),
    ("concrete D", "A9A399", 0.8, 0, 0.185, 0.013),
]:
    mat(*a)


def plane(x1, x2, y1, y2, z, m):
    face([(x1, y1, z), (x2, y1, z), (x2, y2, z), (x1, y2, z)], m)


def strip(a, b, l, r, h, m):
    cuts = [a] + [x for x, z in profile if a < x < b] + [b]
    for i, j in zip(cuts, cuts[1:]):
        plane(i, j, l, r, h, m)


def beacon(x, y, z, c, r=0.096):
    # Flange and breakaway stem, with the base buried into the surface.
    post(x, y, -0.13, 0.248, 0.127 + z, "cement", 12)
    post(x, y, z - 0.01, 0.155, 0.046, "iron", 12)
    post(x, y, z + 0.036, 0.097, 0.041, "gold", 10)
    for t in range(4):
        post(
            x + 0.126 * cos(t * pi / 2),
            y + 0.126 * sin(t * pi / 2),
            z + 0.035,
            0.013,
            0.016,
            "al",
            6,
        )
    post(x, y, z + 0.072, 0.039, 0.163, "gold", 10)
    post(x, y, z + 0.114, 0.044, 0.016, "iron", 10)
    post(x, y, z + 0.23, r + 0.018, 0.036, "gold", 12)
    post(x, y, z + 0.263, r + 0.009, 0.011, "tin", 24)
    post(x, y, z + 0.274, r + 0.004, 0.004, "coal", 20)
    for i in range(5):
        q = 0.278 + 0.0114 * i
        post(x, y, z + q, r * (1.023 - i * 0.019), 0.0114, "glass", 24, r * (0.945 - i * 0.019))
    post(x, y, z + 0.215, 0.087, 0.015, "metal", 16, 0.106)
    post(x, y, z + 0.173, 0.042, 0.042, "gold", 16, 0.092)
    for i in range(8):
        a = i * pi / 4
        post(x + 0.073 * cos(a), y + 0.073 * sin(a), z + 0.077, 0.009, 0.011, "iron", 6)
    post(x, y, z + 0.262, 0.902 * r, 0.073, c, 24, r * 0.841)
    post(x, y, z + 0.335, r * 0.91, 0.04, c, 24, 0.049)
    post(x, y, z + 0.333, r * 0.924, 0.004, "metal", 24)
    post(x, y, z + 0.375, 0.05, 0.007, "iv", 10)


def inset_light(x, y, k, m):
    post(x, y, -0.072, 0.203, 0.08, "iron", 28)
    post(x, y, 0.008, 0.183, 0.011, "metal", 28, 0.167)
    post(x, y, 0.019, 0.129, 0.009, "tin", 22, 0.114)
    for i in range(8):
        a = i * pi / 4
        post(x + 0.151 * cos(a), y + 0.151 * sin(a), 0.019, 0.009, 0.004, "iron", 6)
    box(x + k * 0.063, y, 0.026, 0.07, 0.153, 0.01, "iron")
    box(x + k * 0.073, y, 0.034, 0.037, 0.128, 0.009, m)
    for side in [-1, 1]:
        box(x + 0.033 * k, y + side * 0.085, 0.026, 0.114, 0.014, 0.015, "al")


def stripe(path, w, z, m="mark", outline=False):
    if outline:
        ribbon(path, w + 0.18, z - 0.003, "mastic")
    ribbon(path, w, z, m)


group("40 | RWY 04–22", 0, 0)
part("RWY • 2000 x 45")
strip(-1000, 1000, -22.5, 22.5, 0, "bitumen")
part("Shoulders & end pads")
for k in [-1, 1]:
    strip(-1000, 1000, k * 22.5, k * 30, -0.002, "pale asphalt")
    strip(k * 1030 - 30, k * 1030 + 30, -30, 30, -0.004, "mastic")
    face(
        [(k * x, y, 0.003) for x, y in [(900, -22.48), (935, -41), (1000, -41), (1000, -22.48)]],
        "bitumen",
    )
    for x in [1010, 1035]:
        for s in [-1, 1]:
            stripe([(k * x, 0), (k * (x + 18), s * 21)], 0.94, 0.012)
    for x in [1005, 1025, 1045, 1060]:
        for s in [-1, 1]:
            beacon(k * x, 29 * s, 0, "stop")
    for t in range(3):
        beacon(k * (950 + 21 * t), -41, 0.01, "taxi")
    stripe([(k * 900, -22), (k * 935, -40.23), (k * 999, -40.23)], 0.27, 0.012)
part("White runway markings")
white = "runway paint"
for s in [-1, 1]:
    for a, b in [(-1000, -236), (-204, -16), (16, 1000)] if s < 0 else [(-1000, 1000)]:
        strip(a, b, s * 22 - 0.45, s * 22 + 0.45, 0.018, white)
for i in range(-15, 16):
    strip(i * 60 - 15, i * 60 + 15, -0.46, 0.46, 0.02, white)
for k in [-1, 1]:
    for s in [-1, 1]:
        for i in range(6):
            y = s * (2.65 + 3.22 * i)
            strip(k * 977.5 - 15, k * 977.5 + 15, y - 0.91, y + 0.91, 0.021, white)
        for d, n in [(150, 3), (450, 2), (600, 1), (750, 1)]:
            for i in range(n):
                y = s * (10.2 + 3.1 * i)
                x = k * (1000 - d)
                strip(x - 11.25, x + 11.25, y - 0.91, y + 0.91, 0.021, white)
        x = k * (1000 - 329)
        strip(x - 27, x + 27, s * 11.35 - 3, s * 11.35 + 3, 0.021, white)
    strip(k * 998 - 1.25, k * 998 + 1.25, -22.5, 22.5, 0.023, white)

    # numeral outlines in a 6 x 18 m box
    def paint(points, cx):
        face([(k * (946 - v), k * (u + cx), 0.026) for u, v in points], white)

    def rect(x, y, w, h, c):
        paint([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c)

    if k == -1:
        for u in [0, 4.5]:
            rect(u, 1.1, 1.5, 15.8, -7.65)
        for v in [0, 16.5]:
            rect(0.65, v, 4.7, 1.5, -7.65)
        rect(3.84, 0, 1.5, 18, 1.59)
        rect(0, 4.9, 6.5, 1.45, 1.59)
        paint([(0, 6.2), (3.85, 18), (5.1, 18), (1.48, 6.2)], 1.59)
    else:
        for c in [-7.65, 1.65]:
            rect(0, 0, 6, 1.5, c)
            rect(0, 1.5, 1.5, 2.6, c)
            rect(0, 16.5, 6, 1.5, c)
            rect(0, 13.9, 1.5, 2.6, c)
            rect(4.5, 11.9, 1.5, 4.6, c)
            paint([(0, 4.1), (4.5, 12.1), (6, 12.1), (1.5, 4.1)], c)
part("Rubber deposits / wheel tracks")
for s in [-1, 1]:
    for j in range(890):
        x = s * U(430, 839)
        y = random.gauss(pick([-3.2, 3.2]), 1.27)
        d = U(3, 102)
        strip(
            x - d / 2,
            x + d / 2,
            y,
            y + U(0.021, 0.148),
            U(0.004, 0.015),
            pick(["rubber", "rubber", "mastic", "bitumen"]),
        )
    for j in range(120):
        x = U(-860, 860)
        y = U(-21, 21)
        stripe(
            [(x, y), (x + U(2, 6), y + U(-0.41, 0.41)), (x + 8, y + U(-0.4, 0.4))],
            0.027,
            0.007,
            "mastic",
        )
group("41 | T1 and T2", 0, 0)
for x, name in [(0, "T1"), (-220, "T2")]:
    part(name + " • 230 x 30")
    ys = seq(-252.5, -22.5, 32)
    for u, v in zip(ys, ys[1:]):
        plane(x - 15, x + 15, u, v, 0.002, "pale asphalt")
        for s in [-1, 1]:
            plane(x + s * 15, x + s * 19, u, v, -0.016, "bitumen")
    for s in [-1, 1]:
        for y, ang in [(-52.5, 90), (-222.5, -90)]:
            if ang < 0 and ((x == 0 and s == 1) or (x < 0 and s == -1)):
                continue
            p = [(x + s * 15, y + copysign(30, ang))] + [
                (x + s * (45 - 30 * cos(radians(t))), y + 30 * sin(radians(t)))
                for t in seq(0, ang, 24)
            ]
            for a, b in zip(p[1:], p[2:]):
                face([(*p[0], 0.003), (*a, 0.003), (*b, 0.003)], "pale asphalt")
        for d in [14, 14.42]:
            line = [(x + s * d, y) for y in seq(-221, -52.5, 24)]
            stripe(line, 0.16, 0.019)
            curve = [
                (x + s * (45 - (45 - d) * cos(radians(t))), -52.5 + 30 * sin(radians(t)))
                for t in seq(0, 90, 27)
            ]
            stripe(curve, 0.16, 0.017)
        for y in seq(-223, -53, 8):
            beacon(x + s * 15.59, y, 0, "taxi")
        for i in [10, 29, 47, 64]:
            a = radians(i)
            beacon(x + s * (45 - 29.44 * cos(a)), -52.5 + 29.44 * sin(a), 0, "taxi")
        for sign in [1, -1]:
            curve = [
                (
                    x + s * 40 * (1 - cos(radians(i))),
                    (-40 if sign == 1 else -227.5) + sign * 40 * sin(radians(i)),
                )
                for i in seq(0, 90, 26)
            ]
            if sign == 1 or (x == 0 and s == -1) or (x == -220 and s == 1):
                stripe(curve, 0.24, 0.03, "mark", True)
    stripe([(x, y) for y in seq(-227.6, -40, 30)], 0.24, 0.032, "mark", True)
    part(name + " • hold short")
    for i in range(4):
        y = -81 + i * 0.61
        if i < 2:
            plane(x - 14, x + 14, y, y + 0.27, 0.047, "mark")
        else:
            for j in range(-11, 12):
                plane(x + j * 1.2 - 0.32, x + j * 1.2 + 0.32, y, y + 0.27, 0.047, "mark")
    for s in [-1, 1]:
        for j in range(6):
            plane(
                x + s * 0.68 - 0.08, x + s * 0.68 + 0.08, -115 + j * 5, -112 + j * 5, 0.04, "mark"
            )
        for k in range(3):
            post(x + s * (15.7 + k * 0.74), -81, 0, 0.16, 0.13, "sun")
        for y in [-95, -45]:
            u = x + s * (39.2 if y == -95 else 31.7)
            for k in [-1, 1]:
                post(u + k * 1.36, y, -0.078, 0.069, 0.49, "iron")
                post(u + k * 1.36, y, 0.029, 0.119, 0.054, "tin")
            box(u, y, -0.139, 4.61, 0.86, 0.171, "cement")
            for k in [-1, 1]:
                box(u + 2.014 * k, y, 0.33, 0.112, 0.38, 1.07, "iron")
                box(u + 2.074 * k, y, 0.611, 0.013, 0.241, 0.476, "tin")
            box(u, y, 1.409, 4.19, 0.37, 0.047, "iron")
            box(u, y, 0.33, 4.14, 0.32, 1.09, "coal")
            if y == -95:
                box(u + 0.69, y - 0.17, 0.39, 2.63, 0.05, 0.95, "cherry")
                txt("04−22", u + 0.69, y - 0.207, ground(u, y) + 0.87, 0.78, "chalk", width=2.3)
                txt(name, u - 1.33, y - 0.207, ground(u, y) + 0.87, 0.81, "mark", width=1.07)
            else:
                box(u, y + 0.18, 0.4, 4, 0.046, 0.94, "mark")
                txt("← " + name + " →", u, y + 0.22, ground(u, y) + 0.88, 0.8, "coal", pi, 3.1)
part("Cross taxi lane")
plane(-235, 15, -267.6, -252.5, 0.001, "pale asphalt")
for x in seq(-187, -33, 7):
    beacon(x, -251.34, 0, "taxi")
for d in [-253.2, -253.6]:
    stripe([(-193, d), (-27, d)], 0.17, 0.023)
for s in [-1, 1]:
    for d in [14, 14.42]:
        path = [
            (-110 + s * (65 + (45 - d) * cos(radians(i))), -222.5 - 30.7 * sin(radians(i)))
            for i in seq(0, 90, 20)
        ]
        stripe(path, 0.17, 0.023)
group("42 | Apron • 250 x 110", 0, 0)
part("Jointed slabs")
plane(-235, 15, -377.5, -267.5, 0, "slate")
for i in range(50):
    for j in range(22):
        x = -235 + i * 5
        y = -377.5 + j * 5
        plane(
            x + 0.015,
            x + 4.985,
            y + 0.015,
            y + 4.985,
            0.008,
            pick(
                ["concrete A", "concrete B", "concrete C", "concrete D", "concrete C", "concrete A"]
            ),
        )
part("Pavement patches / sealant / drains")
for i in range(163):
    x = U(-233, 12)
    y = U(-376, -271)
    if i % 4 == 1:
        path = [(x + U(-0.35, 0.35) + k * 0.27, y + U(-0.16, 0.16) + k * 0.23) for k in range(8)]
        stripe(path, 0.019, 0.012, "marl")
    else:
        r = U(0.06, 0.37)
        face(
            [
                (x + r * cos(a) * U(0.6, 1.31), y + r * sin(a) * U(0.49, 1.39), 0.013)
                for a in seq(0, pi2, 12)[:-1]
            ],
            pick(["cement", "marl", "stone"]),
        )
for x in range(-230, 11, 20):
    for y in [-372.45, -317.52, -282.5]:
        post(x, y, 0.008, 0.32, 0.011, "iron", 20)
        post(x, y, 0.02, 0.284, 0.007, "tin", 20)
        for j in range(6):
            box(x - 0.17 + j * 0.068, y, 0.027, 0.032, 0.412, 0.003, "iron")
for x in [-205, -155, -96, -43, 1]:
    for i in range(46):
        u = x + pick([-1, 1]) * U(2, 6)
        v = U(-335, -309)
        r = U(0.17, 1.49)
        face(
            [
                (
                    u + r * cos(a) * U(0.57, 1.26),
                    v + 0.54 * r * sin(a) * U(0.57, 1.33),
                    0.011 + i * 0.00006,
                )
                for a in seq(0, pi2, 14)[:-1]
            ],
            pick(["cement", "marl", "concrete D"]),
        )
part("Apron markings")
stripe([(-181, -267.5), (-40, -267.5)], 0.24, 0.033, "mark", True)
for x, no in [(-205, 6), (-155, 5), (-96, 3), (-43, 2), (1, 1)]:
    for s in [-1, 1]:
        if x + s * 27 < -219 or x + s * 27 > 1:
            continue
        stripe(
            [
                (x + s * 27 * (1 - cos(radians(a))), -294.5 + 27 * sin(radians(a)))
                for a in seq(0, 90, 25)
            ],
            0.2,
            0.034,
            "mark",
            True,
        )
    stripe([(x, -294.5), (x, -353)], 0.215, 0.037, "mark", True)
    for i in range(3):
        y = -351 + i * 3
        stripe([(x - 2.15, y), (x + 2.15, y)], 0.21, 0.043, "mark", True)
        txt(["B73", "A32", "B76"][i], x + 3.67, y, 0.044, 0.69, "mark", pi, 1.62, True, 0.002)
    post(x, -300, 0.04, 2, 0.012, "mastic", 32)
    post(x, -300, 0.054, 1.88, 0.014, "mark", 32)
    txt(str(no), x, -300, 0.071, 3.42, "coal", pi, 1.62, True, 0.003)
    for k in range(27):
        y = U(-349, -318)
        r = U(4, 16)
        off = pick([-1, 1])
        stripe(
            [
                (x + off * r * (1 - cos(radians(t))), y + r * sin(radians(t)))
                for t in seq(0, U(12, 68), 16)
            ],
            U(0.04, 0.17),
            0.012 + k * 0.0001,
            pick(["marl", "cement", "stone"]),
        )
for x in [-232, -181, -125, -69, -22, 12]:
    stripe([(x, -322), (x, -361)], 0.17, 0.02, "cherry")
    for j in range(9):
        stripe([(x - 1.83, -357 + j * 3), (x + 1.83, -354.3 + j * 3)], 0.13, 0.022, "cherry")
for y in [-376, -366, -364.8]:
    stripe([(-235, y), (15, y)], 0.185, 0.034, "runway paint")
for i in range(41):
    plane(-234 + i * 6, -231 + i * 6, -371.13, -370.98, 0.026, "runway paint")
for x in [-192, -137, -95]:
    for i in range(8):
        plane(x - 2.2, x + 2.2, -375.55 + i * 1.18, -375.02 + i * 1.18, 0.044, "runway paint")
for x in [-225, -181, -124, -68, -18]:
    txt("STOP", x, -369, 0.054, 1.23, "runway paint", pi / 2, 3, True, 0.003)
for x in range(-234, 16, 3):
    box(x, -377.38, 0.019, 2.95, 0.23, 0.026, "iron")
    for j in range(16):
        box(x - 1.41 + j * 0.18, -377.39, 0.046, 0.041, 0.208, 0.011, "metal")

group("43 | Airfield lighting and windsocks", 0, 0)
part("Runway edge / threshold")
for k in [-1, 1]:
    for i in range(35):
        x = -1000 + i * 2000 / 34
        if k == -1 and (abs(x) < 35 or abs(x + 220) < 35 or abs(x) > 907):
            continue
        beacon(x, k * 23.66, 0.01, "lamp" if abs(x) < 405 else "sun")
    for y in seq(-22, 22, 15):
        inset_light(1000 * k, y, k, "go")
    for y in seq(-21, 21, 7):
        inset_light(k * 1001.1, y, -k, "stop")
run("approach")
part("PAPI and distance markers")
for x, k in [(-626.6, 1), (614.2, -1)]:
    for j in range(4):
        y = k * (39 + j * 9)
        box(x, y, -0.03, 2, 2, 0.07, "cement")
        for s in [-1, 1]:
            post(x, y + s * 0.43, 0, 0.073, 0.51, "metal")
        box(x, y, 0.46, 1.21, 1.15, 0.47, "iv")
        box(x - 0.612 * k, y, 0.48, 0.046, 1.1, 0.36, "coal")
        for v in [-0.31, 0, 0.31]:
            rod(
                (x - 0.62 * k, y + v, 0.66),
                (x - 0.7 * k, y + v, 0.66),
                0.119,
                "stop" if j < 2 else "lamp",
                12,
            )
for k in [-1, 1]:
    x = k * 998
    y = 129
    post(x, y, -0.104, 4.14, 0.144, "cement", 48)
    post(x, y, 0.04, 0.437, 0.341, "cement", 20, 0.37)
    post(x, y, 0.38, 0.31, 0.084, "metal", 16)
    for j in range(8):
        post(
            x + 0.239 * cos(j * pi / 4), y + 0.239 * sin(j * pi / 4), 0.464, 0.027, 0.067, "iron", 6
        )
    for j in range(4):
        post(x, y, 5.02 + 0.44 * j, 0.149, 0.056, "metal")
    for j in range(24):
        a = j * pi / 12
        b = (j + 1) * pi / 12

        def mouth(t):
            return V((x - 0.141 * sin(t), y + 0.474 * sin(t), 5.9 + 0.501 * cos(t)))

        rod(mouth(a), mouth(b), 0.019, "metal", 6)
        if j % 4 == 0:
            rod(mouth(a), (x - 0.36, y - 0.086, 5.93), 0.012, "metal", 5)
    rod((x - 0.36, y - 0.086, 5.93), (x, y, 5.93), 0.019, "metal")
    post(x, y, 0, 0.113, 6.54, "iv")
    post(x, y, 6.5, 0.106, 0.14, "stop")
    for i in range(5):
        a = V((x + i * 0.69, y + i * 0.2, 5.9 - 0.064 * i * i))
        b = V((x + (i + 1) * 0.69, y + (i + 1) * 0.2, 5.9 - 0.064 * (i + 1) ** 2))
        rod(a, b, 0.48 - i * 0.066, "orange" if i % 2 == 0 else "iv", 16, 0.414 - i * 0.066)
    for j in range(12):
        a = pi2 * j / 12
        box(x + 3.84 * cos(a), y + 3.84 * sin(a), 0.04, 1.93, 0.36, 0.024, "iv", a + pi / 2)
    x = -621 if k < 0 else 612
    y = -91 if k < 0 else 104
    box(x, y, -0.142, 1.57, 1.74, 0.23, "cement")
    for i in range(10):
        post(x, y, i, 0.093, 1, "orange" if i % 2 else "iv")
    for a in [0, pi2 / 3, 2 * pi2 / 3]:
        u = x + 0.65 * cos(a)
        v = y + 0.65 * sin(a)
        rod((x, y, 10), (u, v, 10), 0.038, "metal")
        oval(u, v, 10, 0.124, 0.128, 0.073, "coal")
    for i in range(1, 7):
        u = k * (1000 - i * 300)
        v = 34 * k
        for t in [-0.56, 0.56]:
            box(u, v + t, -0.124, 0.15, 0.166, 0.44, "tin")
            box(u, v + t, -0.162, 0.423, 0.39, 0.178, "cement")
        box(u, v, 0.07, 0.25, 1.69, 1.56, "ink")
        txt(str(7 - i), u - k * 0.15, v, ground(u, v) + 0.83, 1.33, "chalk", -k * pi / 2, 0.81)
run("field_detail")
group("44 | Grass infield", 0, 0)
part("Graded strips")
ys = sorted(
    set(
        [
            -630,
            -500,
            -410,
            -380,
            -325,
            -267.5,
            -252.5,
            -178,
            -150,
            -120,
            -90,
            -62,
            -45,
            -22.5,
            0,
            22.5,
            50,
            75,
            100,
            125,
            150,
            172,
            212,
            288,
        ]
    )
)
for j, (a, b) in enumerate(zip(ys, ys[1:])):
    for x in range(-1100, 1100, 10):
        plane(x, x + 10, a, b, -0.085, "strip" if j % 3 else "verge")
for y in [67, 115, -117, -143]:
    for a, b in [(-1055, 1055)] if y > 0 else [(-1055, -252), (32, 1055), (-188, -32)]:
        strip(a, b, y - 1.2, y + 1.2, -0.078, "mown")
part("Ditch covers / runway strip")
for sign in [-1, 1]:
    for j in range(22):
        x = -997 + j * 95
        if sign < 0 and -296 < x < 49:
            continue
        y = sign * 53
        box(x, y, -0.09, 1.77, 1.6, 0.063, "cement")
        for k in range(12):
            box(x - 0.66 + 0.12 * k, y, -0.025, 0.066, 1.29, 0.023, "iron")
    for j in range(92):
        x = U(-1030, 1030)
        y = sign * U(44, 148)
        if sign < 0 and -273 < x < 51:
            continue
        l = U(4.1, 18)
        w = U(0.32, 1.96)
        face(
            [
                (x - l, y, -0.073),
                (x - 0.52 * l, y - w * 0.24, -0.072),
                (x + l, y + w * 0.62, -0.073),
                (x + 0.3 * l, y + w, -0.073),
            ],
            pick(["verge", "mown"]),
        )
part("Grass ears")
for i in range(15500):
    x = U(-1050, 1050)
    y = U(-158, 150)
    if abs(y) < 31 or (y < 0 and (-244 < x < -197 or abs(x) < 25 or abs(x) > 888)):
        continue
    for k in range(3):
        u = x + U(-0.23, 0.23)
        v = y + U(-0.2, 0.2)
        face(
            [
                (u - 0.054, v, -0.085),
                (u + 0.06, v, -0.085),
                (u + U(-0.23, 0.19), v + 0.058, U(0.032, 0.24)),
            ],
            pick(["olive", "lime", "mown"]),
        )
flush()
for collection in list(S.collection.children):
    if collection.name[:2] in ["40", "41", "42", "43", "44"]:
        for ob in collection.objects:
            if ob.type != "MESH" or ob.location.length > 0.001:
                continue
            # Centimetre offsets are used only during construction to order overlays.
            paint = ob.name.startswith(("White runway markings", "Rubber deposits"))
            if paint:
                ob.visible_shadow = False
            for v in ob.data.vertices:
                if paint:
                    v.co.z *= 0.15
                v.co.z += ground(v.co.x, v.co.y)
            ob.data.update()

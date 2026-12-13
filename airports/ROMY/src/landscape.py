# Aerial context, field colours and skyline are interpretive.
for k, c in [
    ("cane1", "69793D"),
    ("cane2", "8C9346"),
    ("cane3", "576D38"),
    ("cane4", "A5A05C"),
    ("cane5", "819055"),
    ("cane6", "BE9768"),
    ("cane7", "986C46"),
    ("woodland", "3B5E35"),
    ("grassland", "7D884A"),
    ("farmtrack", "B8AD92"),
    ("limestone", "C4B59E"),
    ("weathered", "868272"),
    ("asphalt2", "6F6C67"),
    ("paddy", "6D8243"),
    ("ocean", "288BAA"),
]:
    mat(k, c, 0.88 if k != "ocean" else 0.24, 0, 0.027, 0.079)


def fieldplot(q, tint, rows=True):
    # Subdivide to follow the changing runway grade and hills.
    a, b, c, d = map(V, q)
    n = max(2, round((b - a).length / 21))
    k = max(2, round((d - a).length / 21))

    def point(i, j):
        return a.lerp(b, i).lerp(d.lerp(c, i), j)

    for i in range(n):
        for j in range(k):
            drape(
                [
                    point(i / n, j / k),
                    point((i + 1) / n, j / k),
                    point((i + 1) / n, (j + 1) / k),
                    point(i / n, (j + 1) / k),
                ],
                tint,
                0.083,
            )
    if rows:
        num = max(4, round((b - a).length / U(1.65, 3.1)))
        for t in seq(0.02, 0.98, num):
            drapeline(
                [point(t, j / k) for j in range(k + 1)],
                0.22,
                "cane5" if tint not in ["cane6", "cane7"] else "cane6",
                0.117,
            )


def mosaic(q, n, m):
    a, b, c, d = map(V, q)
    rows = []
    for i in range(m + 1):
        t = i / m
        row = []
        for j in range(n + 1):
            f = (j + U(-0.21, 0.21) if 0 < j < n else j) / n
            u = t + (U(-0.16, 0.16) / m if 0 < i < m else 0)
            row.append(a.lerp(b, f).lerp(d.lerp(c, f), u))
        rows.append(row)
    for i in range(m):
        for j in range(n):
            p = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
            center = sum(p, V((0, 0))) * 0.25
            pts = [v.lerp(center, 0.026) for v in p]
            tone = pick(
                ["cane1", "cane1", "cane2", "cane3", "cane4", "cane5", "cane6", "cane7", "paddy"]
            )
            fieldplot(pts, tone, abs(center.x) < 1570 and abs(center.y) < 920)
            if i % 3 == 0:
                drapeline(interp(p[:2]), U(2.1, 4.1), "farmtrack", 0.156)
            if j % 4 == 0:
                drapeline(interp(p[1:3]), U(1.87, 3.93), "farmtrack", 0.143)


group("80 | Island • rolling terrain", 0, 0)
part("Coastal horizon")
box(0, 0, -49, 45000, 45000, 1, "ocean")
for x in range(-3900, 3900, 60):
    for y in range(-3480, 3480, 60):
        if abs(x) < 1050 and -540 < y < 220:
            continue
        drape([(x, y), (x + 60, y), (x + 60, y + 60), (x, y + 60)], "grassland", -0.3)
part("Patchwork of sugar cane")
mosaic([(64, -551), (935, -645), (1030, -214), (72, -304)], 10, 4)
mosaic([(77, -294), (692, -204), (700, -161), (77, -163)], 7, 1)
mosaic([(-1120, -433), (-385, -501), (-417, -273), (-1096, -166)], 9, 3)
mosaic([(-1095, -156), (-418, -266), (-418, -157), (-1095, -153)], 8, 1)
mosaic([(-1400, 168), (270, 168), (142, 827), (-1535, 993)], 17, 7)
mosaic([(290, 305), (680, 314), (953, 1415), (112, 841)], 6, 9)
mosaic([(695, 166), (1407, 168), (1464, 926), (900, 1016)], 7, 8)
mosaic([(-1400, -1421), (-265, -1041), (-295, -627), (-1260, -512)], 13, 7)
mosaic([(-230, -1059), (1144, -1488), (1030, -724), (-285, -618)], 15, 7)
mosaic([(-2060, -1194), (-1140, -501), (-1110, 140), (-1966, 687)], 9, 12)
mosaic([(1103, -974), (2130, -1056), (1980, 291), (1105, 152)], 10, 12)
for s in [-1, 1]:
    mosaic([(-2600, 1240 * s), (2600, 1500 * s), (2430, 2510 * s), (-2860, 2320 * s)], 31, 8)
part("Village roads")
routes = [
    [
        (-1670, 238),
        (-1180, 241),
        (-562, 279),
        (-210, 230),
        (201, 195),
        (359, 321),
        (701, 326),
        (980, 297),
        (1341, 315),
    ],
    [(1128, -1351), (1134, -695), (1117, -421), (1123, -233), (1126, 16), (1119, 330), (1220, 947)],
    [
        (320, -610),
        (531, -662),
        (669, -659),
        (838, -580),
        (908, -546),
        (1074, -618),
        (1344, -734),
        (1656, -936),
    ],
    [(57, -410), (146, -371), (482, -285), (641, -227), (864, -235), (1000, -214), (1117, -143)],
    [(-352, -387), (-446, -308), (-629, -249), (-956, -163), (-1181, -161)],
    [
        (-1248, -716),
        (-1164, -478),
        (-1146, -355),
        (-1140, 143),
        (-1080, 256),
        (-992, 426),
        (-951, 918),
    ],
]
for j, path in enumerate(routes):
    pts = interp(path)
    drapeline(pts, 11.7, "farmtrack", 0.191)
    drapeline(pts, 9.6, "asphalt2", 0.217)
    for i in range(0, len(pts) - 1, 2):
        drapeline(pts[i : i + 2], 0.153, "iv", 0.254)
part("Disused west pavement • aerial trace")
for x in range(390, 671, 10):
    for y in range(170, 266, 8):
        drape(
            [(x, y), (x + 10, y), (x + 10, y + 8), (x, y + 8)],
            pick(["weathered", "weathered", "asphalt2"]),
            0.129,
        )
for y in range(26, 171, 6):
    drape([(452, y), (489, y), (489, y + 6), (452, y + 6)], "weathered", 0.114)
for y in [94, 157]:
    drapeline(interp([(480, y), (846, y), (865, 120)]), 5, "weathered", 0.111)
for x in [670, 871]:
    drapeline(interp([(x, 100), (x, 164)]), 5, "weathered", 0.096)
for x in range(562, 650, 3):
    for y in range(187, 249, 4):
        box(x, y, grade(x) + 0.31, 2.73, 3.72, 0.157, "navy")
for x in [577, 607, 637]:
    for y in [186, 249]:
        box(x, y, grade(x), 28, 0.17, 0.53, "slate")
part("Airport loop and perimeter")
loop = [
    (-1090, -132),
    (-993, -141),
    (-746, -149),
    (-513, -190),
    (-411, -249),
    (-405, -389),
    (-377, -431),
    (-362, -480),
    (-340, -525),
    (41, -525),
    (63, -493),
    (63, -290),
    (215, -252),
    (580, -186),
    (784, -186),
    (957, -232),
    (1075, -210),
    (1090, -124),
    (1090, 150),
    (773, 151),
    (696, 284),
    (363, 284),
    (292, 165),
    (-1065, 165),
    (-1094, 143),
    (-1090, -132),
]
for a, b in zip(loop, loop[1:]):
    pts = interp([a, b], 4.12)
    d = (V(b) - V(a)).normalized()
    off = V((-d.y, d.x))
    drapeline([p + off * 4.43 for p in pts], 4.1, "weathered", 0.134)
    for j, (u, v) in enumerate(zip(pts, pts[1:])):
        x, y = u
        if -545 < y < -483 or -453 < y < -384 or (abs(x) > 1055 and abs(y) < 58):
            continue
        a = V((*u, land(*u) + 0.059))
        b = V((*v, land(*v) + 0.059))
        post(*a, 0.049, 2.24, "tin", 6)
        for h in [0.21, 0.93, 1.64, 2.13]:
            r = V((0, 0, h))
            rod(a + r, b + r, 0.019, "iron", 5)
        for h in range(4):
            p = a.lerp(b, h / 4)
            q = a.lerp(b, (h + 1) / 4)
            rod(p, q + V((0, 0, 2.1)), 0.009, "tin", 4)
            rod(q, p + V((0, 0, 2.1)), 0.009, "tin", 4)
group("81 | Windbreaks and farmsteads", 0, 0)


def thicket():
    for i in range(12):
        x = U(-5.9, 5.9)
        y = U(-5, 5)
        h = U(3.3, 7.7)
        post(x, y, -0.42, 0.27, h * 0.75, "brown", 6)
        oval(
            x,
            y,
            h * 0.7,
            3.31,
            3.18,
            h * 0.47,
            pick(["woodland", "cane1", "leaf", "woodland"]),
            8,
            5,
            0.24,
        )
        for j in range(3):
            oval(
                x + U(-1.9, 1.9),
                y + U(-1.9, 1.9),
                h * 0.89,
                2.14,
                2.23,
                h * 0.29,
                pick(["woodland", "cane3", "leaf", "olive"]),
                7,
                5,
                0.23,
            )


copse = [prototype("Grove block " + str(i), thicket) for i in range(5)]
for me in copse:
    for poly in me.polygons:
        if me.materials[poly.material_index].name != "brown":
            poly.use_smooth = True


def grove(x, y, scale=1):
    if abs(y) < 55 and abs(x) > 1090:
        return
    place(pick(copse), x, y, land(x, y) + 0.06, U(0, pi2), scale)


for i in range(350):
    x = U(-991, -446)
    y = U(-421, -287)
    if y > -368 + (x + 690) * (-0.213) and x < -731:
        continue
    grove(x, y, U(0.9, 1.9))
for i in range(530):
    y = U(-1180, 1360)
    x = 1453 + y * 0.247 + U(-79, 79)
    if abs(y) > 84:
        grove(x, y, U(1.07, 1.98))
for i in range(780):
    x = U(-2380, 2270)
    y = U(-1710, 1974)
    if (
        abs(y) < 205
        and abs(x) < 1940
        or abs(x) < 447
        and y < 0
        and y > -635
        or (x > 0 and x < 1100 and -306 < y < 0)
    ):
        continue
    for j in range(5):
        grove(x + U(-37, 37), y + U(-23, 23), U(0.67, 1.75))
for s in [-1, 1]:
    for i in range(53):
        x = U(93, 1010) * s
        y = U(179, 205)
        if 249 < x < 751:
            continue
        grove(x, y, U(0.65, 1.3))
    for i in range(41):
        x = s * U(242, 887)
        y = U(-221, -177)
        if x < 0 and x > -396:
            continue
        grove(x, y, U(0.63, 1.1))


def house():
    w = U(7.2, 15.42)
    d = U(7, 13.21)
    h = pick([3.54, 3.61, 6.76, 6.51, 9.6])
    box(0, 0, -1.44, w, d, h + 1.44, pick(["stone", "shell", "iv", "cement", "render"]))
    box(0, 0, h, w + 0.74, d + 0.67, 0.39, "render")
    box(0, 0, h + 0.39, w - 0.21, d - 0.29, 0.14, pick(["stone", "cement", "tin", "iv"]))
    for j in range(round(h / 3.25)):
        z = j * 3.12
        for k in [-1, 1]:
            for x in seq(-w / 2 + 1.64, w / 2 - 1.64, 3):
                box(x, k * d * 0.5, z + 0.86, 1.89, 0.12, 1.52, "navy")
            box(0, k * d * 0.5, z + 2.64, w + 0.53, 1.67, 0.21, "iv")
            for y in [-d * 0.22, d * 0.22]:
                box(k * w / 2, y, z + 1.03, 0.26, 1.38, 1.27, "slate")
    post(2, 1, h + 0.52, 0.79, 1.22, "metal")
    box(-1, 0, h + 0.54, 2.81, 3.54, 1.73, "render")
    box(-1, 0, h + 2.27, 3.13, 3.91, 0.192, "iv")
    post(2, 1, h + 1.73, 0.814, 0.081, "iv", 16, 0.561)
    for k in [-1, 1]:
        box(k * (w / 2 - 0.02), 0, h + 0.41, 0.134, d, 0.391, "iv")
        box(0, k * d / 2, h + 0.41, w, 0.158, 0.391, "iv")
        post(k * (w / 2 - 0.291), d / 2 + 0.137, -0.326, 0.099, h + 1.1, "iv", 8)
        if h > 4:
            box(0, k * (d / 2 + 0.741), 2.93, w, 0.111, 0.62, "stone")
            box(0, k * (d / 2 + 0.754), 3.587, w + 0.04, 0.113, 0.057, "al")
            for t in seq(-w / 2, w / 2, 6):
                box(t, k * (d / 2 + 0.39), 2.64, 0.119, 0.834, 0.98, "iv")
    box(0, -d / 2 - 0.11, 0.071, 1.43, 0.189, 2.51, "iron")
    box(0, -d / 2 - 0.24, 0.139, 1.312, 0.089, 2.302, "wood")
    box(0.494, -d / 2 - 0.326, 0.862, 0.052, 0.052, 0.42, "metal")
    box(0, -d / 2 - 0.51, -0.5, 2.13, 0.899, 0.667, "cement")


homes = [prototype("Concrete dwelling " + str(i), house) for i in range(12)]
for x0, y0, w, d, n, ang in [
    (1212, 47, 190, 800, 113, 0.05),
    (-73, 879, 1592, 680, 571, 0.44),
    (485, 485, 371, 201, 57, -0.16),
    (974, -771, 290, 534, 99, 0.58),
    (-488, -981, 365, 561, 62, -0.27),
    (-1567, -756, 636, 585, 42, -0.11),
    (100, 1695, 1989, 846, 479, 0.38),
]:
    sites = [(i, j) for i in range(int(w / 23)) for j in range(int(d / 24))]
    for i, j in random.sample(sites, min(n, len(sites))):
        a = i * 23 - w * 0.5 + U(-2, 2)
        b = j * 24 - d * 0.5 + U(-2, 2)
        x = x0 + a * cos(ang) - b * sin(ang)
        y = y0 + b * cos(ang) + a * sin(ang)
        if abs(y) < 103:
            continue
        place(pick(homes), x, y, land(x, y) + 0.12, ang + pick([0, 0, pi / 2]), U(0.82, 1.22))
        if random.random() < 0.35:
            grove(x + 9, y + 10, 0.66)

group("82 | Village streets", 0, 0)
part("Road grid")
for x0, y0, w, d, a in [
    (1212, 47, 190, 800, 0.05),
    (-73, 879, 1592, 680, 0.44),
    (485, 485, 371, 201, -0.16),
    (974, -771, 290, 534, 0.58),
    (-488, -981, 365, 561, -0.27),
    (-1567, -756, 636, 585, -0.11),
    (100, 1695, 1989, 846, 0.38),
]:

    def transform(x, y):
        return (x0 + x * cos(a) - y * sin(a), y0 + x * sin(a) + y * cos(a))

    for k in range(1, int(w / 23), 4):
        x = -w / 2 + 23 * (k - 0.5)
        drapeline(interp([transform(x, -d / 2), transform(x, d / 2)]), 5.3, "weathered", 0.338)
    for k in range(1, int(d / 24), 3):
        y = -d / 2 + 24 * (k - 0.5)
        drapeline(interp([transform(-w / 2, y), transform(w / 2, y)]), 5.7, "asphalt2", 0.351)
for pts in [
    [(-1028, -451), (-1248, -473), (-1382, -692), (-1893, -1014)],
    [(890, -849), (1120, -772), (1327, -788)],
    [(17, -637), (-133, -742), (-249, -807)],
]:
    drapeline(interp(pts), 13.23, "asphalt2", 0.36)
for s in [-1, 1]:
    for i in range(56):
        x = s * (391 + i * 10.2)
        y = -169 + U(-8, 4)
        if x < 0 and x > -530:
            continue
        grove(x, y, U(0.55, 1.02))
part("Service connections")
for path in [
    [(-322, -295), (-322, -355), (-328, -379), (-337, -393)],
    [(-334, -435), (-344, -459), (-354, -493), (-373, -508)],
    [(-1101, -450), (-1133, -450), (-1148, -436)],
    [(46, -439), (57, -447), (77, -467), (119, -505), (142, -563)],
]:
    drapeline(interp(path), 6.7, "asphalt2", 0.168)

flush()
for obj in S.collection.children.get("80 | Island • rolling terrain").objects:
    if obj.name.startswith(("Village roads", "Patchwork of sugar cane")):
        obj.visible_shadow = False
for obj in C.objects:
    if obj.name.startswith(("Road grid", "Service connections")):
        obj.visible_shadow = False

run("outskirts")

"""Fields and village edges around the strip. Local vegetation, not orthoimagery."""

group("83 | Field margins, farm sheds and roadside stands", 0, 0)
random.seed("ROMY.countryside")
for key, col in [
    ("sprout", "A8B454"),
    ("cane leaf", "78923D"),
    ("old cane", "B29858"),
    ("shaded cane", "546D31"),
    ("painted roof", "59889B"),
    ("rust", "A55A39"),
    ("pale roof", "C0C7BA"),
    ("island foliage", "31582E"),
]:
    mat(key, col, 0.77, 0, 0.68, 0.011)


def cane_row():
    for i in range(26):
        x = -2.49 + i * 0.2
        y = U(-0.43, 0.43)
        h = U(0.831, 1.62)
        m = pick(["cane leaf", "sprout", "shaded cane", "cane leaf"])
        p = V((x, y, -0.442))
        q = V((x + 0.146, y + 0.04, h))
        span(p, q, 0.047, 0.052, "old cane")
        for j in range(6):
            t = (j + 0.52) * 2.412
            start = p.lerp(q, 0.57 + j * 0.076)
            vec = V((cos(t), sin(t), 0))
            side = V((-sin(t), cos(t), 0)) * 0.047
            mid = start + vec * U(0.117, 0.261) + V((0, 0, U(0.224, 0.49)))
            tip = start + 0.47 * vec + V((0, 0, U(0.157, 0.592)))
            solid(
                [start, mid - side, mid + side, tip], [(0, 1, 2), (1, 3, 2)], m if j else "old cane"
            )
        if i % 7 == 0:
            rod(q, q + V((0.05, 0, 0.42)), 0.022, "old cane", 5, 0.009)
            oval(q.x + 0.071, q.y, h + 0.461, 0.054, 0.048, 0.18, "iv", 6, 4)


def screen_plant():
    for i in range(7):
        x = i * 1.94 - 5.88
        y = U(-0.851, 0.851)
        h = U(1.78, 4.61)
        post(x, y, -0.72, 0.167, h + 0.36, "brown", 6, 0.086)
        m = pick(["woodland", "island foliage", "cane3"])
        for j in range(7):
            a = j * 2.4
            u = x + cos(a)
            v = y + sin(a)
            z = h * U(0.62, 0.96)
            rod((x, y, h * 0.37), (u, v, z), 0.09, "brown", 5, 0.047)
            oval(u, v, z, 1.34, 1.28, h * 0.376, m if j % 3 else "leaf", 8, 5, 0.14)
            for k in range(13):
                t = U(0, pi2)
                b = U(-1.1, 1.3)
                p = V(
                    (u + 1.36 * cos(t) * cos(b), v + 1.32 * sin(t) * cos(b), z + 0.38 * h * sin(b))
                )
                q = p + V((0.42 * cos(t), 0.42 * sin(t), U(-0.25, 0.27)))
                w = V((-0.135 * sin(t), 0.135 * cos(t), 0.071))
                face(
                    [p, (p + q) * 0.5 + w, q, (p + q) * 0.5 - w],
                    pick([m, "olive", "cane3", "island foliage"]),
                )


screens = [prototype("Hedgerow " + str(i), screen_plant) for i in range(5)]
reeds = [prototype("Cane stalks " + str(i), cane_row) for i in range(4)]
for mesh in screens:
    for f in mesh.polygons:
        if f.material_index > 0:
            f.use_smooth = True


def fieldline(a, b, sugar=False):
    u, v = V(a), V(b)
    step = 5.16 if sugar else 13.86
    angle = atan2(v.y - u.y, v.x - u.x)
    for i in range(max(1, int((v - u).length / step))):
        x, y = u.lerp(v, (i + 0.5) * step / (v - u).length)
        if abs(x) > 1080 and abs(y) < 36:
            continue
        z = land(x, y) + 0.056
        scale = U(0.78, 1.28) if sugar else U(0.72, 1.17)
        place(
            pick(reeds if sugar else screens),
            x,
            y,
            z,
            angle + U(-0.042, 0.042),
            (1.055, scale, scale),
        )


for a, b in [
    ((-1067, -171), (-797, -167)),
    ((-783, -167), (-504, -203)),
    ((-467, -295), (-591, -251)),
    ((-417, -224), (-427, -364)),
    ((71, -288), (66, -389)),
    ((86, -282), (78, -177)),
    ((96, -161), (274, -162)),
    ((397, -196), (745, -176)),
    ((802, -184), (1054, -164)),
    ((-1007, 181), (-605, 179)),
    ((-386, 178), (-82, 176)),
    ((121, 184), (247, 185)),
    ((716, 171), (960, 174)),
    ((-357, -531), (-344, -619)),
    ((-307, -630), (-506, -601)),
    ((-82, -596), (101, -596)),
    ((16, -711), (178, -729)),
    ((135, -452), (346, -305)),
    ((160, -475), (361, -408)),
    ((427, -417), (462, -278)),
    ((-1290, 124), (-1125, 119)),
    ((1119, 154), (1314, 138)),
    ((1375, -182), (1358, -61)),
    ((1431, 84), (1607, 143)),
    ((-1356, -132), (-1508, -141)),
    ((-1535, 74), (-1270, 85)),
]:
    fieldline(a, b)
for a, b in [
    ((-1066, 174), (-727, 173)),
    ((-701, 176), (-412, 175)),
    ((-210, 175), (143, 173)),
    ((96, -172), (339, -175)),
    ((-1026, -163), (-705, -164)),
    ((-495, -202), (-601, -182)),
    ((1086, 179), (1242, 236)),
    ((1411, 65), (1541, 68)),
    ((1363, -76), (1628, -71)),
    ((-1444, 65), (-1176, 66)),
    ((-1391, -66), (-1185, -76)),
    ((420, -238), (453, -325)),
    ((74, -387), (206, -418)),
    ((46, -493), (196, -482)),
]:
    fieldline(a, b, True)

part("Old apron panel supports")
for x in range(562, 650, 3):
    for y in range(187, 249, 4):
        for s in [-1, 1]:
            box(x + s * 0.918, y, grade(x) - 0.18, 0.165, 3.21, 0.498, "tin")
            box(x + s * 0.943, y, grade(x) + 0.466, 0.039, 3.73, 0.03, "al")
        for k in [-1, 0, 1]:
            box(x, y + 1.241 * k, grade(x) + 0.463, 2.74, 0.031, 0.036, "tin")
part("Field paths")
for p in [
    [(-930, 54), (-931, 151)],
    [(-419, -237), (-415, -145), (-562, -135)],
    [(-398, -246), (-235, -246)],
    [(34, -246), (47, -192), (75, -184)],
    [(46, -420), (56, -496), (95, -525), (105, -561)],
    [(-725, 51), (-733, 142)],
    [(-413, 50), (-413, 144)],
    [(-82, 52), (-85, 134)],
    [(85, -169), (267, -172), (313, -243)],
]:
    drapeline(interp(p, 5), 3.41, "weathered", 0.156)
    drapeline(interp(p, 5), 0.517, "cane5", 0.161)
part("Agricultural sheds")
for x, y, w, d in [
    (-509, -607, 21, 26),
    (-488, -602, 11, 19),
    (-735, -292, 11, 9),
    (103, -524, 13, 21),
    (122, -520, 9, 16),
    (727, -452, 27, 12),
    (-1088, 421, 11, 23),
    (842, 246, 14, 22),
    (-585, -740, 18, 24),
    (-291, -658, 13, 20),
    (-306, -658, 11, 21),
    (-258, -652, 25, 18),
    (-969, 340, 12, 21),
    (1145, -449, 17, 24),
    (-1348, -341, 15, 18),
]:
    z = land(x, y)
    tone = pick(["rust", "painted roof", "pale roof", "pale roof"])
    box(x, y, z - 1.4, w, d, 5.53, pick(["iv", "stone", "cement"]))
    for k in [-1, 1]:
        span((x, y, z + 5.41), (x + k * (w / 2 + 0.57), y, z + 4.14), d + 1.058, 0.176, tone)
        face(
            [
                (x - w / 2, y + k * d / 2, z + 4.13),
                (x + w / 2, y + k * d / 2, z + 4.13),
                (x, y + k * d / 2, z + 5.35),
            ],
            "iv",
        )
        for i in range(round(d / 0.603)):
            v = y - d / 2 + i * 0.603
            span((x, v, z + 5.49), (x + k * (w / 2 + 0.53), v, z + 4.227), 0.046, 0.081, tone)
        box(x, y + k * d / 2, z + 0.15, w * 0.447, 0.228, 3.67, "slate")
        for j in range(16):
            box(x, y + k * (d / 2 + 0.117), z + 0.211 + 0.215 * j, w * 0.437, 0.047, 0.071, "metal")
        for j in range(4):
            box(x + k * w / 2, y + d * (j - 1.5) * 0.22, z + 2.33, 0.168, d * 0.127, 1.04, "navy")
    box(x, y, z + 5.47, 0.27, d + 1.07, 0.133, tone)
part("Road verges and utility poles")
for path in routes[:5]:
    pts = interp(path, 34)
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        if min(abs(a.y), abs(b.y)) < 75:
            continue
        f = (b - a).normalized()
        normal = V((-f.y, f.x))
        u = a + normal * 6.67
        v = b + normal * 6.67
        z = land(*u)
        post(*u, z - 0.31, 0.156, 8.71, "cement", 8, 0.107)
        w = V((*u, z + 8.02))
        r = V((*normal, 0)) * 0.88
        span(w - r, w + r, 0.109, 0.127, "iron")
        if j + 2 >= len(pts) or abs(pts[j + 2].y) < 75:
            continue
        f2 = (pts[j + 2] - b).normalized()
        n2 = V((-f2.y, f2.x))
        v = b + n2 * 6.67
        for k in [-1, 1]:
            mid = w + r * 0.75 * k
            end = V((*v, land(*v) + 8.02)) + V((*n2, 0)) * 0.66 * k
            for t in range(4):

                def at(i):
                    return mid.lerp(end, i / 4) - V((0, 0, 0.483 * sin(pi * i / 4)))

                rod(at(t), at(t + 1), 0.018, "iron", 4)

mat("tile", "64686B", 0.245, 0.06, 1, 0.0018)
mat("periwinkle", "9CADD4", 0.39, 0.12)
mat("carpet", "615F5A", 0.97, 0, 4, 0.004)
mat("sign", "352F2B", 0.46)


def way(x, y, z, w, title, up, angle=0):
    box(x, y, z, w, 0.16, 0.56, "sign", angle)
    for s in [-1, 1]:
        post(
            x + s * (w * 0.44) * cos(angle),
            y + s * w * 0.44 * sin(angle),
            z + 0.56,
            0.015,
            up - z - 0.56,
            "metal",
        )
    txt(
        title,
        x + 0.087 * sin(angle),
        y - 0.087 * cos(angle),
        z + 0.28,
        0.317,
        "display",
        angle,
        w - 0.35,
    )


def ceiling(x, y, z, w, d, power=33):
    box(x, y, z, w, d, 0.11, "render")
    for i in seq(x - w / 2, x + w / 2, round(w / 1.24)):
        box(i, y, z - 0.006, 0.013, d, 0.009, "stone")
    for j in seq(y - d / 2, y + d / 2, round(d / 1.24)):
        box(x, j, z - 0.007, w, 0.013, 0.009, "stone")
    for i in seq(x - w / 2 + 1.8, x + w / 2 - 1.8, max(1, round(w / 3.2) - 1)):
        for k, j in enumerate(seq(y - d / 2 + 1.55, y + d / 2 - 1.55, max(1, round(d / 3.6) - 1))):
            box(i, j, z - 0.057, 2.06, 0.37, 0.056, "al")
            box(i, j, z - 0.067, 1.98, 0.28, 0.016, "led")
            if k % 2 == 0:
                post(i, j + 0.85, z - 0.04, 0.27, 0.04, "metal", 24)
                for r in [0.24, 0.185, 0.124, 0.07]:
                    post(
                        i,
                        j + 0.85,
                        z - 0.044 - 0.01 * (0.25 - r),
                        r,
                        0.025,
                        "stone" if r in [0.24, 0.124] else "iv",
                        24,
                    )
            else:
                box(i, j + 0.8, z - 0.04, 0.57, 0.5, 0.04, "iv")
                for q in range(8):
                    box(i, j + 0.6 + q * 0.055, z - 0.046, 0.48, 0.021, 0.012, "tin")
    for i in seq(x - w / 2 + 4, x + w / 2 - 4, max(1, round(w / 9) - 1)):
        for j in seq(y - d / 2 + 3, y + d / 2 - 3, max(1, round(d / 7) - 1)):
            area(i, j, z - 0.123, 6.4, 4.9, power * 5.3, (1, 0.945, 0.86))


def queue(x, y, n, dx, dy, rows, color):
    for i in range(n):
        for j in range(rows):
            a = x + i * dx
            b = y + j * dy
            post(a, b, 0.04, 0.17, 0.071, "metal", 16, 0.06)
            post(a, b, 0.1, 0.037, 0.87, "metal")
            post(a, b, 0.95, 0.056, 0.15, "iron")
            if i < n - 1:
                box(a + dx / 2, b, 0.96, dx, 0.014, 0.07, color)
            if j < rows - 1 and ((i == 0 and j % 2 == 0) or (i == n - 1 and j % 2 == 1)):
                box(a, b + dy / 2, 0.96, 0.02, dy, 0.07, color)


def display(x, y, z, w, h, title, a=0):
    box(x, y, z, w, 0.12, h, "coal", a)

    def fg(u, v, dx, dz, m):
        box(
            x + u * cos(a) + 0.068 * sin(a),
            y + u * sin(a) - 0.068 * cos(a),
            z + v,
            dx,
            0.014,
            dz,
            m,
            a,
        )

    fg(0, 0.03, w - 0.07, h - 0.06, "navy")
    fg(0, h * 0.74, w - 0.08, h * 0.22, "blue")
    txt(
        title,
        x + 0.08 * sin(a),
        y - 0.08 * cos(a),
        z + h * 0.843,
        h * 0.172,
        "display",
        a,
        w * 0.79,
    )
    for i, (city, air) in enumerate(
        [
            ("那覇   OKINAWA", "JTA"),
            ("東京    TOKYO", "ANA"),
            ("多良間   TARAMA", "RAC"),
            ("大阪   OSAKA", "ANA"),
            ("那覇   OKINAWA", "JTA"),
        ]
    ):
        for k, (u, word, d) in enumerate(
            [
                (-0.386, str(10 + i) + "  " + str(15 + 5 * i), 0.129),
                (-0.225, air, 0.092),
                (0.044, city, 0.321),
                (0.36, "ご案内", 0.151),
            ]
        ):
            txt(
                word,
                x + w * u * cos(a) + 0.084 * sin(a),
                y + w * u * sin(a) - 0.084 * cos(a),
                z + h * (0.636 - 0.127 * i),
                0.078 * h,
                "amber" if k == 3 else "display",
                a,
                d * w,
                thick=0.001,
            )
        fg(0, h * (0.576 - 0.127 * i), w * 0.912, 0.004, "tin")


run("signage")


def counter(x, y, z, w, accent):
    box(x, y, z, w, 0.93, 0.88, "al")
    box(x, y - 0.47, z + 0.12, w - 0.06, 0.033, 0.66, "render")
    box(x, y - 0.496, z + 0.71, w, 0.036, 0.083, accent)
    box(x, y, z + 0.88, w + 0.08, 1, 0.082, "stone")
    box(x + 0.19, y + 0.02, z + 0.96, 0.09, 0.07, 0.235, "iron")
    box(x + 0.19, y + 0.05, z + 1.14, 0.52, 0.076, 0.32, "ink")
    box(x + 0.19, y + 0.005, z + 1.18, 0.48, 0.013, 0.24, "navy")
    box(x - 0.26, y - 0.21, z + 0.968, 0.32, 0.19, 0.058, "coal")


def seat(x, y, z, k, matl):
    # pressed seat pan, rolled back and tubular beam
    box(x, y, z + 0.397, 0.53, 0.472, 0.067, matl)
    span((x, y + 0.195 * k, z + 0.435), (x, y + 0.299 * k, z + 0.896), 0.535, 0.072, matl)
    rod((x - 0.24, y + 0.297 * k, z + 0.887), (x + 0.24, y + 0.297 * k, z + 0.887), 0.04, matl)
    box(x, y, z + 0.33, 0.57, 0.076, 0.065, "metal")


def seats(x, y, z, n, k=1, m="periwinkle"):
    for j in range(n):
        u = x + 0.585 * j
        seat(u, y, z, k, m)
        if j in (0, n - 1):
            box(u, y, z + 0.055, 0.063, 0.065, 0.29, "metal")
            box(u, y, z + 0.009, 0.078, 0.565, 0.056, "al")
            box(u + 0.26 * (1 if j else -1), y, z + 0.44, 0.029, 0.032, 0.197, "metal")
            box(u + 0.26 * (1 if j else -1), y, z + 0.631, 0.047, 0.33, 0.032, "iron")


def stair(x, ystart, z, width, length, height, n, escalator=False):
    for i in range(n):
        y = ystart + (i + 0.5) * length / n
        h = z + (i + 1) * height / n
        box(
            x,
            y,
            h - height / n - 0.07,
            width,
            length / n + 0.003,
            height / n + 0.07,
            "coal" if escalator else "wood",
        )
        box(x, y - length / n * 0.46, h, width, 0.04, 0.007, "gold" if escalator else "metal")
        if escalator:
            for j in range(7):
                box(x, y + length / n * (j / 7 - 0.4), h, width, 0.009, 0.005, "slate")
    span((x, ystart, z - 0.29), (x, ystart + length, z + height - 0.29), width + 0.11, 0.27, "al")
    for s in [-1, 1]:
        u = x + s * (width / 2 + 0.056)
        a = V((u, ystart, z))
        b = V((u, ystart + length, z + height))
        hull(
            [
                a + V((-0.033, 0, 0)),
                b + V((-0.033, 0, 0)),
                b + V((-0.033, 0, 1)),
                a + V((-0.033, 0, 1)),
            ],
            [
                a + V((0.033, 0, 0)),
                b + V((0.033, 0, 0)),
                b + V((0.033, 0, 1)),
                a + V((0.033, 0, 1)),
            ],
            "glass",
        )
        span(a, b, 0.13, 0.31, "metal")
        rail(a, b, 1.05, 1.7, "coal" if escalator else "metal", 1)
        for p, k in [(a, -1), (b, 1)]:
            rod(
                p + V((0, 0, 1.05)),
                p + V((0, k * 0.39, 1.05)),
                0.048,
                "coal" if escalator else "metal",
            )
            if escalator:
                post(p.x, p.y + k * 0.39, p.z + 0.14, 0.054, 0.91, "iron")
                box(p.x, p.y + k * 0.23, p.z, 0.17, 0.66, 0.46, "metal")


group("20 | Level 1 • concourse")
part("Porcelain and tactile guides")
box(0, -8, 0.02, 112, 40.95, 0.018, "tile")
for i in range(-70, 71):
    box(i * 0.8, -8, 0.039, 0.008, 41, 0.002, "al")
for j in range(-35, 16):
    box(0, j * 0.8, 0.039, 112, 0.008, 0.002, "al")
for d in [-0.114, -0.057, 0, 0.057, 0.114]:
    box(0, -24.11 + d, 0.043, 81, 0.027, 0.009, "gold")
    for x in [-40.25, 0, 40.25]:
        box(x + d, -26.3, 0.043, 0.026, 4.43, 0.012, "gold")
part("Acoustic ceiling & integrated light")
for s in [-1, 1]:
    ceiling(31.25 * s, -8, 4.32, 49.48, 40.8, 19)
ceiling(0, -24.9, 4.52, 13, 6.7, 25)
part("Central stairs")
stair(-2.06, -20.68, 0.04, 2.39, 8.94, 5.03, 29)
for x in [0.012, 1.97]:
    stair(x, -20.68, 0.04, 1.39, 8.94, 5.03, 31, True)
for x in [-3.36, 3.36]:
    box(x, -15.85, 0.05, 0.2, 9.6, 1, "render")
for x in [-4.98, 4.98]:
    area(x, -12, 9.42, 2.4, 11, 428, (0.8, 0.92, 1))
way(-10.4, -21.8, 3.19, 5.75, "← 出発ロビー   Departures     ↑ 送迎デッキ    売店街 →", 4.32)
way(11, -21, 3.19, 5.86, "↑ 到着口   Arrivals    |    観光案内    バス →", 4.32)
display(0.0, -12.41, 8.36, 4.5, 1.41, "出発のご案内    Departures")
box(0, -12.34, 8.43, 4.35, 0.025, 1.267, "navy")
txt("宮 古 空 港", 0, -12.319, 9.23, 0.62, "display", pi, 3.2)
txt("M I Y A K O    A I R P O R T", 0, -12.319, 8.692, 0.264, "display", pi, 3.45)
for k in [-1, 1]:
    post(k * 1.84, -12.41, 9.74, 0.036, 0.31, "metal")
part("Visitor information", 0.013)
counter(8, -21, 0.04, 4.55, "teal")
txt("ご案内   Information", 8, -21.525, 0.5, 0.255, "teal", width=3.36)
way(8, -20.6, 2.81, 3.85, " i   総合案内   Information", 4.32)
for x in [6.5, 7.15, 8.6, 9.3]:
    for i in range(5):
        box(x, -21.21, 1.016 + i * 0.019, 0.31, 0.28, 0.015, pick(["blue", "iv", "teal", "gold"]))
for i in range(3):
    box(13.87 + i * 1.31, -16, 0.04, 1.29, 0.73, 2, "tin")
    for j in range(3):
        for k in range(3):
            x = 13.45 + i * 1.31 + 0.428 * j
            z = 0.12 + k * 0.625
            box(x, -16.39, z, 0.406, 0.053, 0.602, "al")
            box(x + 0.128, -16.425, z + 0.177, 0.052, 0.029, 0.17, "coal")
group("21 | Departures • check-in")
part("Airline desks", 0.009)
box(-31, -11.2, 0.041, 46, 0.27, 4.22, "render")
box(-30, -14.4, 2.89, 43, 1.59, 1.41, "al")
box(-30, -15.21, 3.04, 43, 0.08, 0.65, "display")
for i in range(14):
    x = -49.5 + 3 * i
    c = "blue" if i < 5 else "cherry"
    counter(x, -15, 0.04, 1.78, c)
    box(x + 1.37, -14, 0.04, 0.92, 3, 0.32, "iron")
    for k in range(21):
        box(x + 1.37, -15.35 + 0.13 * k, 0.361, 0.88, 0.018, 0.007, "slate")
    for u in [0.92, 1.84]:
        box(x + u, -14, 0.04, 0.052, 3, 0.42, "metal")
    box(x, -15.29, 2.42, 1.03, 0.13, 0.64, "ink")
    box(x, -15.37, 2.47, 0.92, 0.014, 0.54, c)
    txt(str(i + 1).zfill(2), x, -15.39, 2.74, 0.52, "display")
    box(x, -15.24, 2.95, 0.08, 0.09, 0.47, "metal")
    txt("ANA" if i < 5 else ("JTA" if i < 11 else "RAC"), x, -15.265, 3.38, 0.48, c, width=1.26)
for x, t, c in [
    (-44, "全日本空輸    ANA", "blue"),
    (-25, "日本トランスオーシャン航空    JTA", "cherry"),
    (-14, "琉球エアーコミューター    RAC", "cherry"),
]:
    txt(t, x, -11.36, 2.21, 0.41, c, width=7.8)
part("Self service")
for i in range(5):
    x = -37.4 + i * 1.18
    box(x, -22.1, 0.04, 0.68, 0.53, 0.09, "metal")
    box(x, -22.1, 0.13, 0.49, 0.41, 0.94, "al")
    box(x, -22.1, 1.02, 0.61, 0.51, 0.54, "iv")
    box(x, -22.37, 1.12, 0.49, 0.06, 0.36, "ink")
    box(x, -22.41, 1.16, 0.44, 0.032, 0.27, "blue")
    box(x, -22.34, 0.87, 0.36, 0.03, 0.065, "coal")
    box(x, -22.41, 1.19, 0.35, 0.01, 0.04, "display")
queue(-30, -21.2, 8, 2.42, 1.29, 4, "cherry")
queue(-50, -21.2, 5, 2.31, 1.29, 4, "blue")
way(-31, -20.71, 3.21, 6.98, "← ANA    手荷物お預け    Baggage Drop      JTA・RAC →", 4.32)
for i in [-50, -31, -25, -19]:
    seats(i, -27.3, 0.04, 6, -1, "slate")
part("Ticket office / sorting")
for x in [-48, -34, -20]:
    box(x, 1, 0.041, 0.16, 24, 4.25, "iv")
    for j in [-6, 2, 7]:
        for k in [3, 8]:
            box(x + k, j, 0.04, 2, 0.79, 0.76, "oak")
            box(x + k, j, 0.8, 0.64, 0.16, 0.39, "coal")
            seats(x + k - 0.5, j - 1, 0.04, 2, -1, "slate")
group("22 | Arrivals • baggage")
part("Reclaim hall")
box(32, 8.1, 0.045, 47.8, 0.22, 4.27, "render")
box(8.22, 0, 0.046, 0.27, 16.2, 4.22, "render")
glazing(39, -10, 0.04, 32, 3.85, 0, 1.54, "glass", "al", (0.35,))
glazing(12, -10, 0.04, 7.8, 3.88)
doors(19.2, -10, 0.043, "到着口    Exit")
glazing(16.43, -10, 0.04, 1.06, 3.81)
glazing(22.18, -10, 0.04, 1.53, 3.81)
box(19.2, -10, 3.45, 4.52, 0.34, 0.84, "render")
for x, title in zip(
    [14, 27, 38, 50], ["宮古島の雪塩", "美ら海  MIYAKO", "ようこそ 宮古島へ", "伊良部大橋"]
):
    poster(
        x,
        7.89,
        1.44,
        6.8,
        2.18,
        title,
    )
for i, x in enumerate([21.5, 43]):
    part("T-shaped belt " + str(i + 1))
    # horseshoe conveyor
    points = [(x - 2.63, 8)] + arc(x, -2, 2.63, 180, 360, 60) + [(x + 2.63, 8)]
    for u, v in zip(points, points[1:]):
        a = V((*u, 0.285))
        b = V((*v, 0.285))
        f = b - a
        side = V((-f.y, f.x, 0)).normalized()
        span(a, b, 1.62, 0.461, "metal")
        for t in [-0.79, 0.79]:
            span(
                a + side * t + V((0, 0, 0.195)), b + side * t + V((0, 0, 0.195)), 0.049, 0.102, "al"
            )
        n = ceil(f.length / 0.234)
        for j in range(n):
            p = a.lerp(b, (j + 0.5) / n) + V((0, 0, 0.248))
            span(
                p - side * 0.76,
                p + side * 0.76,
                f.length / n * 0.968,
                0.038,
                pick(["iron", "slate", "coal"]),
            )
    ribbon([(x - 4.4, 8)] + arc(x, -2, 4.4, 180, 360) + [(x + 4.4, 8)], 0.094, 0.052, "gold")
    for k in [-1, 1]:
        box(x + k * 2.63, 7.91, 0.41, 1.98, 0.19, 1.1, "iron")
        for j in range(10):
            box(x + k * 2.63 - 0.84 + j * 0.186, 7.79, 0.61, 0.16, 0.035, 0.86, "coal")
        for j in range(2):
            y = -1.56 + j * 4.54 + 0.08 * k
            box(x + k * 2.63, y, 0.555, 0.65, 0.89, 0.34, pick(["wine", "blue", "teal"]))
            for t in [-0.24, 0.24]:
                box(x + k * 2.63 + t, y, 0.9, 0.032, 0.84, 0.021, "metal")
    display(x, 1, 1.72, 2.23, 1.23, "到着便   Arrivals   " + str(i + 1))
    post(x, 1, 0.04, 0.073, 1.7, "metal")
way(31, -7, 3.25, 6.6, "手荷物受取所     Baggage Claim      ↓", 4.32)
part("Rental desks")
for i, title in enumerate(["観光案内  Information", "レンタカー  Rent a Car", "バス乗車券  Bus"]):
    x = 31 + i * 9.55
    counter(x, -12.35, 0.04, 8.4, "teal")
    way(x, -11.92, 2.58, 8.82, title, 4.32)
    for j in [-2.7, 0, 2.7]:
        poster(x + j, -10.24, 1.5, 2.52, 1, title.split()[0])
for x in [26, 31, 46, 51]:
    seats(x, -26.8, 0.04, 5, -1, "slate")

group("23 | Upper concourse • retail")
part("Clerestory / suspended panels")
for s in [-1, 1]:
    ceiling(s * 31.5, -19.49, 9.34, 49.8, 17.88, 22)
    ceiling(s * 49.2, 0.48, 9.34, 14, 21.95, 23)
    # Tall ceiling slope facing the courtyard
    for k in [-1, 1]:
        span(
            (s * 24.3, 0.3, 9.72),
            (s * 24.3, (0.3 + 10.9 * k if k < 0 else 7.31), 8.59),
            35.3,
            0.18,
            "iv",
        )
        for x in range(9, 41, 3):
            for y in [2, 5, 8] if k < 0 else [1.4, 3.6, 5.6]:
                post(
                    x * s,
                    0.3 + y * k,
                    9.56 - y * (0.104 if k < 0 else 0.164),
                    0.156,
                    0.072,
                    "lamp",
                    16,
                )
            box(x * s, (10 * k if k < 0 else 6.6), 8.489, 1.52, 0.54, 0.16, "al")
            for l in range(12):
                box(
                    x * s + 0.104 * l - 0.57,
                    (10 * k if k < 0 else 6.6),
                    8.45,
                    0.041,
                    0.44,
                    0.046,
                    "slate",
                )
    for x in [11, 20, 29, 38]:
        for y in [-5.4, 5.4]:
            area(s * x, y, 8.65, 6.3, 4.3, 182)
    for i in range(-28, 11):
        box(s * 31.15, i, 5.074, 49.7, 0.009, 0.002, "stone")
    for i in range(7, 56):
        box(s * i, -8.5, 5.074, 0.009, 39, 0.002, "stone")
    box(31 * s, -16.74, 5.076, 48, 0.29, 0.016, "gold")
    box(7.17 * s, -10.6, 5.076, 0.29, 12.43, 0.016, "gold")
    box(6.8 * s, -8, 9.2, 0.54, 39, 0.76, "render")
    for j in range(-26, 12, 4):
        post(6.72 * s, j, 9.18, 0.124, 0.02, "lamp")
        if j % 8 == 2:
            area(5.55 * s, j, 9.5, 2.1, 3.8, 140)
ceiling(0, -24.95, 9.63, 13.1, 6.9, 20)
for s in [-1, 1]:
    for x in [3.47, 6.53]:
        box(s * x, -8, 9.68, 0.22, 27, 0.67, "render")
        for v1, v2 in [(-21.5, -17.54), (-14.5, 2.71)]:
            box(s * x, (v1 + v2) / 2, 10.35, 0.054, v2 - v1, 1.1, "glass")
            rail((s * x, v1, 10.35), (s * x, v2, 10.35), 1.08, 1.25, "metal", 1)
    for y in [-21.49, 2.71]:
        box(s * 5, y, 10.36, 3.04, 0.054, 1.066, "glass")
        rail((s * 3.47, y, 10.36), (s * 6.53, y, 10.36), 1.085, 1.3, "metal", 1)
    # Flush advertising cabinets on the inner fascia, facing the stairs.
    box(5.93 * s, -16.77, 4.025, 0.205, 5.25, 0.98, "shell")
    box(5.93 * s, -16.77, 4.047, 0.24, 5.24, 0.058, "al")
    poster(
        5.728 * s,
        -16.77,
        4.111,
        4.43,
        0.849,
        "MIYAKO  ISLAND" if s < 0 else "ようこそ宮古島へ",
        -s * pi / 2,
    )
    for y in [-19.4, -13.77, -8.76, -4.11, 0.38]:
        post(6.65 * s, y, 4.14, 0.118, 0.194, "lamp")
    area(s * 4.91, -17.71, 12.82, 2.71, 7.1, 786, (0.9, 0.96, 1))
    area(s * 4.96, -4.65, 12.82, 2.71, 8.06, 564, (0.9, 0.96, 1))
stair(0, -8.21, 5.07, 2.64, 8.21, 5.29, 31)
way(0.02, -18.56, 8.32, 5.52, "↑ 送迎デッキ   Observation Deck     会議室  3F", 9.95)
txt("1F    到着ロビー    Arrivals    ↓", 0.02, -18.469, 8.6, 0.31, "display", pi, 4.92)
txt("売店街     Shops     ↑", -10.5, -14.81, 8.41, 0.325, "display", pi, 5.8)
txt("↑   おみやげ    Souvenirs", 12.5, -14.67, 8.45, 0.324, "display", pi, 5.51)
way(-10.5, -14.9, 8.13, 6.26, "← 搭乗口   Gates A・B   |   保安検査場 ↑", 9.34)
way(12.5, -14.76, 8.17, 5.99, "レストラン   Restaurants    →     売店街", 9.34)


def shelf(x, y, z, w, levels, heading):
    box(x, y, z, w, 0.59, 0.15, "wood")
    for s in (-1, 1):
        box(x + s * (w / 2 - 0.026), y, z, 0.052, 0.58, 0.37 * levels + 0.15, "oak")
    for i in range(levels):
        h = z + 0.154 + i * 0.37
        box(x, y, h, w, 0.6, 0.045, "oak")
        box(x, y - 0.312, h, w, 0.027, 0.034, "gold")
        for j in range(round(w / 0.26)):
            u = x - w / 2 + 0.145 + 0.26 * j
            shade = pick(
                ["cherry", "chalk", "iv", "gold", "teal", "blue", "sea", "pink", "wine", "brown"]
            )
            if i % 2 == 1:
                post(u, y, h + 0.045, 0.091, 0.193, shade, 8, 0.075)
                post(u, y, h + 0.238, 0.04, 0.061, "gold", 8)
                post(u, y, h + 0.091, 0.093, 0.086, "iv", 8)
            else:
                box(u, y, h + 0.048, 0.224, 0.42, 0.227, shade)
                box(u, y - 0.213, h + 0.105, 0.15, 0.01, 0.087, "chalk")
                box(u, y + 0.214, h + 0.103, 0.168, 0.013, 0.09, "iv")
    if heading:
        txt(heading, x, y - 0.33, z + 0.12, 0.148, "iv", width=w - 0.17)


run("retail")
for i, name in enumerate(
    [
        "沖縄 DFS",
        "くりーんりーふ",
        "マイパマ",
        "砂 山",
        "山野美",
        "美ら旅",
        "島の駅みやこ",
        "宮古島の雪塩",
        "もりやす",
        "ちょうじ屋",
    ]
):
    s = -1 if i < 5 else 1
    x = s * (11.68 + 9.64 * (4 - i if i < 5 else i - 5))
    part("Shop • " + name)
    box(x, -27.65, 5.07, 9.52, 0.18, 3.86, "render")
    box(x - 4.77, -23.85, 5.07, 0.135, 7.82, 3.94, "iv")
    box(x, -20.07, 8.02, 9.54, 0.38, 1.21, "wood")
    shopfront(x, i, name)
    box(x, -19.852, 8.18, 9.42, 0.12, 0.8, "display")
    txt(
        name,
        x,
        -19.679,
        8.52,
        0.465,
        ["wine", "teal", "brown", "cherry", "blue"][i % 5],
        pi,
        min(len(name) * 0.596, 3.627),
    )
    for k in [-1, 1]:
        box(x + k * 4.57, -20.09, 5.07, 0.33, 0.47, 3.32, "oak")
        glazing(x + k * 3.62, -20.09, 5.1, 1.76, 2.91, 0, 1.8, "glass", "al", ())
        shelf(x + k * 2.17, -26.96, 5.09, 4.1, 6, "")
        shelf(x + k * 2.32, -22.04, 5.09, 3.03, 3, "")
        counter(x + k * 3, -24.24, 5.09, 1.68, "wood")
        for j in [-1, 0, 1]:
            u = x + k * 2.15 + j * 1.12
            post(u, -21.31, 8.56, 0.023, 0.83, "iron")
            post(u, -21.31, 8.45, 0.116, 0.17, "lamp", 10, 0.066)
    area(x, -23.5, 8.78, 6.4, 3.53, 235)
part("Atrium flight board")
for k in [-1, 1]:
    display(k * 6.43, -5.7, 7.11, 3.86, 1.88, "出発便   DEPARTURES", pi / 2 if k < 0 else -pi / 2)
    display(k * 6.56, -5.7, 7.11, 3.86, 1.88, "宮古空港   MIYAKO", -pi / 2 if k < 0 else pi / 2)
    for j in [-1, 1]:
        post(k * 6.43, -5.7 + j * 1.66, 8.98, 0.035, 0.91, "metal")
group("24 | Boarding lounge • gates A & B")
part("Carpet and seating")
box(-31, 0.14, 5.08, 49, 20.92, 0.031, "carpet")
for k in range(5):
    x = -50 + 8.34 * k
    box(x + 2, -0.75, 5.115, 6.1, 12, 0.023, "iv")
    for j in range(6):
        seats(x, -5.68 + j * 1.94, 5.14, 8, 1 if j % 2 == 0 else -1)
for x in [-52, -43, -35, -26, -17, -10]:
    box(x, -10.45, 8.05, 6.89, 0.31, 1.3, "iv")
    if x < -29:
        poster(x, -10.22, 6.14, 5.35, 1.52, "宮古ブルー   MIYAKO", pi)
for x, t in [(-42, "B"), (-14, "A")]:
    part("Boarding desks " + t)
    counter(x, 6.22, 5.13, 4, "blue" if t == "A" else "cherry")
    box(x, 6.22, 7.55, 4.21, 0.32, 1.13, "sign")
    txt("搭乗口   Gate  " + t, x, 6.04, 8.11, 0.56, "display", width=3.6)
    for s in [-1, 1]:
        post(x + s * 1.74, 6.22, 8.68, 0.043, 0.71, "metal")
        box(x + 2.67 * s, 6.16, 5.12, 0.42, 0.89, 1.07, "al")
        box(x + 2.67 * s, 6.16, 6.19, 0.46, 0.92, 0.055, "navy")
        box(x + 2.67 * s, 5.67, 5.9, 0.28, 0.04, 0.127, "go")
    display(x + (4 if t == "B" else -4), 6.82, 6.44, 2.18, 1.25, "那覇   OKINAWA")
    post(x + (4 if t == "B" else -4), 6.82, 5.11, 0.06, 1.35, "metal")
part("Departure checkpoint")
for x in [-19, -24, -29]:
    box(x, -10.5, 5.1, 2.07, 2.54, 1.85, "al")
    box(x, -11.81, 5.92, 1.65, 0.14, 0.85, "coal")
    box(x, -11, 5.72, 1.48, 5.92, 0.18, "iron")
    for j in range(33):
        rod(
            (x - 0.72, -13.78 + 0.17 * j, 5.92), (x + 0.72, -13.78 + 0.17 * j, 5.92), 0.065, "metal"
        )
    for k in [-1, 1]:
        box(x + 2.28 + k * 0.61, -10.83, 5.07, 0.156, 0.69, 2.33, "al")
    box(x + 2.28, -10.83, 7.4, 1.38, 0.69, 0.25, "render")
    box(x + 2.28, -11.19, 7.47, 1.1, 0.04, 0.09, "go")
for x, w in [(-43.2, 26), (-10.96, 8)]:
    glazing(x, -10.5, 5.1, w, 3.12, 0, 1.5, "smoke")
way(-22.86, -13.32, 8.05, 9.18, "保安検査場    Security Check    ↑    A・B", 9.34)
part("West charging counter")
box(-54.15, 0, 5.1, 1.02, 14, 1.03, "oak")
box(-54.15, 0, 6.13, 1.18, 14, 0.064, "wood")
for y in range(-6, 7, 2):
    box(-54.63, y, 6.19, 0.096, 0.55, 0.27, "iv")
    box(-54.56, y, 6.24, 0.045, 0.3, 0.1, "ink")
    post(-53.12, y, 5.1, 0.26, 0.07, "metal")
    post(-53.12, y, 5.16, 0.048, 0.61, "metal")
    post(-53.12, y, 5.77, 0.31, 0.132, "brown", 20)
group("25 | Restaurants and courtyards")
part("Dining room")
for i in range(6):
    x = 13.86 + i * 6.21
    for y in [-5.31, -1, 3.76]:
        box(x, y, 5.07, 1, 0.42, 0.063, "iron")
        post(x, y, 5.12, 0.092, 0.67, "metal")
        box(x, y, 5.79, 1.75, 0.84, 0.09, "oak")
        for k in [-1, 1]:
            seats(x - 0.29, y + k * 0.855, 5.073, 2, k, pick(["brown", "sea", "wood"]))
        for u in [-0.43, 0.43]:
            post(x + u, y, 5.88, 0.147, 0.023, "iv", 16)
            post(x + u + 0.21, y, 5.88, 0.055, 0.16, "glass", 12)
        post(x, y, 7.81, 0.018, 1.52, "iron")
        post(x, y, 7.62, 0.33, 0.27, "wood", 16, 0.11)
        post(x, y, 7.6, 0.27, 0.049, "lamp", 16)
for x, name in [(17, "ぱいぱいのむら"), (34, "宮古そば"), (48, "A&W")]:
    part("Food counter " + name)
    box(x, -9.9, 5.07, 12, 0.34, 4.14, "wood")
    for k in range(4):
        counter(x - 4.5 + 3 * k, -11.56, 5.09, 2.95, "orange")
        poster(
            x - 4.5 + 3 * k,
            -10.15,
            6.62,
            2.88,
            1.12,
            ["島 豚", "海ぶどう", "ソーキそば", "Drink"][k],
        )
    box(x, -11.1, 7.93, 11.96, 0.32, 0.97, "brown")
    txt(name, x, -11.29, 8.4, 0.77, "amber", width=6.67)
for s in [-1, 1]:
    part("Garden " + str(s))
    for i in range(9):
        x = s * (14.5 + i * 3.25)
        y = 9.96
        box(x, y, 5.072, 3.236, 4.03, 0.42, "coral")
        for side in [-1, 1]:
            box(x, y + side * 1.017, 5.49, 3.12, 1.81, 0.056, "brown")
            box(x, y + side * 1.956, 5.49, 3.25, 0.144, 0.134, "shell")
            box(x + 1.54 * side, y, 5.49, 0.155, 3.89, 0.134, "shell")
        box(x, y, 5.485, 3.25, 0.26, 0.139, "shell")
        for j in range(20):
            u = x + (0.56 * (j % 5 - 2)) + U(-0.084, 0.084)
            v = y + (-1.414, -0.604, 0.604, 1.414)[j // 5] + U(-0.07, 0.07)
            oval(
                u, v, 5.68, 0.34, 0.32, U(0.203, 0.28), pick(["lime", "leaf", "olive"]), 11, 7, 0.14
            )
            for f in range(52):
                a = f * 2.39996
                d = U(0.18, 0.392)
                h = U(-0.04, 0.31)
                p = V((u, v, 5.684 + h * 0.66))
                axis = V((cos(a), sin(a), 0))
                r = V((-sin(a), cos(a), 0.27)) * U(0.038, 0.08)
                m = pick(["olive", "lime", "leaf", "leaf"])
                q = p + axis * d + V((0, 0, h * 0.59))
                mid = p.lerp(q, 0.57) + V((0, 0, 0.062))
                for side in [-1, 1]:
                    edge = mid + r * side - V((0, 0, 0.027))
                    face([p, edge - axis * 0.076, edge + axis * 0.055, q, mid][::side], m)
            for k in range(4):
                a = 1.57 * k + U(-0.45, 0.45)
                u1 = u + 0.181 * cos(a)
                v1 = v + 0.181 * sin(a)
                z = U(5.947, 6.113)
                rod((u, v, 5.72), (u1, v1, z), 0.007, "olive", 5)
                m = pick(["iv", "iv", "chalk", "pink", "cherry"])
                for l in range(5):
                    az = a + pi2 * l / 5
                    c = V((u1, v1, z))
                    t = V((cos(az), sin(az), 0.41)) * 0.059
                    r = V((-sin(az), cos(az), 0.06)) * 0.021
                    face(
                        [
                            c,
                            c + t * 0.59 - r,
                            c + t - r * 0.62,
                            c + t * 1.09,
                            c + t + r * 0.62,
                            c + t * 0.59 + r,
                        ],
                        m,
                    )
                oval(u1, v1, z + 0.017, 0.014, 0.014, 0.012, "gold", 6, 3)
group("26 | Offices • meeting • observation")
part("Level three")
for s in [-1, 1]:
    box(s * 8.25, -7, 10.36, 3.44, 24, 0.035, "carpet")
    for y in [-12.6, -9, -5, 0.7]:
        box(s * 8.32, y, 10.4, 2.61, 0.92, 0.78, "oak")
        for k in [-1, 1]:
            seats(s * 8.32 - 0.65, y + k * 0.82, 10.41, 3, k, "brown")
        area(s * 8.25, y, 13.77, 2.45, 3.31, 89)
    glazing(8.25 * s, -3, 10.37, 3.44, 3.7, 0, 1.4)
    poster(8.28 * s, -18.92, 11.61, 2.95, 1.35, "MIYAKO", pi)
    box(8.28 * s, -19.07, 10.37, 3.53, 0.15, 4.03, "render")
    for x in seq(1, 9, 4):
        span((s * x, -26, 14.53), (s * x, 6, 14.53), 0.19, 0.3, "iv")
for i in range(-25, 7, 2):
    box(0, i, 14.41, 20, 0.18, 0.24, "iv")
for i in range(4):
    area(0, -22 + 7 * i, 14.25, 5, 5, 485, (0.93, 0.97, 1))
way(0, 4.22, 12.86, 5.29, "↑ 送迎デッキ   Observation Deck", 14.36)
for x in [-9, 7]:
    seats(x, 9, 10.4, 5, -1, "al")
txt("↓  2F   売店・レストラン   Shops & Dining", 0, 4.31, 13.14, 0.293, "display", pi, 4.76)
for side in [-1, 1]:
    x = 6.87 * side
    for k in [-1, 1]:
        box(x + k * 1.09, 14, 10.4, 0.122, 0.59, 0.41, "al")
        box(x + k * 1.09, 14, 10.4, 0.18, 0.68, 0.063, "metal")
        box(x + k * 1.09, 13.74, 10.78, 0.09, 0.084, 0.51, "metal")
    for i in range(6):
        box(x, 13.77 + 0.102 * i, 10.8, 2.78, 0.088, 0.058, "wood")
    for i in range(4):
        box(x, 13.801, 10.905 + 0.103 * i, 2.78, 0.057, 0.09, "wood")

group("27 | Services • washrooms & lifts")
part("Lift bank")
for z in [0.04, 5.08, 10.39]:
    box(1.45, 3.99, z, 3.68, 2.91, 3.99 if z > 10 else 5.12, "render")
    for j in [-1, 1]:
        box(1.45 + j * 0.42, 2.49, z, 0.828, 0.09, 2.43, "metal")
    box(1.45, 2.43, z + 2.47, 2.11, 0.19, 0.19, "iron")
    txt("▲  " + str(1 + round(z / 5)) + " F", 1.45, 2.318, z + 2.57, 0.155, "amber")
    box(2.69, 2.45, z + 0.91, 0.22, 0.1, 0.45, "coal")
    for j in [1.04, 1.25]:
        rod((2.69, 2.39, z + j), (2.69, 2.36, z + j), 0.036, "led")
part("Public lavatory")
for x, y, z in [(49, -20, 0.04), (-51, -15.42, 5.09)]:
    box(x, y + 2.52, z, 10, 0.19, 3.96, "render")
    for u in [-5, 5]:
        box(x + u, y, z, 0.18, 5.05, 3.86, "render")
    box(x - 0.91, y - 2.47, z, 8.12, 0.16, 3.86, "render")
    box(x + 3.98, y - 2.47, z + 2.57, 2.02, 0.16, 1.27, "render")
    box(x, y - 2.58, z + 2.35, 4.25, 0.12, 0.68, "sign")
    txt("お手洗い   Toilets    →", x, y - 2.66, z + 2.69, 0.37, "display", width=3.77)
    for j in range(5):
        u = x - 4.8 + j * 1.6
        box(u, y + 1.45, z + 0.14, 0.084, 2.14, 2.22, "iv")
        box(u + 0.78, y + 0.34, z + 0.14, 1.49, 0.07, 2.17, "al")
        post(u + 0.78, y + 1.61, z, 0.24, 0.42, "render")
        oval(u + 0.78, y + 1.53, z + 0.425, 0.3, 0.43, 0.088, "iv", 16, 6)
        box(u + 0.78, y + 2.09, z + 0.21, 0.54, 0.32, 0.61, "render")
        box(u + 0.78, y - 1.89, z, 0.98, 0.71, 0.81, "stone")
        oval(u + 0.78, y - 1.89, z + 0.79, 0.35, 0.27, 0.115, "render", 16, 6)
        box(u + 0.78, y - 2.31, z + 1.19, 1.29, 0.08, 1.14, "smoke")
        post(u + 0.78, y - 2.17, z + 0.84, 0.033, 0.27, "metal")
    area(x, y, 3.73 + z, 6, 2, 132)
part("Arrival stairs annex")
for x in [-61, 61]:
    box(x, 2.83, -0.12, 5.11, 18.34, 0.17, "floor")
    stair(x + copysign(0.32, x), -3.91, 0.05, 2.33, 9.1, 5.03, 30, True)
    box(x, 8.61, 4.715, 5.34, 6.87, 0.36, "floor")
    for s in [-1, 1]:
        if x * s > 0:
            box(x + 2.52 * s, 2.83, 0.04, 0.17, 18.34, 5.0, "render")
            if x < 0:
                glazing(x - 2.52, 1, 5.35, 10, 3.51, pi / 2)
                glazing(x - 2.52, 11.31, 5.35, 1.38, 3.51, pi / 2)
                box(x - 2.52, 8.31, 8.11, 0.28, 4.62, 0.79, "iv")
                for t in [6.05, 10.54]:
                    box(x - 2.52, t, 5.07, 0.22, 0.16, 3.26, "metal")
            else:
                glazing(x + 2.52 * s, 4, 5.35, 16, 3.51, pi / 2)
        else:
            box(x + 2.52 * s, 5.74, 0.04, 0.17, 12.52, 5.0, "render")
            glazing(x + 2.52 * s, 1.19, 5.35, 10.38, 3.51, pi / 2)
    box(x + copysign(-2.52, -x), -5.21, 0.04, 0.17, 2.17, 5.03, "render")
    box(x, -5.11, 4.74, 5.25, 2.31, 0.33, "render")
    for y in [-6.31, 12]:
        glazing(x, y, 0.04, 5, 4.91)
        glazing(x, -4 if y < 0 else y, 5.02, 5, 3.83)
    pitched(x, 4, 6.61, 17.24, 9.07, 1.86, 0)
    box(x, -5.3, 5, 5.37, 2.83, 0.24, "render")
    for h in [4.53, 4.84]:
        box(x, -6.32, h, 5.67, 0.47, 0.14, "al")
    area(x, 4, 8.51, 3.75, 10.8, 271)
for s in [-1, 1]:
    box(s * 5, -16.02, 10.003, 3.12, 3.03, 0.36, "floor")
    for y in [-14.5, -17.54]:
        rail((s * 3.48, y, 10.36), (s * 6.5, y, 10.36), 1.12, 1.32, "metal", 2)

group("29 | Concourse • fixtures and details")
part("Flight and baggage information")
for x in [-39, -28, -18]:
    for j in [-1, 1]:
        u = x + 1.75 * j
        box(u, -15.88, 1.82, 0.77, 0.17, 0.49, "ink")
        box(u, -15.974, 1.864, 0.689, 0.023, 0.391, "blue" if x == -39 else "cherry")
        post(u, -15.89, 1.06, 0.034, 0.76, "metal")
        txt("ANA" if x == -39 else "JTA", u, -15.993, 2.062, 0.27, "display", width=0.48)
for x in [21.5, 43]:
    for k in [-1, 1]:
        for i in range(3):
            y = -1.66 + i * 3.94
            box(x + 2.63 * k, y, 0.347, 1.52, 0.046, 0.051, "gold")
            box(x + k * (2.63 + 0.84), y, 0.122, 0.04, 0.72, 0.226, "gold")
        for j in range(2):
            y = 0.53 + j * 4.61 + 0.05 * k
            box(x + k * 2.63, y, 0.567, 0.79, 0.93, 0.41, pick(["navy", "brown", "slate"]))
            for s in [-1, 1]:
                box(x + k * 2.63 + s * 0.256, y, 0.97, 0.046, 0.927, 0.016, "metal")
                box(x + k * 2.63 + s * 0.256, y - 0.46, 0.596, 0.046, 0.029, 0.366, "metal")
for j in range(4):
    x = 11 + j * 11.37
    box(x, 7.43, 3.82, 9.54, 0.28, 0.32, "iron")
    for i in range(67):
        box(x - 4.66 + i * 0.142, 7.26, 3.83, 0.04, 0.094, 0.289, "metal")
for i in range(9):
    x = 11.63 + i * 0.57
    post(x, -9.13, 0.11, 0.032, 0.81, "metal")
    box(x, -9.14, 0.74, 0.47, 0.43, 0.237, "al")
    for u in [-0.2, 0.2]:
        rod((x + u, -9.45, 0.25), (x + u, -9.45, 1.19), 0.025, "metal")
        rod((x + u, -9.51, 0.15), (x + u, -8.84, 0.15), 0.022, "metal")
        for y in [-9.43, -8.92]:
            rod((x + u - 0.03, y, 0.12), (x + u + 0.03, y, 0.12), 0.079, "iron")
    box(x, -9.45, 1.16, 0.51, 0.04, 0.04, "blue")
part("Stone floor inlays")
for s in [-1, 1]:
    box(6.52 * s, -8, 4.03, 0.23, 27, 0.69, "render")
    box(6.52 * s, -24.94, 4.21, 0.24, 6.91, 0.43, "render")
    box(5 * s, -21.46, 4.24, 3.27, 0.15, 0.44, "al")
for i in range(8):
    a = pi * i / 4
    p = (5.4, -25.98)
    face(
        [
            (p[0] + r * cos(a + d), p[1] + r * sin(a + d), 0.052)
            for d, r in [(0, 1.89), (0.3927, 1.06), (0.7854, 1.89)]
        ],
        "navy",
    )
    face(
        [
            (p[0] + r * cos(a + d), p[1] + r * sin(a + d), 0.054)
            for d, r in [(0, 1.89), (0.3927, 2.1), (0.7854, 1.89)]
        ],
        "clay",
    )
    ribbon(arc(*p, 2.136, 45 * i, 45 * i + 45, 8), 0.14, 0.051, "clay")
part("Corridor gate signs")
for x, title in [(-44, "6"), (11.5, "5"), (53, "3")]:
    way(x, 18.66, 7.71, 2.87, "搭乗口   " + title, 8.97)
    for s in [-1, 1]:
        box(x + 1.46 * s, 18.98, 5.07, 0.16, 0.27, 3.52, "metal")
for j in range(13):
    x = -51 + 8.4 * j
    area(x, 16, 8.18, 4.12, 2.13, 46)
    box(x, 16, 8.13, 0.79, 0.65, 0.17, "iv")
    box(x, 16, 8.09, 0.7, 0.59, 0.08, "led")
    for k in [-1, 1]:
        post(x + 0.22 * k, 16, 8.21, 0.022, 1.67, "metal")
        portals = [-46, -10.1, 49] if k < 0 else [-44, 11.5, 53]
        for i in range(28):
            u = x - 4.05 + i * 0.3
            if min(abs(u - g) for g in portals) > 1.78:
                box(u, 16 + k * 2.76, 5.08, 0.3, 0.097, 0.27, "al")
part("Lounge seats and gate fronts")
for x in [-43, -27, -12]:
    for y in [-8.66, 2.2]:
        box(x, y, 5.128, 0.34, 0.43, 1.05, "oak")
        box(x, y, 6.17, 0.42, 0.49, 0.12, "metal")
        for k in [-1, 1]:
            box(x + 0.11 * k, y - 0.22, 5.93, 0.086, 0.046, 0.142, "iron")
for x in [-53, -34, -18]:
    for y in [-4, 3]:
        box(x, y, 8.29, 0.22, 0.19, 0.79, "tin")
        box(x, y, 8.21, 0.31, 0.31, 0.13, "iv")
        post(x, y, 8.11, 0.085, 0.101, "coal")
for x in [-42, -14]:
    for u in [-1.2, 1.2]:
        post(x + u, 5.33, 5.135, 0.136, 0.08, "metal")
        post(x + u, 5.21, 5.135, 0.029, 1.08, "metal")
        box(x + u, 5.16, 6.14, 0.337, 0.04, 0.271, "teal")
part("Administration office lighting")
for s in [-1, 1]:
    for i in [-12.6, -9, -5, 0.7]:
        box(s * 8.21, i, 13.21, 1.9, 0.31, 0.073, "led")
        for k in [-1, 1]:
            post(s * 8.21 + 0.69 * k, i, 13.26, 0.021, 1.18, "metal")
            box(s * 8.21 + 0.61 * k, i, 11.19, 0.34, 0.31, 0.04, "iv")
            post(s * 8.21 + 0.33 * k, i, 11.2, 0.049, 0.142, "glass")
    glazing(s * 6.59, -8.1, 10.37, 12.5, 3.92, pi / 2, 2, "glass")

run("upper")
run("amenities")

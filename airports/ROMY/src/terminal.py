group("10 | Terminal • envelope")
part("Foundation / porches")
box(0, -8, -0.095, 112, 41, 0.113, "floor")
box(0, -33.25, -0.09, 142, 9.5, 0.198, "paving")
for x in [-40.25, 0, 40.25]:
    box(x, -28.66, 0.038, 4.56, 0.35, 0.076, "metal")
    box(x, -29.44, 0.11, 4.32, 1.14, 0.012, "slate")
    for j in range(43):
        box(x, -29.98 + 0.026 * j, 0.122, 4.27, 0.012, 0.004, "tin")
for s in [-1, 1]:
    box(s * 57.5, -16.3, 0, 3, 24.4, 5.05, "shell")
    # The arrival wing links to the outer stairs.
    box(s * 57.5, 5.94, 0, 3, 12.88, 5.05, "shell")
    box(s * 57.5, -2.3, 3.31, 3, 3.6, 1.74, "shell")
    box(s * 58, -2.3, -0.08, 4.2, 3.6, 0.127, "floor")
    box(s * 58, 8.6, 4.7, 4.2, 4.2, 0.372, "floor")
    for y in (-26, -20, -14, -8, -3.7, 4, 10):
        box(s * 54.9, y, 0, 0.78, 0.78, 10.48, "shell")
    for x in range(6, 55, 8):
        for y in (-27, -13, 9):
            if s == 1 and x == 54 and y == 9:
                box(54, 9, 0, 0.62, 0.62, 4.67, "render")
                for v in [7.06, 10.48]:
                    box(54, v, 5.07, 0.49, 0.41, 4.13, "render")
                box(54, 8.79, 8.77, 0.51, 4.06, 0.39, "render")
            elif s == -1 and x == 46 and y == 9:
                # Carry the gallery link on its jambs and retain the ground-floor column.
                box(-46, 9, 0, 0.62, 0.62, 4.67, "render")
                for u in [-48.27, -43.73]:
                    box(u, 9, 5.07, 0.34, 0.6, 4.01, "render")
                box(-46, 9, 8.58, 4.9, 0.61, 0.49, "render")
            else:
                box(s * x, y, 0, 0.62, 0.62, 9.96, "render")
            box(s * x, y, 0, 0.7, 0.7, 0.34, "stone")
part("Level 2 / atrium openings")
for x, w, y, d in [
    (-33, 50, -8, 41),
    (33, 50, -8, 41),
    (0, 16, 9, 7),
    (0, 16, -25, 7),
    (0, 7, -3.12, 17.24),
    (-7.25, 1.5, -8, 27),
    (7.25, 1.5, -8, 27),
]:
    box(x, y, 4.67, w, d, 0.4, "floor")
for s in [-1, 1]:
    for x in [3.52, 6.54]:
        for v1, v2 in [(-21.5, -11.74), (-8.12, 5.5)]:
            if x == 3.52 and v1 == -21.5:
                continue
            rail((s * x, v1, 5.07), (s * x, v2, 5.07), 1.12, 1.6, "metal", 1)
            box(s * x, (v1 + v2) / 2, 5.07, 0.035, v2 - v1, 1.03, "glass")
            box(s * x, (v1 + v2) / 2, 5.07, 0.093, v2 - v1, 0.14, "al")
        a = -11.74 if x == 3.52 else -21.5
        box(s * x, (a + 5.5) * 0.5, 4.14, 0.2, 5.5 - a, 0.93, "render")
    for v in [-21.5, 5.5]:
        rail((s * 3.5, v, 5.07), (s * 6.5, v, 5.07), 1.12, 1.5)
    box(s * 5, -9.93, 4.67, 3.02, 3.62, 0.4, "floor")
    for y in [-11.74, -8.12]:
        rail((s * 3.5, y, 5.07), (s * 6.5, y, 5.07), 1.12, 1.4, "metal", 1)
rail((-3.52, -21.57, 5.07), (3.52, -21.57, 5.07), 1.12, 1.41, "metal", 1)
box(0, -21.57, 5.07, 7.04, 0.042, 1.06, "glass")
box(0, -21.57, 5.07, 7.04, 0.106, 0.13, "al")
for s in [-1, 1]:
    box(s * 6.01, -20.04, 3.953, 0.48, 14.2, 0.726, "shell")
    box(s * 3.21, -21.747, 3.965, 6.43, 0.485, 0.734, "shell")
    for i in range(4):
        post(s * (0.77 + 1.49 * i), -21.747, 3.923, 0.117, 0.047, "lamp")
    box(s * 5, -21.57, 5.07, 2.96, 0.042, 1.06, "glass")
part("Doors / curtain walls")
for x, w in [(-51, 11), (-18.7, 32.8), (18.7, 32.8), (51, 11)]:
    glazing(x, -28.5, 0, w, 4.65, 0, 1.52, "glass", "metal")
for x, name in [
    (-40.25, "出発口    Departures"),
    (0, "中央口    Main Entrance"),
    (40.25, "到着口    Arrivals"),
]:
    doors(x, -28.5, 0.018, name)
    if x:
        for s in [-1, 1]:
            glazing(x + 3.65 * s, -28.5, 0, 2.79, 4.65)
    box(x, -28.5, 3.43, 4.52, 0.3, 1.24, "render")
box(0, -28.5, 4.66, 116, 0.56, 0.83, "shell")
for s in [-1, 1]:
    glazing(34 * s, -28.48, 5.08, 46, 4.95, 0, 1.85, "smoke", "iv")
    glazing(57.8 * s, -10.97, 5.06, 35.06, 4.9, pi / 2, 1.65, "smoke")
    glazing(57.8 * s, 11.6, 5.06, 1.82, 4.9, pi / 2, 1.8, "smoke")
    box(57.8 * s, 8.61, 8.27, 0.18, 4.23, 1.7, "iv")
    # Staggered side elevation at the ticketing and baggage wings.
    for y in [-26, -21, -16, -11, -6, 2, 7, 11]:
        box(59.09 * s, y, 0.025, 0.28, 0.48, 4.96, "iv")
        box(59.18 * s, y, 0.051, 0.32, 0.58, 0.67, "stone")
    for y in [-23.4, -18.4, -13.4, -8.4]:
        glazing(s * 59.046, y, 2.44, 4.18, 1.57, pi / 2, 1.04, "smoke", "al", (0.25,))
        box(59.21 * s, y, 4.04, 0.76, 4.42, 0.15, "render")
        box(59.16 * s, y, 2.34, 0.38, 4.29, 0.11, "iv")
        box(59.047 * s, y, 0.12, 0.21, 4.72, 0.35, "stone")
        for h in [0.67, 2.24, 4.32]:
            box(59.035 * s, y, h, 0.084, 4.99, 0.029, "stone")
    for y in [-25.8, -10.7]:
        box(59.09 * s, y, 0.1, 0.32, 1.81, 2.18, "al")
        box(59.28 * s, y, 0.1, 0.12, 0.039, 2.12, "iron")
        for v in [-0.107, 0.107]:
            box(59.33 * s, y + v, 1.13, 0.091, 0.039, 0.34, "metal")
        for j in range(8):
            box(59.26 * s, y, 0.27 + j * 0.058, 0.078, 1.52, 0.025, "tin")
    box(s * 58.65, -16.29, 4.74, 1.1, 24.81, 0.47, "shell")
    for y in [-26, -16, -6, 4, 11]:
        box(58 * s, y, 5, 1.03, 0.65, 6, "shell")
    gate = 49 if s > 0 else 46
    for u, v in (
        [(7, gate - 2.3), (gate + 2.3, 57)]
        if s > 0
        else [(7, 7.79), (12.41, gate - 2.3), (gate + 2.3, 57)]
    ):
        glazing((u + v) * 0.5 * s, 7.28, 5.07, v - u, 4.73, 0, 1.95, "glass")
    box(gate * s, 7.28, 8.14, 4.63, 0.23, 1.77, "render")
    for u in [-2.28, 2.28]:
        if s > 0 and u > 0:
            glazing(s * gate + u, 11.15, 5.07, 2.21, 3.99, pi / 2)
            box(s * gate + u, 8.67, 8.01, 0.24, 2.8, 1.05, "render")
            for y in [7.34, 9.99]:
                box(s * gate + u, y, 5.07, 0.26, 0.12, 3.06, "al")
        else:
            glazing(s * gate + u, 9.76, 5.07, 4.97, 3.99, pi / 2)
    box(gate * s, 9.78, 9.06, 4.72, 5, 0.28, "render")
    box(31 * s, 12.2, 0, 54, 0.4, 4.67, "render")
    for j in range(6):
        x = s * (10 + 8 * j)
        box(x, 12.45, 0.03, 5.6, 0.09, 3.22, "tin")
        for i in range(19):
            box(x, 12.52, 0.16 + i * 0.162, 5.5, 0.056, 0.034, "metal")
        box(x, 12.59, 3.32, 5.9, 0.36, 0.16, "al")
    glazing(s * 5.7, 12.26, 0.05, 3.4, 4.55)
    glazing(s * 5.7, 12, 5.07, 3.4, 4.7)
for h in [0, 5.07]:
    glazing(0, 12.2, h, 8, 4.63)
part("Upper floor and observation terraces")
for s in [-1, 1]:
    box(s * 33, -11.72, 9.87, 50, 33.56, 0.28, "render")
    for j in range(4):
        xc = 17 + 7.35 * j
        pad([(s * (xc - 3.7), 4.9), (s * (xc + 3.7), 4.9), (s * xc, 8.1)], 9.87, 0.33, "render")
        for side in [-1, 1]:
            wall(s * (xc + side * 3.7), 4.9, s * xc, 8.1, 9.36, 0.86, "render", 0.34)
            rail((s * (xc + side * 3.7), 4.9, 10.22), (s * xc, 8.1, 10.22), 1, 1.13, "metal", 4)
        box(s * xc, 10.51, 9.38, 0.56, 5.64, 0.71, "render")
        span((s * xc, 6.1, 10.18), (s * xc, -5.94, 11.03), 0.61, 0.76, "render")
        span((s * xc, 6.08, 10.49), (s * xc, -4.1, 13.1 if xc < 28 else 11.72), 0.52, 0.36, "shell")
        span(
            (s * xc, -4.1, 10.17), (s * xc, -4.1, 13.02 if xc < 28 else 11.71), 0.42, 0.59, "render"
        )
        box(s * xc, -5.71, 9.89, 0.66, 0.84, 1.12, "render")
    box(49 * s, 8.6, 9.87, 17.99, 7.6, 0.28, "render")
    box(s * 58, -8, 9.79, 0.6, 41, 1.07, "shell")
    for y in [-23, -14, -5, 4]:
        box(s * 58.6, y, 10.22, 0.17, 8.92, 0.14, "iv")
    box(s * 8.52, -11.57, 9.99, 4.04, 33, 0.37, "paving")
    for y, d in [(-24.78, 6.51), (3.81, 2.23)]:
        box(s * 5, y, 10, 3, d, 0.36, "floor")
    for y in range(-21, 8, 6):
        box(s * 7.15, y, 10, 0.64, 0.64, 5.4, "shell")
    for a, b in [(-20.82, -17.5), (-14.53, 6.2)] if s > 0 else [(-20.82, 6.2)]:
        glazing(s * 10, (a + b) / 2, 10.33, b - a, 3.88, pi / 2, 1.98, "glass", "iv")
    box(10 * s, -21.66, 10.32, 0.19, 1.68, 4.076, "iv")
    box(s * 34, -28.6, 9.72, 46, 0.56, 1, "shell")
    box(s * 49, 11.1, 9.72, 17.1, 0.54, 1, "shell")
    box(s * 25.45, 5.11, 9.64, 30.6, 0.5, 0.56, "render")
    for y in [-24, -18, -12, -6, 0, 6, 11]:
        box(s * 44, y, 10, 0.72, 0.72, 1.23 if y > 3 else 2.1, "shell")
for y, d in [(-19, 18), (6, 12)]:
    box(0, y, 10, 7.02, d, 0.36, "floor")
for s in [-1, 1]:
    pad([(0, 5), (s * 14, 5), (s * 14, 12), (s * 6.4, 21), (0, 21)], 10, 0.4, "paving")
    rail((s * 14, 5, 10.4), (s * 14, 12, 10.4), 1.6, 1.4, "metal", 9)
    rail((s * 14, 12, 10.4), (s * 6.4, 21, 10.4), 1.6, 1.4, "metal", 9)
rail((-6.4, 21, 10.4), (6.4, 21, 10.4), 1.44, 1.59, "metal", 5)
for s in [-1, 1]:
    glazing(5.9 * s, 6, 10.36, 8.2, 4.2, 0, 1.6, "glass", "iv")
glazing(0, -22.5, 10.32, 20, 4.04, 0, 1.42, "glass", "iv")
for side in [-1, 1]:
    glazing(side * 2.47, 5.84, 10.4, 1.75, 2.72, 0, 2.0, "glass", "metal", (0.045, 0.95))
    for h in [11.29, 11.77]:
        box(2.47 * side, 5.788, h, 1.68, 0.012, 0.048, "chalk")
box(0, 5.88, 13.02, 6.78, 0.31, 0.22, "al")
box(0, 5.68, 13.03, 0.35, 0.105, 0.11, "coal")
box(0, 6, 13.14, 3.6, 0.2, 1.4, "iv")
txt("M I Y A K O", 0, 21.27, 12.49, 1.27, "wine", pi, 9.8, thick=0.09)
for x in range(-5, 6):
    box(x, 21.07, 10.37, 0.055, 0.11, 2.53, "iron")
box(0, 21.05, 12.32, 10, 0.08, 0.082, "metal")
group("11 | Ryukyu tile • folded roofs")
for s in [-1, 1]:
    part("Lateral hip " + str(s))
    folded_peak(
        39.9 * s,
        -9.2,
        11.53,
        18.6,
        [
            (s * x, y)
            for x, y in [(39.9, -30.6), (61, -10.8), (40.4, 7.41), (23.67 if s > 0 else 19.3, -9)]
        ],
    )
    pitched(35.1 * s, -16.53, 25.85, 43.45, 10.68, 4.73, pi / 2, "peach")
    # The outer roof wraps a stair return. Its smaller gable overlaps the main valley.
    pitched(56.7 * s, -11.1, 10.4, 27.6, 9.96, 2.56, 0)
    for end in [-24.81, 2.61]:
        face(
            [(56.7 * s - 5.03, end, 9.77), (56.7 * s + 5.03, end, 9.77), (56.7 * s, end, 12.24)],
            "shell",
        )
    for v in [-24.33, -12.16, 1.82]:
        box(s * 56.83, v, 9.76, 0.48, 0.48, 1.56, "iv")
    pitched(33.7 * s, -27, 15, 12.8, 9.95, 3.85, 0)
    folded_peak(
        33.7 * s,
        -32.72,
        9.96,
        13.42,
        [(s * x, y) for x, y in [(33.7, -39.52), (40.14, -32.72), (33.7, -26.53), (27.27, -32.72)]],
    )
    for k in [-1, 1]:
        span((s * 33.7, -38.96, 9.56), (s * 33.7 + k * 6.26, -32.72, 9.56), 0.47, 0.42, "iv")
        span(
            (s * 33.7 + k * 4.43, -34.29, 9.58),
            (s * 33.7 + k * 4.43, -28.28, 8.57),
            0.41,
            0.45,
            "shell",
        )
        span(
            (s * 33.7 + k * 4.43, -34.29, 9.49),
            (s * 33.7 + k * 4.43, -28.28, 9.49),
            0.41,
            0.36,
            "shell",
        )
    # Folded fascias, inner curbs and braces
    corners = [(39.9 * s + dx, -9.2 + dy) for dx, dy in [(15, 0), (0, 15), (-15, 0), (0, -15)]]
    for u, v in zip(corners, corners[1:] + corners[:1]):
        wall(*u, *v, 10.14, 1.39, "shell", 0.28)
        wall(*u, *v, 11.5, 0.42, "iv", 0.51)
        for j in range(5):
            x, y = V(u).lerp(V(v), j / 5)
            box(x, y, 10, 0.29, 0.3, 2.01, "render")
    for k in [-1, 1]:
        x = 35.1 * s + k * 21.66
        if s == 1 and k == -1:
            for t in [-1, 1]:
                face(
                    [(x, -17 + 12.47 * t, 10.4), (x, -17 + 5 * t, 10.4), (x, -17 + 5 * t, 13.23)],
                    "shell",
                )
            face([(x, -22, 13.23), (x, -12, 13.23), (x, -17, 15.12)], "shell")
            continue
        face([(x, -29.47, 10.4), (x, -4.53, 10.4), (x, -17, 15.12)], "shell")
        for j in range(-5, 6):
            y = -17 + j * 2
            box(x, y, 10.14, 0.38, 0.21, 4.68 - abs(j) * 0.72, "iv")
    for y in [-28.3, -5.7]:
        box(35.1 * s, y, 10.1, 43.3, 0.38, 1.24, "shell")
    # The roof braces spring from the columns at the edges of the void.
    for y in [-13, -7, -1]:
        x = s * 6.71
        box(x, y, 10.35, 0.32, 0.39, 4.18, "iv")
        span((x, y, 13.12), (s * 5.58, y, 14.5), 0.226, 0.241, "iv")
        span((x, y, 13.12), (s * 7.86, y, 14.5), 0.226, 0.241, "iv")
        box(s * 5.6, y, 14.32, 8.13, 0.318, 0.293, "iv")
    # Clerestory at gable ends
    for y in [-33.22, -20.73]:
        face([(33.7 * s - 7.3, y, 9.83), (33.7 * s + 7.3, y, 9.83), (33.7 * s, y, 13.5)], "shell")
    for j in range(6):
        x = s * (15 + j * 7)
        box(x, -29, 5, 0.51, 0.68, 5.45, "shell")
        span((x, -29, 8), (x, -31, 10.27), 0.26, 0.28, "iv")
    part("Twin crown " + str(s))
    # The paired high roofs stop along the cheeks of the raised skylight.
    crown_loop = [
        (1.84, -26.86),
        (3.76, -26.86),
        (20.9, -10.83),
        (20.9, -6.55),
        (13.1, 8.31),
        (1.84, 9.32),
    ]
    top = V((s * 7.12, -8.74, 21.68))
    for i, (left, right) in enumerate(zip(crown_loop, crown_loop[1:])):
        a = V((left[0] * s, left[1], 14.74))
        b = V((right[0] * s, right[1], 14.74))
        tiled(a, b, top, top, "peach")
        cap(a, top, 0.135)
        if i == 4:
            cap(b, top, 0.135)
        # Slender colonnade and recessed dark-glazed clerestories.
        lo = V((s * 7, -9, 14.74))
        c = a.lerp(lo, 0.103)
        d = b.lerp(lo, 0.103)
        span(c - V((0, 0, 0.62)), d - V((0, 0, 0.62)), 0.48, 0.62, "iv")
        if not (s == 1 and i == 1):
            span(c - V((0, 0, 3.92)), d - V((0, 0, 3.92)), 0.29, 0.71, "shell")
        if s == 1 and i == 1:
            for p, q in [(c, c.lerp(d, 0.35)), (c.lerp(d, 0.866), d)]:
                wall(p.x, p.y, q.x, q.y, 10.39, 3.83, "smoke", 0.063)
        else:
            wall(c.x, c.y, d.x, d.y, 10.39, 3.83, "smoke", 0.063)
        n = max(1, round((c - d).length / 1.43))
        for j in range(n + 1):
            u = c.lerp(d, j / n)
            if s == 1 and i == 1 and 0.35 < j / n < 0.866:
                continue
            box(u.x, u.y, 10.24, 0.102, 0.112, 4.06, "al")
            if j % 3 == 0:
                box(u.x, u.y, 10.19, 0.32, 0.34, 4.34, "render")
                box(u.x, u.y, 10.29, 0.44, 0.49, 0.49, "shell")
                box(u.x, u.y, 13.7, 0.49, 0.48, 0.35, "shell")
    a = V((1.84 * s, -26.86, 14.74))
    b = V((1.84 * s, 9.32, 14.74))
    c = V((1.84 * s, -8.74, 19.19))
    # Inward-facing slopes, flashed where they join the glass.
    for v in [a, b]:
        tiled(v, c, top, top, "terracotta")
        span(v, c, 0.34, 0.24, "valley")
        span(v + V((0, 0, 0.08)), c + V((0, 0, 0.08)), 0.21, 0.13, "al")
    post(*top, 0.236, 0.49, "iv", 12, 0.128)
    post(top.x, top.y, 22.03, 0.142, 0.19, "iron")
    post(top.x, top.y, 22.13, 0.043, 1.28, "iron")
    for y in [-21, -15, -9, -3, 3]:
        span((s * 8.88, y, 13.24), (s * 11.05, y, 14.45), 0.29, 0.33, "shell")
part("Glass ridge")
for side in [-1, 1]:
    for i in range(32):
        y = -27.76 + i * 1.19
        z = 15.68 + 4.52 * (1 - abs(i / 16 - 1))
        e = 15.68 + 4.52 * (1 - abs((i + 1) / 16 - 1))
        a = V((0, y, z))
        b = V((side * 1.82, y, z - 0.81))
        c = V((side * 1.82, y + 1.19, e - 0.81))
        d = V((0, y + 1.19, e))
        face([a, b, c, d], "glass")
        span(a, b, 0.09, 0.125, "al")
        span(b, c, 0.13, 0.16, "metal")
        span(a, d, 0.085, 0.12, "metal")
        span(a.lerp(b, 0.52), d.lerp(c, 0.52), 0.064, 0.084, "al")
        face([b, c, (side * 1.82, y + 1.19, 14.38), (side * 1.82, y, 14.38)], "smoke")
        if i % 2 == 0:
            span((side * 1.82, y, 14.41), b, 0.092, 0.118, "iv")
        if side == 1 and i % 2 == 0:
            span((-1.82, y, z - 0.97), (1.82, y, z - 0.97), 0.102, 0.115, "al")
            span((0, y, z - 0.9), (0, y, z - 0.027), 0.053, 0.053, "al")
    for y in [-27.76, 10.32]:
        face(
            [(0, y, 14.37), (0, y, 15.68), (1.82 * side, y, 14.87), (1.82 * side, y, 14.37)],
            "glass",
        )
        span((0, y, 15.68), (side * 1.82, y, 14.87), 0.162, 0.171, "al")
        box(side * 0.94, y, 14.35, 0.092, 0.138, 0.89, "al")
        box(0, y, 14.34, 0.1, 0.17, 1.35, "al")
part("Sign and central balcony")
for s in (-1, 1):
    pts = [(0, -22.05), (s * 11.9, -18.84), (s * 17.28, -26.17), (s * 8.61, -34.9), (0, -30.31)]
    pad(pts, 9.55, 0.75, "shell")
    pad(pts, 10.3, 0.065, "sea")
    for a, b in zip(pts[2:], pts[3:]):
        span((*a, 10.65), (*b, 10.65), 0.48, 1.18, "shell")
        span((*a, 11.27), (*b, 11.27), 0.59, 0.12, "iv")
    for a, b in zip(pts[2:], pts[3:]):
        span((*a, 9.49), (*b, 9.49), 0.42, 0.36, "iv")
        span((*a, 9.23), (*b, 9.23), 0.24, 0.18, "stone")
        rail((*a, 11.25), (*b, 11.25), 0.48, 1.52, "al", 2)
    for x in (1.5, 4.6, 7):
        box(x * s, -31.22, 10.27, 0.13, 0.24, 3.17, "iron")
        box(x * s, -30.4, 10.37, 0.13, 2.36, 0.19, "iron")
for z in [12.56, 13.46]:
    box(0, -31.29, z, 14.14, 0.112, 0.091, "iron")
    for s in [-1, 1]:
        span((s * 7, -31.23, z), (s * 7, -28.51, 10.51), 0.09, 0.11, "metal")
txt("宮 古 空 港", 0, -31.46, 13.11, 2.85, "cherry", 0, 14, thick=0.18)
group("12 | Curbside • tiled porte cochère")
for i in range(-7, 8):
    x = i * 9.3
    part("Gable bay %02d" % (i + 8))
    if i:
        pitched(x, -33.9, 9.34, 10.6, 5.14, 2.47, 0)
        for k in [-1, 1]:
            span((x + 4.67 * k, -39.14, 4.69), (x, -39.14, 7.16), 0.48, 0.19, "render")
            span((x + 4.67 * k, -38.9, 4.46), (x, -38.9, 6.94), 0.3, 0.155, "iv")
            for j in range(17):
                u = (0.13 + 0.27 * j) * k
                rod(
                    (x + u, -39.24, 7.61 - 0.529 * abs(u)),
                    (x + u, -39.42, 7.61 - 0.529 * abs(u)),
                    0.094,
                    "terracotta",
                    10,
                )
        if i:
            rod((x, -39.11, 7.76), (x, -39.63, 7.76), 0.19, "iv", 16)
            rod((x, -39.62, 7.76), (x, -39.67, 7.76), 0.142, "clay", 16)
            rod((x, -39.667, 7.76), (x, -39.689, 7.76), 0.087, "shell lime", 16)
            for j in range(6):
                t = pi2 * j / 6
                oval(
                    x + 0.045 * cos(t),
                    -39.69,
                    7.76 + 0.045 * sin(t),
                    0.021,
                    0.009,
                    0.021,
                    "sienna",
                    8,
                    4,
                )
    else:
        for k in [-1, 1]:
            pitched(3.56 * k, -33.8, 3.08, 10.6, 5.29, 1.21, 0)
            a = 2.08 * k
            face(
                [(0, -39.64, 7.43), (a, -39.64, 5.46), (a, -28.42, 5.46), (0, -28.42, 7.43)],
                "glass",
            )
            for j in range(16):
                v = -39.66 + j * 0.744
                span((0, v, 7.45), (a, v, 5.45), 0.078, 0.102, "al")
            for t in seq(0, 1, 5):
                box(a * t, -34.13, 7.38 - t * 2.02, 0.124, 11.39, 0.143, "al")
            box(a, -38.38, 0.11, 0.62, 0.69, 5.4, "render")
            for t in [-39.54, -38.98]:
                span((0, t, 7.32), (a, t, 5.32), 0.24, 0.28, "render")
            box(3.34 * k, -29.64, 10.22, 0.57, 0.76, 4.14, "render")
            rod((3.56 * k, -39.23, 6.56), (3.56 * k, -39.46, 6.56), 0.203, "iv", 16)
            rod((3.56 * k, -39.45, 6.56), (3.56 * k, -39.51, 6.56), 0.127, "clay", 16)
            rod((3.56 * k, -39.5, 6.56), (3.56 * k, -39.52, 6.56), 0.065, "ridge", 12)
            span((3.56 * k, -39.26, 6.36), (2.07 * k, -39.26, 5.15), 0.14, 0.11, "iv")
            span((3.56 * k, -39.26, 6.36), (5 * k, -39.26, 5.15), 0.14, 0.11, "iv")
        box(0, -29.47, 13.69, 6.69, 0.72, 0.61, "iv")
    for y in (-38.2, -30.1):
        if abs(abs(x - 4.65) - 41.85) < 0.2:
            for shift in [-2.38, 2.38]:
                box(x - 4.65 + shift, y, 0.11, 0.45, 0.49, 4.39, "shell")
            box(x - 4.65, y, 4.19, 5.23, 0.54, 0.52, "render")
            continue
        box(x - 4.65, y, 0, 0.59, 0.62, 5.12, "shell")
        box(x - 4.65, y, 0, 0.71, 0.71, 0.46, "cement")
        if i:
            box(x, y, 4.38, 9.37, 0.47, 0.47, "shell")
        for side in (-1, 1):
            span((x - 4.65, y, 3.35), (x - 4.65 + side * 1.25, y, 4.55), 0.25, 0.29, "iv")
        if i:
            box(x, y + 0.18, 4.31, 2.52, 0.24, 0.057, "led")
    box(x - 4.65, -34, 4.55, 0.45, 10.36, 0.6, "shell")
    rod((x - 4.65, -34, 4.31), (x - 4.65, -34, 5.11), 0.103, "tin")
    if i % 2 == 0:
        area(x, -34, 4.4, 4, 2, 125)
for y in [-38.2, -30.1]:
    box(69.75, y, 0, 0.6, 0.6, 5.07, "shell")
for s in (-1, 1):
    part("Covered walk " + str(s))
    pitched(41.85 * s, -52.9, 5.65, 29.5, 4.91, 1.53, 0)
    for y in seq(-65, -50, 3) + [-39.32]:
        for k in (-1, 1):
            box(41.85 * s + 2.36 * k, y, 0, 0.4, 0.4, 4.73, "shell")
        box(41.85 * s, y, 4.42, 5, 0.42, 0.42, "shell")
    pitched(52 * s, -68.1, 5.8, 104, 3.49, 1.54, pi / 2)
    for x in range(2, 105, 5):
        for y in (-70.36, -65.84):
            if x != 42:
                box(x * s, y, 0, 0.32, 0.36, 3.53, "shell")
            else:
                box(x * s, y, 3.07, 10.36, 0.36, 0.34, "shell")
                for v in [-2.38, 2.38]:
                    box(41.85 * s + v, y, 0.03, 0.32, 0.38, 3.12, "shell")
        box(x * s, -68.1, 3.11, 0.26, 5.12, 0.33, "shell")
group("13 | Apron gallery")
for s in [-1, 1]:
    part("Elevated corridor " + str(s))
    box(28 * s, 16, 4.39, 56, 6, 0.68, "render")
    for y in [13.04, 18.96]:
        portals = ([49] if s > 0 else [10.1, 46]) if y < 16 else ([11.5, 53] if s > 0 else [44])
        cuts = [0] + [x + d for x in portals for d in [-1.55, 1.55]] + [56]
        for u, v in zip(cuts[::2], cuts[1::2]):
            box((u + v) * s / 2, y, 5.07, v - u, 0.24, 0.78, "iv")
            glazing((u + v) * s / 2, y, 5.85, v - u, 2.76, 0, 1.35, "glass", "al", (0.82,))
        box(28 * s, y, 8.61, 56, 0.31, 0.48, "iv")
    glazing(s * 56, 16, 5.07, 6, 3.86, pi / 2)
    for x in seq(3, 55, 8):
        for y in [13.41, 18.51]:
            box(x * s, y, 0, 0.47, 0.47, 4.5, "render")
            for k in [-1, 1]:
                span((x * s, y, 3.58), (x * s + k * 1.07, y, 4.5), 0.31, 0.33, "iv")
        box(x * s, 16, 8.56, 0.21, 5.95, 0.31, "iv")
        box(x * s, 16, 8.53, 1.15, 0.26, 0.06, "lamp")
    pitched(33.15 * s, 16, 7.52, 45.7, 9, 1.96, pi / 2)
box(0, 16, 9, 20.6, 6.6, 0.32, "render")
box(0, 20.84, 9.31, 12.9, 0.36, 1.1, "render")
box(0, 19.29, 9.23, 18.9, 0.27, 0.85, "render")
box(0, 19.5, 9.39, 14, 2.71, 0.61, "shell")
for s in [-1, 1]:
    wall(s * 14, 12, s * 6.4, 21, 9.48, 0.93, "render", 0.35)
    for j in range(24):
        x = 6.4 + 0.317 * j
        y = 21 - j * 0.375
        post(s * x, y, 10.41, 0.022, 1.59, "iron")
        if not j % 4:
            rod((x * s, y, 11.98), ((x + 0.23) * s, y + 0.21, 12.39), 0.037, "tin")
    for t in [0.13, 0.26, 0.39]:
        rod(
            ((6.4 + t * 0.61) * s, 21 + t * 0.5, 12 + t),
            ((14 + t * 0.61) * s, 12 + t * 0.5, 12 + t),
            0.009,
            "tin",
        )
    box(s * 9.67, 16, 9.25, 0.4, 6, 0.88, "render")
    box(3.2 * s, 19.27, 9.28, 0.61, 0.65, 0.95, "shell")
    for i in range(35):
        x = 6.39 * i / 35
        post(x * s, 20.98, 10.4, 0.017, 1.44, "metal")
for x in seq(-9, 9, 6):
    box(x, 19, 5.07, 0.31, 0.5, 4.16, "shell")
    for s in [-1, 1]:
        span((x, 19, 7.99), (x + s * 1.24, 19, 9.2), 0.27, 0.31, "render")
for x in [-44, 11.5, 53]:
    box(x, 16, 4.32, 4.55, 8, 0.75, "render")
    for k in (-1, 1):
        box(x + 1.82 * k, 19, 5.07, 0.24, 0.68, 3.9, "render")
    box(x, 19, 8.48, 4, 0.8, 0.51, "render")
for x in [-46, -10.1, 49]:
    box(x, 12, 4.51, 5.24, 4, 0.56, "render")
    for k in (-1, 1):
        box(x + 2.295 * k, 12, 5.07, 0.12, 2.01, 4.33, "iv")
    box(x, 12, 9.21, 5.24, 4, 0.42, "render")
    if x == -10.1:
        box(x, 7.28, 8.14, 4.63, 0.23, 1.77, "render")
        for u in [-2.28, 2.28]:
            glazing(x + u, 9.76, 5.07, 4.97, 3.99, pi / 2)
        box(x, 9.78, 9.06, 4.72, 5, 0.28, "render")

group("14 | Stair towers, gutters and gallery trim")
part("Pier soffits and gallery skirting")
for side in [-1, 1]:
    box(side * 28, 19.097, 4.43, 55.95, 0.22, 0.79, "iv")
    portals = [11.5, 53] if side > 0 else [44]
    cuts = [0] + [x + d for x in portals for d in [-1.71, 1.71]] + [55.97]
    for lo, hi in zip(cuts[::2], cuts[1::2]):
        box(side * (lo + hi) / 2, 19.123, 5.24, hi - lo, 0.165, 0.092, "metal")
        box(side * (lo + hi) / 2, 19.205, 5.79, hi - lo, 0.23, 0.11, "render")
    box(side * 28, 19.091, 8.56, 55.95, 0.161, 0.11, "metal")
    box(side * 28, 18.97, 8.97, 55.95, 0.55, 0.17, "shell")
    box(side * 28, 16, 4.37, 55.98, 5.98, 0.069, "iv")
    for x in seq(3, 55, 8):
        u = side * x
        span((u - 1.31, 19.03, 4.42), (u, 19.03, 3.87), 0.28, 0.23, "render")
        span((u + 1.31, 19.03, 4.42), (u, 19.03, 3.87), 0.28, 0.23, "render")
        for k in [-1, 1]:
            box(u + k * 0.29, 18.51, 0.01, 0.137, 0.78, 4.31, "iv")
            box(u + k * 0.29, 18.51, 0.01, 0.149, 0.8, 0.31, "cement")
        for y in [13.42, 18.51]:
            post(u + 0.435, y, 0.08, 0.084, 4.34, "al")
            for z in [0.41, 2.2, 4.12]:
                post(u + 0.435, y, z, 0.098, 0.067, "metal")
        for y in [14.5, 17.38]:
            box(u + side * 1.32, y, 4.22, 0.19, 1.33, 0.074, "led")
        box(u, 14.88, 4.02, 0.28, 3.26, 0.35, "render")
    for j in range(41):
        u = side * (j + 0.5) * 56 / 41
        if min(abs(abs(u) - g) for g in portals) > 1.7:
            box(u, 19.224, 4.54, 0.021, 0.035, 1.16, "stone")
    for j in range(6):
        u = side * (10 + 8 * j)
        for k in [-1, 1]:
            post(u + k * 2.96, 12.83, 0.04, 0.095, 0.99, "gold")
            post(u + k * 2.96, 12.83, 0.77, 0.098, 0.117, "coal")
        box(u, 12.65, 3.64, 0.65, 0.098, 0.41, "ink")
        txt(str(j + 1 + (6 if side == 1 else 0)).zfill(2), u, 12.71, 3.84, 0.225, "iv", pi, 0.37)
        box(u + side * 3.33, 12.53, 0.036, 0.81, 0.14, 2.09, "smoke")
        box(u + side * 3.33, 12.647, 0.036, 0.71, 0.12, 1.99, "al")
        box(u + side * 3.33, 12.718, 1.23, 0.56, 0.027, 0.65, "navy")
        box(u + side * 3.33 + 0.26, 12.745, 0.98, 0.056, 0.077, 0.19, "metal")
    for y in [12.79, 19.44]:
        box(side * 33.12, y, 8.74, 45.72, 0.19, 0.18, "al")
        for j in range(36):
            box(side * (10.8 + j * 1.273), y, 8.712, 0.047, 0.21, 0.22, "metal")
part("Open exterior stair / western end")
# Separate open stair climbing from the forecourt side to the apron gallery.
u = -65.24
box(u, -4.12, -0.11, 3.66, 4.37, 0.24, "cement")
box(u, 8.48, 4.66, 3.64, 5.22, 0.41, "floor")
box(u, 11.07, 4.66, 3.62, 0.37, 4.49, "render")
for k in [-1, 1]:
    a = u + 1.64 * k
    pad_pts = [
        (-5.91, 0.08),
        (-5.91, 1.49),
        (6.04, 8.84),
        (10.97, 8.84),
        (10.97, 4.66),
        (6, 4.66),
        (-2.01, 0.06),
    ]
    if k == 1:
        pad_pts = [
            (-5.91, 0.08),
            (-5.91, 1.49),
            (6.04, 8.84),
            (10.97, 8.84),
            (10.97, 8.11),
            (6, 8.11),
            (6, 4.66),
            (-2.01, 0.06),
        ]
    hull([(a - 0.16, y, z) for y, z in pad_pts], [(a + 0.16, y, z) for y, z in pad_pts], "render")
    span((a, -5.91, 1.52), (a, 6.04, 8.88), 0.4, 0.11, "iv")
    box(a, 8.54, 8.83, 0.41, 4.94, 0.13, "iv")
    box(a, 9.77, 0, 0.41, 0.53, 4.78, "shell")
    box(a, 9.77, 0.01, 0.46, 0.59, 0.54, "stone")
    rail((u + 1.24 * k, -3.59, 0.13), (u + 1.24 * k, 5.88, 5.07), 1.01, 1.34, "metal", 2)
    span((u + 1.21 * k, -3.65, 0.015), (u + 1.21 * k, 5.91, 4.91), 0.21, 0.37, "cement")
for i in range(30):
    yy = -3.58 + 9.46 * (i + 0.5) / 30
    zz = 0.13 + 4.94 * (i + 1) / 30
    box(u, yy, zz - 0.23, 2.85, 0.322, 0.23, "cement")
    box(u, yy - 0.13, zz, 2.53, 0.046, 0.007, "al")
box(u, 8.44, 8.83, 3.74, 5.47, 0.31, "render")
box(u, 11.302, 5.39, 2.11, 0.15, 2.95, "slate")
for i in range(21):
    box(u, 11.421, 5.45 + i * 0.136, 2.05, 0.168, 0.087, "wood")
for k in [-1, 1]:
    box(u + 1.35 * k, 11.29, 0.02, 0.46, 0.49, 4.69, "iv")
box(u, 11.31, 4.53, 3.77, 0.39, 0.35, "iv")
for k in [-1, 1]:
    box(u - 1.846, 6.76 + k * 0.44, 6.73, 0.095, 0.67, 1.59, "navy")
    box(u - 1.904, 6.76 + k * 0.44, 7.47, 0.07, 0.69, 0.057, "metal")
part("Porte cochère • eaves and rainwater goods")
for i in range(16):
    x = -69.75 + 9.3 * i
    box(x, -33.99, 5.006, 0.356, 10.58, 0.24, "al")
    box(x, -33.99, 5.132, 0.243, 10.45, 0.13, "valley")
    for y in [-38.2, -30.1]:
        if abs(abs(x) - 41.85) < 0.2:
            continue
        post(x + 0.348, y, 0.13, 0.071, 4.41, "al")
        for z in [0.36, 1.72, 3.16, 4.24]:
            post(x + 0.348, y, z, 0.084, 0.069, "metal")
        box(x, y, 0.116, 0.72, 0.74, 0.108, "stone")
        for z in [0.7, 2.6]:
            box(x, y, z, 0.608, 0.63, 0.031, "iv")
        box(x, y, 4.06, 0.69, 0.76, 0.24, "render")
        box(x, y, 4.3, 0.78, 0.85, 0.118, "iv")
        box(x, y, 4.423, 0.86, 0.94, 0.119, "shell")
    box(x, -39.31, 4.87, 0.39, 0.24, 0.362, "iv")
    box(x, -39.45, 4.91, 0.27, 0.045, 0.131, "stone")
for i in range(-7, 8):
    x = i * 9.3
    if not i:
        continue
    for k in [-1, 1]:
        for j in range(14):
            y = -38.88 + j * 0.742
            span((x, y, 7.24), (x + k * 4.58, y, 4.82), 0.064, 0.092, "iv")
        span((x, -39.43, 7.38), (x + k * 4.62, -39.43, 4.95), 0.12, 0.23, "iv")
        for v in [1.4, 3.38]:
            box(x + k * v, -33.96, 7.145 - v * 0.53, 0.126, 10.23, 0.136, "shell")
        post(x + k * 1.09, -33.98, 4.57, 0.023, 1.96, "metal")
    box(x, -33.98, 4.49, 2.61, 0.44, 0.118, "tin")
    box(x, -33.98, 4.45, 2.52, 0.38, 0.072, "led")
    for k in [-1, 1]:
        span((x, -38.19, 6.39), (x + 4.46 * k, -38.19, 4.74), 0.14, 0.17, "shell")
    box(x, -38.19, 4.66, 0.14, 0.19, 2.55, "iv")
for x in [-2.09, 2.09]:
    for j in range(6):
        box(x, -38.82 + j * 1.92, 5.27, 0.43, 0.127, 0.33, "al")
for i in range(5):
    box(0, -39.91 + i * 0.163, 5.1, 4.27, 0.097, 0.25, "metal")
part("Central balcony • transfer piers and glazing")
for k in [-1, 1]:
    for u in [3.36, 8.59]:
        box(k * u, -29.12, 5.11, 0.65, 0.8, 4.6, "render")
        span((k * u, -29.12, 7.6), (k * u, -31.27, 9.61), 0.47, 0.42, "iv")
    glazing(k * 5.54, -28.47, 5.17, 10.97, 4.36, 0, 1.37, "smoke")
    box(k * 3.34, -30.97, 13.58, 1.38, 1.52, 1.088, "iv")
    box(k * 3.34, -27.94, 14.09, 1.29, 4.72, 0.56, "iv")
    box(k * 3.34, -30.97, 13.98, 1.434, 1.552, 0.21, "shell")
    for y in [-28.87, -25.96]:
        box(k * 3.34, y, 10.28, 0.65, 0.68, 4.11, "iv")
    for j in range(4):
        x = (4.1 + j * 1.74) * k
        post(x, -30.59 - 0.521 * (abs(x) - 2), 11.27, 0.063, 0.17, "tin")
    for j in range(14):
        x = (0.275 + j * 0.568) * k
        box(x, -29.66, 10.365, 0.017, 1.24, 0.009, "teal")
    for y in [-30.09, -26.72]:
        box(k * 8.01, y, 10.38, 5.21, 0.087, 0.045, "metal")

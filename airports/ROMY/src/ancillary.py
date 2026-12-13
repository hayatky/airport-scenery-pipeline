"""Schematic office furniture, warehouse operations, yard and workshop detailing."""


def annex_shell(x, y, w, d, h):
    part("Annex floor and entrance " + str(x))
    front = y - d / 2
    box(x, y, 0.007, w, d, 0.106, "paving")
    box(x, front - 0.64, 0.008, 5.58, 1.51, 0.105, "cement")
    box(x, front - 1.71, 0.006, 5.79, 0.67, 0.049, "cement")
    box(x, y + d / 2, 0.01, w, 0.19, h - 0.01, "render")
    box(x, front, 3.421, w, 0.17, h - 3.42, "render")
    for s in [-1, 1]:
        box(x + w / 2 * s, y, 0.003, 0.181, d, h - 0.01, "render")
        box(x + s * (w / 4 + 1.139), front, 0.015, w / 2 - 2.278, 0.17, 3.42, "render")
        for k in [-1, 1]:
            post(x + s * (w / 2 - 0.42), y + d / 2 * k, h + 0.32, 0.068, 0.82, "metal")
        box(x + s * (w / 2 - 0.1), y, h + 0.23, 0.263, d + 0.08, 0.314, "iv")
        box(x, y + d / 2 * s, h + 0.23, w - 0.45, 0.254, 0.311, "iv")
    for level_no in range(2 if h > 5 else 1):
        z = 0.113 + 3.58 * level_no
        part("Office furnishing " + str(x) + " / " + str(level_no + 1))
        if level_no == 1:
            # Access opening at the end opposite the workstations.
            box(x - 1.92, y, z - 0.22, w - 3.84, d, 0.22, "floor")
            box(x - w / 2 + 1.92, y + 4, z - 0.22, 3.84, d - 8, 0.22, "floor")
            rail(
                (x - w / 2 + 3.87, front, z),
                (x - w / 2 + 3.87, front + 8, z),
                1.09,
                1.26,
                "metal",
                3,
            )
            for i in range(21):
                box(
                    x - w / 2 + 1.73,
                    front + 1.6 + i * 0.312,
                    0.113 + i * 3.58 / 21 - 0.061,
                    2.91,
                    0.314,
                    3.58 / 21 + 0.061,
                    "floor",
                )
            for t in [0.29, 3.16]:
                rail(
                    (x - w / 2 + t, front + 1.49, 0.18),
                    (x - w / 2 + t, front + 8.01, z),
                    1.04,
                    1.07,
                    "metal",
                    2,
                )
        for s in [-1, 1]:
            u = x + s * (w / 2 - 1.51)
            for j in range(round(d / 2.47)):
                v = front + 1.48 + j * 2.39
                if h > 5 and s < 0 and j < 4:
                    continue
                box(u, v, z, 0.58, 2.24, 1.84, "al")
                for k in [-1, 1]:
                    box(u - s * 0.304, v + 0.549 * k, z + 0.079, 0.034, 1.061, 1.72, "tin")
                    box(u - s * 0.344, v + 0.101 * k, z + 0.82, 0.089, 0.051, 0.29, "coal")
            if h > 5 and s == -1:
                continue
            box(x + s * (w / 2 - 3.27), y + 1.33, z, 0.09, d - 2.91, 2.93, "render")
        if d > 30:
            for i in range(6):
                v = y - 11.6 + i * 4.86
                for s in [-1, 1]:
                    u = x + s * 1.621
                    box(u, v, z, 1.43, 3.44, 2.13, "metal")
                    for j in range(12):
                        box(u - 0.73 * s, v, z + 0.81 + 0.096 * j, 0.042, 2.97, 0.032, "slate")
                    box(u, v - 1.74, z + 0.38, 0.73, 0.071, 0.87, "al")
                    post(u, v, z + 2.11, 0.56, 0.064, "coal", 20)
            continue
        if not level_no:
            box(x, front + 4.41, z, 5.34, 0.823, 0.91, "wood")
            box(x, front + 4.41, z + 0.91, 5.43, 0.939, 0.106, "iv")
            for s in [-1, 1]:
                box(x + s * 1.66, front + 4.36, z + 1.01, 0.083, 0.12, 0.32, "tin")
                box(x + s * 1.66, front + 4.37, z + 1.21, 0.686, 0.076, 0.427, "ink")
                box(x + s * 1.66, front + 4.317, z + 1.245, 0.591, 0.022, 0.353, "navy")
                box(x + s * 1.66, front + 4.096, z + 1.022, 0.44, 0.14, 0.042, "iron")
            txt("受 付   Reception", x, front + 3.982, z + 0.503, 0.279, "iv", width=2.63)
            for j in [3.61, 4.14, 4.71]:
                box(x + j, front + 2.21, z, 0.477, 0.49, 0.422, "teal")
                box(x + j, front + 1.99, z + 0.41, 0.479, 0.099, 0.431, "teal")
        for v in seq(front + 2.32, front + d - 2.47, 2 if d < 15 else 4):
            for u in seq(x - w / 2 + 5.71, x + w / 2 - 5.73, max(1, int((w - 11) / 4))):
                if abs(x - u) < 5.73:
                    continue
                box(u, v, z + 0.735, 2.73, 0.815, 0.071, "oak")
                box(u, v + 0.38, z + 0.807, 2.72, 0.03, 0.37, "sea" if level_no else "slate")
                for s in [-1, 1]:
                    box(u + s * 1.19, v, z, 0.117, 0.707, 0.74, "al")
                    a = u + s * 0.7
                    box(a, v + 0.13, z + 0.81, 0.076, 0.075, 0.223, "tin")
                    box(a, v + 0.133, z + 0.927, 0.583, 0.064, 0.383, "ink")
                    box(a, v + 0.087, z + 0.96, 0.517, 0.021, 0.315, "smoke")
                    box(a, v - 0.172, z + 0.81, 0.421, 0.172, 0.035, "slate")
                    post(a, v - 0.767, z, 0.246, 0.065, "iron")
                    post(a, v - 0.767, z + 0.05, 0.036, 0.38, "metal")
                    box(a, v - 0.767, z + 0.402, 0.483, 0.494, 0.121, "iron")
                    box(a, v - 0.968, z + 0.477, 0.461, 0.101, 0.448, "navy")
        height = z + 3.185 if h > 5 else h - 0.28
        if not (h > 5 and not level_no):
            box(x, y, height, w - 0.21, d - 0.18, 0.109, "iv")
        # Inner faces of strip windows, roller blinds and wainscot.
        for s in [-1, 1]:
            v = y + s * (d / 2 - 0.145)
            box(x, v, z + 2.74, w - 0.35, 0.134, 0.241, "stone")
            if s > 0 or level_no:
                box(x, v, z, w - 0.36, 0.149, 0.122, "tin")
            for u in seq(x - w / 2 + 2.06, x + w / 2 - 2.06, max(1, int((w - 3) / 3.43))):
                if s < 0 and level_no == 0 and abs(u - x) < 3.33:
                    continue
                if s > 0 and x == 130 and abs(u - 128) < 5.63:
                    continue
                box(u, v, z + 0.931, 2.36, 0.139, 1.51, "tin")
                box(u, v - 0.081 * s, z + 1.01, 2.221, 0.047, 1.344, "smoke")
                for j in range(18):
                    box(u, v - 0.124 * s, z + 1.09 + 0.071 * j, 2.229, 0.061, 0.053, "iv")
                box(u, v - 0.105 * s, z + 0.85, 2.55, 0.34, 0.097, "oak")
                box(u, v - 0.121 * s, z + 2.36, 2.45, 0.186, 0.142, "al")
        for layer in range(4):
            v = front + 6.8 + 0.032 * layer
            if v > front + d - 0.49:
                continue
            for s in [-1, 1]:
                if not level_no:
                    u = x + s * (3.4 + layer * 0.432)
                    box(u, v, z, 0.382, 0.58, 1.331, "metal")
                    for j in range(3):
                        box(u, v - 0.304, z + 0.14 + j * 0.376, 0.36, 0.038, 0.351, "al")
                        box(u, v - 0.337, z + 0.361 + j * 0.376, 0.166, 0.027, 0.041, "iron")
        for u in [x - 1.93, x + 1.93]:
            if not level_no:
                box(u, front + 4.11, z + 1.022, 0.53, 0.26, 0.041, "chalk")
                box(u, front + 4.11, z + 1.064, 0.391, 0.143, 0.015, "teal")
        for u in [x - 4, x + 4]:
            box(u, y + d / 2 - 0.51, z, 2.49, 0.53, 0.93, "oak")
            for j in range(9):
                box(
                    u - 0.9 + 0.215 * j,
                    y + d / 2 - 0.552,
                    z + 0.93,
                    0.148,
                    0.251,
                    0.29,
                    "iv" if j % 3 else "blue",
                )
                box(u - 0.9 + 0.215 * j, y + d / 2 - 0.69, z + 0.977, 0.094, 0.026, 0.131, "tin")
        for u in seq(x - w / 2 + 3.3, x + w / 2 - 3.3, round((w - 6) / 5)):
            for v in seq(front + 2, front + d - 2, 2 if d < 15 else 3):
                if h > 5 and u < x - w / 2 + 4 and v < front + 8:
                    continue
                box(u, v, height - 0.08, 2.41, 0.33, 0.085, "al")
                box(u, v, height - 0.092, 2.29, 0.255, 0.016, "led")
                if h > 5 and level_no == 0:
                    for a in [-0.84, 0.84]:
                        post(u + a, v, height, 0.014, 0.2, "metal")
        for u in seq(x - w / 2 + 5, x + w / 2 - 5, round(w / 11)):
            area(u, y, height - 0.13, 6.32, d * 0.8, 553, (0.932, 0.981, 1))


def tower_trim():
    part("Operations gallery / seams")
    box(93, -23, 0.004, 2.33, 2.33, 0.2, "cement")
    for j in range(8):
        for s in [-1, 1]:
            box(93 + s * 0.687, -23, 2.51 + j * 2.48, 0.091, 1.47, 0.099, "tin")
            box(93, -23 + s * 0.687, 2.51 + j * 2.48, 1.47, 0.092, 0.096, "tin")
    for s in [-1, 1]:
        rail(
            (93 - 1.11, -23 + s * 1.08, 22.71),
            (93 + 1.11, -23 + s * 1.08, 22.71),
            0.934,
            0.83,
            "metal",
            2,
        )
        rail(
            (93 + s * 1.12, -24.08, 22.71), (93 + s * 1.12, -21.92, 22.71), 0.934, 0.83, "metal", 2
        )
        for y in [5.05, 12.94]:
            for z in seq(1.06, 19.88, 17):
                box(128 + s * 4.506, y, z, 0.091, 0.49, 0.067, "al")
        for z in [1.482, 5.521, 9.86, 14.16, 17.62]:
            for k in [-1, 1]:
                box(128 + s * 2.38 + k * 0.664, 13.499, z, 0.108, 0.194, 1.93, "al")
            box(128 + s * 2.38, 13.58, z - 0.065, 1.54, 0.41, 0.117, "iv")
            box(128 + s * 2.38, 13.54, z + 1.786, 1.63, 0.521, 0.125, "render")
        for z in [10, 13.96, 17.66]:
            panel(128 + s * 1.96, 3.56, z, 1.361, 1.64)
        box(128 + s * 3.52, 3.456, 8.149, 0.368, 0.424, 12.41, "enamel")
        box(128 + s * 4.241, 13.53, 0.03, 0.46, 0.59, 1.08, "cement")
    for k in range(12):
        a = (k + 0.5) * pi / 6
        v = V((cos(a), sin(a), 0))
        base = V((128, 8.5, 0))
        span(
            base + 4.55 * v + V((0, 0, 19.17)),
            base + 6.93 * v + V((0, 0, 21.28)),
            0.299,
            0.32,
            "iv",
        )
        p = base + 6.65 * v
        post(p.x, p.y, 21.164, 0.102, 0.219, "tin")
        p = base + 3.99 * v
        post(p.x, p.y, 27.53, 0.149, 0.213, "iron")
    part("Cab ceiling and furnishing")
    post(128, 8.5, 25.994, 5.41, 0.181, "iv", 36)
    post(128, 8.5, 25.81, 1.017, 0.061, "tin", 24)
    for k in range(10):
        a = k * pi2 / 10
        for j in [-1, 1]:
            u = 128 + 2.87 * cos(a) - 0.343 * j * sin(a)
            v = 8.5 + 2.87 * sin(a) + 0.343 * j * cos(a)
            rod((u, v, 23.38), (u + 0.27 * cos(a), v + 0.27 * sin(a), 23.594), 0.034, "tin")
            box(u + 0.13 * cos(a), v + 0.13 * sin(a), 23.656, 0.399, 0.072, 0.062, "ink", a)
        for j in range(5):
            u = 128 + 3 * cos(a) + 0.331 * cos(a + pi2 * j / 5)
            v = 8.5 + 3 * sin(a) + 0.331 * sin(a + pi2 * j / 5)
            oval(u, v, 23.002, 0.046, 0.046, 0.051, "coal", 8, 4)
            rod((u, v, 23.046), (128 + 3 * cos(a), 8.5 + 3 * sin(a), 23.122), 0.022, "metal")
        for h in [23.619, 23.75, 23.881, 24.012]:
            box(128 + 2.67 * cos(a), 8.5 + 2.67 * sin(a), h, 0.047, 0.451, 0.06, "iron", a)
        box(128 + 2.746 * cos(a), 8.5 + 2.746 * sin(a), 23.498, 0.069, 0.51, 0.626, "iron", a)
        box(128 + 3 * cos(a), 8.5 + 3 * sin(a), 23.481, 0.51, 0.552, 0.071, "slate", a)
        for z in [20.36, 18.12, 15.65, 11.31, 7.34, 3.86]:
            for s in [-1, 1]:
                if k == 0:
                    box(128 + s * 4.04, 13.478, z, 0.29, 0.33, 0.077, "tin")
    part("Paved yard / tower side")
    for i in range(23):
        box(85 + i * 5, -3, 0.009, 0.013, 68, 0.005, "marl")
    for y in [-35, -28, -19, 12, 19, 28]:
        box(144, y, 0.012, 119, 0.021, 0.006, "marl")
    for u in [104]:
        for k in range(4):
            box(u + 2.64 * k, -29, 0.02, 0.125, 5.11, 0.014, "iv")
        box(u + 3.96, -31.49, 0.021, 8.01, 0.106, 0.013, "iv")
    for j in range(3):
        u = 108 + j * 6.46
        box(u, 17.5, 0.017, 4.47, 0.731, 0.037, "iron")
        for i in range(23):
            box(u - 2.121 + i * 0.189, 17.5, 0.053, 0.076, 0.69, 0.02, "metal")
    for x, y in [(111.41, 5.12), (148.63, 5.12), (122.61, 13.58), (133.37, 13.58)]:
        post(x, y, 0.006, 0.117, 0.959, "gold")
        post(x, y, 0.52, 0.119, 0.128, "coal")
    box(133.1, -15.117, 0.028, 0.583, 0.72, 0.697, "cement")
    post(133.1, -15.117, 0.616, 0.077, 7.36, "metal")
    box(133.1, -15.117, 7.74, 2.417, 0.226, 0.109, "metal")


def truck_trim(x, y):
    box(x, y - 3.41, 0.518, 2.416, 0.229, 0.245, "tin")
    box(x, y - 3.56, 0.561, 0.59, 0.041, 0.164, "iv")
    box(x, y - 2.42, 2.87, 2.46, 2.052, 0.104, "iv")
    span((x, y - 3.12, 2.97), (x, y - 1.529, 3.667), 2.27, 0.159, "al")
    for k in [-1, 1]:
        u = x + 1.223 * k
        for t in [0.74, 1.302, 3.616]:
            box(u, y + 0.94, t, 0.09, 4.885, 0.099, "metal")
        for t in [-1.459, 3.341]:
            box(u, y + t, 1.198, 0.097, 0.091, 2.52, "tin")
        for j in range(19):
            box(u, y + 0.943, 1.412 + 0.116 * j, 0.034, 4.764, 0.024, "al")
        box(u, y - 2.602, 1.354, 0.073, 0.322, 0.078, "iron")
        box(u, y - 2.91, 1.59, 0.096, 0.092, 1.086, "iv")
        rod((u, y - 2.983, 2.52), (x + k * 1.478, y - 3.46, 2.412), 0.029, "coal")
        box(x + 1.481 * k, y - 3.44, 2.024, 0.157, 0.134, 0.491, "slate")
        box(x + 0.507 * k, y + 3.388, 1.28, 0.113, 0.083, 2.284, "tin")
        box(x + 0.816 * k, y + 3.408, 0.651, 0.414, 0.082, 0.186, "cherry")
        box(x + 0.779 * k, y + 3.408, 0.899, 0.337, 0.072, 0.092, "orange")
        for v in [-2.44, 2.35]:
            box(u, y + v, 1.007, 0.185, 1.366, 0.103, "slate")
            rod((u, y + v, 0.47), (u + 0.073 * k, y + v, 0.47), 0.109, "iron", 16)
            for j in range(6):
                a = pi * j / 3
                rod(
                    (u, y + v + 0.176 * cos(a), 0.47 + 0.176 * sin(a)),
                    (u + 0.076 * k, y + v + 0.176 * cos(a), 0.47 + 0.176 * sin(a)),
                    0.023,
                    "tin",
                    6,
                )
        for z in [1.54, 2.58, 3.28]:
            box(x + 1.051 * k, y + 3.402, z, 0.281, 0.074, 0.116, "metal")
        span(
            (x + 0.09 * k, y - 3.438, 1.694), (x + 0.78 * k, y - 3.439, 1.83), 0.031, 0.029, "coal"
        )
    box(x, y + 3.39, 1.083, 0.042, 0.07, 2.68, "iron")
    box(x, y + 3.39, 0.493, 2.47, 0.181, 0.161, "iron")


def forklift(x, y):
    part("Counterbalanced forklift " + str(x), 0.01)
    box(x, y, 0.261, 1.16, 2.23, 0.363, "iron")
    box(x, y - 0.11, 0.559, 1.23, 1.972, 0.318, "gold")
    box(x, y - 0.796, 0.605, 1.131, 0.477, 0.592, "gold")
    box(x, y - 0.937, 1.167, 1.06, 0.277, 0.087, "slate")
    for k in [-1, 1]:
        for v, r in [(0.74, 0.343), (-0.808, 0.28)]:
            p = V((x + k * 0.441, y + v, r + 0.018))
            for t, l, m in [
                (r, 0.246, "ink"),
                (r * 0.612, 0.264, "gold"),
                (r * 0.261, 0.28, "iron"),
            ]:
                rod(p, p + V((k * l, 0, 0)), t, m, 20)
        for v in [-0.599, 0.817]:
            box(x + k * 0.513, y + v, 0.79, 0.08, 0.098, 1.44, "iron")
        box(x + k * 0.511, y + 0.107, 2.211, 0.079, 1.55, 0.093, "iron")
        box(x + k * 0.383, y + 1.037, 0.161, 0.114, 0.16, 2.62, "iron")
        box(x + k * 0.387, y + 1.177, 0.209, 0.079, 0.127, 2.432, "metal")
        post(x + k * 0.244, y + 1.099, 0.621, 0.052, 1.93, "tin")
        box(x + k * 0.31, y + 1.37, 0.156, 0.131, 0.088, 0.613, "slate")
        box(x + k * 0.31, y + 1.94, 0.156, 0.131, 1.22, 0.065, "iron")
        box(x + k * 0.411, y + 0.89, 2.02, 0.173, 0.11, 0.139, "led")
        box(x + k * 0.459, y - 1.066, 0.888, 0.184, 0.084, 0.104, "cherry")
    for j in range(7):
        box(x, y - 0.55 + j * 0.23, 2.211, 1.044, 0.08, 0.086, "iron")
    for h in [0.56, 1.09, 2.713]:
        box(x, y + 1.06, h, 0.852, 0.124, 0.082, "iron")
    for i in range(9):
        box(x - 0.44 + i * 0.11, y + 1.31, 0.18, 0.036, 0.073, 0.948, "coal")
    box(x, y + 1.297, 1.11, 1.09, 0.074, 0.062, "coal")
    box(x, y - 0.12, 0.882, 0.61, 0.537, 0.119, "slate")
    box(x, y - 0.36, 0.971, 0.61, 0.112, 0.52, "coal")
    rod((x - 0.18, y + 0.69, 0.876), (x - 0.18, y + 0.388, 1.34), 0.032, "metal")
    post(x - 0.18, y + 0.388, 1.34, 0.172, 0.04, "iron", 16)
    post(x, y - 0.549, 2.302, 0.064, 0.142, "orange", 12)


def cargo_fittings():
    part("Cargo roof joints and door tracks")
    for i in range(9):
        u = -184 + i * 6.5
        for s in [-1, 1]:
            v = 1 + s * 9
            box(u, 1 + 13.71 * s, 7.53, 0.197, 0.32, 0.263, "al")
            if i % 2 == 0:
                post(u, 1 + s * 9.32, 0.027, 0.088, 7.491, "al")
                span((u, 1 + 13.71 * s, 7.7), (u, 1 + 9.32 * s, 7.43), 0.173, 0.17, "tin")
            for h in [1.41, 2.74, 4.02, 5.56, 7.32]:
                box(u, v, h, 0.53, 0.55, 0.098, "metal")
            if i == 8:
                continue
            box(u + 3.25, 1 + s * 13.672, 7.53, 6.5, 0.211, 0.251, "standing seam")
            box(u + 3.25, v + 0.337 * s, 5.68, 6.19, 0.428, 0.431, "tin")
            for k in [-1, 1]:
                box(u + 3.25 + 3.014 * k, v + 0.181 * s, 0.142, 0.16, 0.219, 5.61, "al")
                post(u + 3.25 + k * 0.718, v + 2.6 * s, 7.118, 0.024, 0.773, "tin")
            for j in range(12):
                box(u + 0.37 + j * 0.515, v + s * 0.219, 7.35, 0.367, 0.061, 0.341, "smoke")
            for j in range(3):
                t = 1 + s * (j * 3.06 + 1.31)
                box(u + 3.25, t, 8.873 - 0.12 * abs(t - 1), 6.5, 0.125, 0.129, "metal")
            for k in [-1, 1]:
                post(u + 3.25, 1 + 1.882 * k, 7.18, 0.03, 1.838, "metal")
            if i in [1, 2, 4, 6]:
                box(u + 3.25, v + 0.78 * s, 0.012, 5.78, 1.32, 0.039, "metal")
                box(u + 3.25, v + s * 1.28, 0.052, 5.72, 0.153, 0.026, "gold")
                for j in range(29):
                    box(u + 0.54 + j * 0.193, v + 0.763 * s, 0.051, 0.035, 0.783, 0.012, "slate")
    for y in [-5.51, -0.14, 1.23, 6.41]:
        box(-158, y, 0.111, 51.44, 0.128, 0.009, "gold")
    for j in range(8):
        x = -182 + 6.53 * j
        box(x, 21.11, 0.022, 4.03, 2.61, 0.016, "cement")
        for k in [-1, 1]:
            box(x + 2.01 * k, 21.11, 0.038, 0.103, 2.62, 0.01, "iv")
            box(x, 21.11 + k * 1.31, 0.038, 4.11, 0.104, 0.012, "iv")
    for x in [-166, -159, -152]:
        for k in [-1, 1]:
            u = x + 1.49 * k
            box(u, 15, 0.012, 0.14, 6.43, 0.117, "iron")
            for j in range(12):
                rod(
                    (u - 0.19, 12.33 + j * 0.47, 0.175),
                    (u + 0.19, 12.33 + j * 0.47, 0.175),
                    0.086,
                    "metal",
                    10,
                )
            for j in range(4):
                box(u, 12.35 + j * 1.71, 0.013, 0.742, 0.41, 0.127, "tin")
        for j in range(4):
            box(x, 12.6 + 1.62 * j, 0.035, 3.1, 0.147, 0.093, "al")
    for x in [-165.96, -151.96]:
        box(x, 15, 0.27, 3.28, 3.48, 0.157, "tin")
        for j in range(4):
            for k in range(4):
                for t in range(2 if k > 1 else 3):
                    box(
                        x - 0.931 + 0.622 * j,
                        13.973 + 0.684 * k,
                        0.426 + t * 0.521,
                        0.61,
                        0.664,
                        0.51,
                        pick(["oak", "iv", "sand", "brown"]),
                    )
        for u in [-1.12, -0.445, 0.445, 1.12]:
            span((x + u, 13.41, 0.401), (x + u, 13.68, 2.011), 0.051, 0.037, "sea")
            span((x + u, 13.68, 2.011), (x + u, 14.99, 2.011), 0.053, 0.041, "sea")
            span((x + u, 14.99, 2.011), (x + u, 16.35, 1.487), 0.053, 0.041, "sea")
            span((x + u, 16.35, 1.487), (x + u, 16.59, 0.411), 0.051, 0.043, "sea")
    forklift(-173.69, 15.65)
    forklift(-141.24, 13.92)


def workshop_trim():
    part("Workshop / lift, floor and bench equipment")
    for k in [-1, 1]:
        x = 178 + 1.622 * k
        box(x, 8, 0.18, 0.82, 2.41, 0.198, "tin")
        box(x, 8, 0.34, 0.343, 0.49, 3.671, "blue")
        box(x, 8, 3.93, 0.488, 0.59, 0.389, "al")
        box(x - 0.195 * k, 8, 0.56, 0.232, 0.818, 0.43, "gold")
        for v in [-1.21, 1.21]:
            span((x, 8, 0.482), (178 + 0.603 * k, 8 + v, 0.482), 0.238, 0.156, "gold")
            post(178 + 0.603 * k, 8 + v, 0.56, 0.13, 0.063, "coal", 12)
        for j in range(5):
            box(x + 0.177 * k, 8, 0.976 + 0.14 * j, 0.039, 0.29, 0.076, "iv")
        u = 178 + 12.37 * k
        box(u, 2, 8.382, 0.478, 33, 0.292, "tin")
        for v in [-13.64, 2, 17.65]:
            post(u, v, 0.021, 0.115, 8.443, "al")
            for h in [1, 3, 5, 7]:
                box(u - 0.158 * k, v, h, 0.356, 0.271, 0.094, "metal")
        for z in [1.79, 4.1, 6.41]:
            box(u - 0.548 * k, 2, z, 0.109, 31.68, 0.107, "metal")
        for j in range(6):
            v = -10.67 + 5.21 * j
            box(u - 0.819 * k, v, 8.117, 0.223, 0.169, 0.237, "iv")
            box(u - 0.819 * k, v, 8.256, 0.229, 2.35, 0.106, "iron")
            for d in [-0.89, 0.89]:
                post(178 + 8 * k + d, v, 7.46, 0.016, 1.36, "metal")
    box(178, 2, 10.48, 0.36, 33.23, 0.24, "al")
    box(178, 18.36, 0.008, 7.43, 1.123, 0.171, "cement")
    for j in range(7):
        box(178, 18.91 + j * 0.152, 0.008, 7.51, 0.157, 0.165 - 0.022 * j, "cement")
    for x in [170.4, 185.11]:
        for i in range(4):
            post(x + 0.421 * i, -12.74, 0.182, 0.212, 0.121, "iron", 16)
            post(x + 0.421 * i, -12.74, 0.3, 0.186, 0.721, "cyan" if i == 3 else "cherry", 16)
            post(x + 0.421 * i, -12.74, 1.02, 0.189, 0.046, "tin", 16)
        for v in [-10.899, -8.97, -7.01]:
            for t in range(4):
                box(x - 1.221 + 0.814 * t, v + 0.427, 0.697, 0.431, 0.07, 0.034, "al")
    for x in [168.36, 187.63]:
        for j in range(3):
            for k in range(3):
                v = 15.11 + 0.816 * k
                rod((x, v, 0.59 + j * 0.82), (x + 0.431, v, 0.59 + j * 0.82), 0.395, "coal", 24)
                rod(
                    (x - 0.025, v, 0.59 + j * 0.82),
                    (x + 0.465, v, 0.59 + j * 0.82),
                    0.205,
                    "tin",
                    20,
                )
    for k in [-1, 1]:
        for j in range(5):
            u = 178 + (4.5 + j * 1.61) * k
            box(u, 18.263, 0.407, 0.12, 0.071, 3.84, "tin")
            box(u, 18.252, 5.76, 0.12, 0.069, 1.41, "tin")
            box(u + 0.472 * k, 18.293, 0.428, 0.217, 0.077, 0.534, "slate")
            box(u + 0.472 * k, 18.34, 0.539, 0.137, 0.029, 0.227, "iv")
    for x in [167.6, 188.4]:
        post(x, 19.19, 0.013, 0.148, 1.291, "gold")
        post(x, 19.19, 0.799, 0.149, 0.154, "ink")
    for u in [170, 178, 186]:
        for v in [-8, 0, 8, 16]:
            for t in [-1, 1]:
                post(u + t * 0.979, v, 7.53, 0.022, 2.817 - 0.16 * abs(u - 178), "tin")
    box(178, 18.23, 7.746, 8.31, 0.145, 0.72, "slate")
    txt("整 備 作 業 棟", 178, 18.323, 8.11, 0.471, "iv", pi, 5)

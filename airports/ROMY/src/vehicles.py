"""Shared road vehicles. Positive Y is the front. All trim follows the shell."""

for key, c, r, metalness in [
    ("rim", "B9BDC1", 0.27, 0.65),
    ("tyre", "202125", 0.71, 0),
    ("tinted", "2B414F", 0.145, 0.56),
    ("window shade", "1D2B31", 0.23, 0.38),
    ("enamel red", "AB1819", 0.186, 0.27),
    ("indicator", "EE922A", 0.24, 0.1),
    ("lens", "E8EDE8", 0.16, 0.39),
    ("grille", "18191B", 0.48, 0.24),
    ("silver blue", "95A8B4", 0.25, 0.42),
    ("jade grey", "6C8887", 0.25, 0.26),
]:
    mat(key, c, r, metalness)


def perimeter(w, f, b, r, z, steps=5):
    return [
        (u + r * cos(t), v + r * sin(t), z)
        for (u, v, i) in [
            (w - r, -b + r, -1),
            (w - r, f - r, 0),
            (-w + r, f - r, 1),
            (-w + r, -b + r, 2),
        ]
        for t in seq(i * pi / 2, (i + 1) * pi / 2, steps)
    ]


def shell_stack(rings, m, steps=5):
    sections = [perimeter(*a, steps) for a in rings]
    n = len(sections[0])
    solid(
        [p for ring in sections for p in ring],
        [tuple(reversed(range(n)))]
        + [
            (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            for j in range(len(rings) - 1)
            for i in range(n)
        ]
        + [tuple(range((len(rings) - 1) * n, len(rings) * n))],
        m,
    )


def alloy(x, y, z, r, s, bus=False):
    def disc(offset, length, radius, m, n=24):
        rod((x + s * offset, y, z), (x + s * (offset + length), y, z), radius, m, n)

    disc(-0.125, 0.242, r, "tyre", 32)
    disc(0.116, 0.015, 0.88 * r, "tyre", 32)
    disc(0.128, 0.008, 0.704 * r, "coal", 32)
    disc(0.133, 0.013, 0.657 * r, "rim")
    disc(0.143, 0.009, 0.536 * r, "iron")
    disc(0.148, 0.033, 0.235 * r, "rim")
    disc(0.181, 0.009, 0.131 * r, "slate")
    for j in range(10 if bus else 7):
        t = j * pi2 / (10 if bus else 7)

        def at(q, dx=0.163, a=t):
            return (x + s * dx, y + r * q * cos(a), z + r * q * sin(a))

        if bus:
            rod(at(0.427, 0.15), at(0.427, 0.168), 0.046, "coal", 9)
        else:
            rod(at(0.18), at(0.558, 0.146, t + 0.155), r * 0.068, "al", 5, r * 0.058)
        rod(at(0.191, 0.164), at(0.191, 0.197), 0.017 if bus else 0.012, "metal", 6)
    for k in [-1, 1]:
        disc(k * 0.076, 0.017, r + 0.003, "coal", 28)


def carpaint(m, van=0):
    long = van == 1
    h = 1.786 if long else 1.457
    bonnet = 0.835 if long else 0.789
    fy = 1.49 if long else 1.304
    by = 1.956 if long else 1.701
    front = 0.876 if long else 0.576
    rear = 1.854 if long else 1.092
    shell_stack(
        [
            (0.764, 2.006, 2.024, 0.18, 0.17),
            (0.842, 2.133, 2.14, 0.249, 0.249),
            (0.898, 2.188, 2.162, 0.264, 0.392),
            (0.9, 2.153, 2.149, 0.28, 0.592),
            (0.87, 2.061, 2.11, 0.312, 0.718),
            (0.837, 1.755, 2.037, 0.3, bonnet),
            (0.819, fy + 0.042, by + 0.029, 0.225, bonnet + 0.046),
        ],
        m,
    )
    shell_stack(
        [
            (0.838, fy + 0.036, by + 0.058, 0.201, bonnet - 0.016),
            (0.809, fy - 0.021, by, 0.188, bonnet + 0.109),
            (0.748, front + 0.092, rear + 0.089, 0.176, h - 0.061),
            (0.709, front, rear, 0.208, h),
        ],
        "tinted",
    )
    shell_stack(
        [
            (0.742, front + 0.076, rear + 0.068, 0.21, h - 0.07),
            (0.755, front + 0.052, rear + 0.065, 0.196, h - 0.031),
            (0.714, front, rear, 0.221, h + 0.014),
            (0.571, front - 0.144, rear - 0.144, 0.177, h + 0.056),
        ],
        m,
    )
    for s in [-1, 1]:
        for y in [-1.332, 1.317]:
            alloy(0.784 * s, y, 0.326, 0.323, s)
            ps = [
                (s * 0.894, y + 0.359 * cos(t), 0.312 + 0.365 * sin(t))
                for t in seq(0.022, pi - 0.022, 20)
            ]
            for a, b in zip(ps, ps[1:]):
                rod(a, b, 0.031, "coal", 5)
                rod(V(a) + V((0, 0, 0.038)), V(b) + V((0, 0, 0.038)), 0.02, m, 5)
        box(s * 0.85, 0, 0.211, 0.111, 1.945, 0.081, "iron")
        box(s * 0.874, 0, 0.287, 0.051, 1.927, 0.065, m)
        for k, y, f in [(1, fy, front), (-1, by, rear)]:
            u = V((s * 0.776, k * (y - 0.108), bonnet + 0.011))
            v = V((s * 0.68, k * (f - 0.063), h - 0.029))
            rod(u, v, 0.052, m, 9)
            rod(
                u + V((s * 0.028, -k * 0.083, 0)),
                v + V((s * 0.037, -k * 0.052, 0)),
                0.021,
                "grille",
                7,
            )
        for x in [-0.182, -1.117]:
            span(
                (s * 0.831, x, bonnet + 0.049),
                (s * 0.753, x + 0.035, h - 0.025),
                0.104,
                0.043,
                "coal",
            )
            box(s * 0.896, x, 0.36, 0.015, 0.01, 0.256, "iron")
            span((s * 0.895, x, 0.615), (s * 0.852, x, bonnet + 0.046), 0.014, 0.011, "iron")
            box(s * 0.881, x + 0.166, 0.715, 0.037, 0.178, 0.041, "iron")
            box(s * 0.899, x + 0.166, 0.728, 0.026, 0.153, 0.027, "rim")
        for t in [(0.859, bonnet + 0.024, "rim"), (0.841, bonnet + 0.047, "coal")]:
            box(s * t[0], -0.22, t[1], 0.021, fy + by - 0.399, 0.027, t[2])
        rod((s * 0.819, 1, 0.887), (s * 0.997, 0.933, 0.964), 0.041, "coal", 8)
        oval(0.988 * s, 0.948, 1.011, 0.126, 0.092, 0.08, m, 12, 7)
        oval(0.989 * s, 0.879, 1.014, 0.107, 0.023, 0.052, "rim", 12, 6)
        a = V((s * 0.379, 2.151, 0.598))
        b = V((s * 0.807, 2.036, 0.635))
        span(a, b, 0.079, 0.161, "grille")
        span(a + V((0, 0.026, 0)), b + V((0, 0.034, 0)), 0.065, 0.121, "lens")
        for i in [0.23, 0.58]:
            p = a.lerp(b, i)
            rod(p, p + V((0, 0.078, 0)), 0.057, "al", 12)
        box(s * 0.754, 2.097, 0.61, 0.101, 0.051, 0.071, "indicator")
        box(s * 0.613, 2.18, 0.306, 0.214, 0.048, 0.069, "grille")
        box(s * 0.611, 2.211, 0.311, 0.163, 0.032, 0.041, "al")
        box(s * 0.599, -2.141, 0.571, 0.387, 0.081, 0.147, "enamel red")
        box(s * 0.588, -2.185, 0.595, 0.328, 0.038, 0.039, "lens")
        box(s * 0.739, -2.153, 0.642, 0.121, 0.051, 0.05, "indicator")
        box(s * 0.761, -2.09, 0.549, 0.099, 0.13, 0.194, "enamel red")
        if long:
            span((s * 0.752, -2.093, 0.732), (s * 0.702, -1.89, 1.654), 0.117, 0.089, "enamel red")
            box(s * 0.539, -0.51, h + 0.032, 0.036, 2.044, 0.061, "tin")
        for j in range(2):
            rod(
                (s * 0.32, fy + 0.018, 0.893 + j * 0.027),
                (s * 0.566 - 0.33, fy + 0.017, 0.911 + j * 0.024),
                0.011,
                "coal",
                5,
            )
    box(0, 2.159, 0.419, 0.81, 0.103, 0.244, "grille")
    for j in range(4):
        box(0, 2.215, 0.468 + j * 0.054, 0.791, 0.019, 0.014, "metal")
    box(0, 2.16, 0.238, 1.06, 0.058, 0.109, "grille")
    box(0, -2.16, 0.735, 0.73, 0.096, 0.033, "rim")
    box(0, -2.164, 0.306, 1.12, 0.043, 0.068, "grille")
    for s in [-1, 1]:
        box(0, 2.214 * s, 0.351, 0.366, 0.047, 0.17, "iv")
        for i in range(4):
            box(-0.11 + i * 0.073, 2.24 * s, 0.39, 0.03, 0.011, 0.053, "teal")
        rod((0, s * 2.178, 0.619), (0, s * 2.229, 0.619), 0.059, "rim", 12)
        rod((0, s * 2.225, 0.619), (0, s * 2.232, 0.619), 0.037, "iron", 10)
    rod((0, -rear + 0.29, h + 0.05), (0.02, -rear + 0.104, h + 0.21), 0.012, "coal", 6)
    if m == "lemon":
        box(0, 0, h + 0.06, 0.461, 0.169, 0.143, "lamp")
        box(0, 0, h + 0.048, 0.529, 0.209, 0.023, "coal")
        for s in [-1, 1]:
            box(s * 0.905, -0.017, 0.679, 0.027, 3.43, 0.079, "teal")

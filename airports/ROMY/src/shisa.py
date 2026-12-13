# Pair of shell shisa, modelled from the public concourse photograph.
group("28 | Shell shisa • 1F", -153.53, -425.62, 0.044)
mat("cowrie", "EFDEBE", 0.36, 0.08, 16, 0.009)
mat("shell pink", "DEA891", 0.46, 0, 18, 0.006)
mat("reef stone", "CCB790", 0.86, 0, 9, 0.047)
part("Reef stone pedestal")
box(0, 0, 0.01, 2.67, 1.09, 0.68, "reef stone")
for j in range(83):
    x = U(-1.33, 1.33)
    y = U(-0.51, 0.51)
    oval(
        x,
        y,
        U(0.51, 0.68),
        U(0.081, 0.227),
        0.119,
        U(0.07, 0.16),
        pick(["coral", "reef stone", "iv"]),
        8,
        6,
        0.23,
    )
for s in [-1, 1]:
    for j in range(15):
        x = U(-1.32, 1.32)
        y = s * 0.494
        oval(
            x,
            y,
            U(0.154, 0.385),
            0.267,
            0.158,
            U(0.118, 0.324),
            pick(["stone", "cowrie", "reef stone"]),
            10,
            6,
            0.19,
        )
for u in [-1.29, -0.81, 0.69, 1.13]:
    for i in range(16):
        a = radians(i * 6 + 42)
        p = (u, -0.681, 0.11)
        q = (u + 0.347 * cos(a), -0.724, 0.111 + 0.37 * sin(a))
        rod(p, q, 0.017, "cowrie", 6, 0.031)
part("Guardians")
for s in [-1, 1]:
    x = 0.615 * s
    oval(x, 0.162, 1.171, 0.348, 0.413, 0.429, "cowrie", 19, 12, 0.03)
    oval(x, -0.053, 1.442, 0.326, 0.334, 0.518, "reef stone", 20, 14, 0.034)
    oval(x, -0.121, 1.91, 0.363, 0.336, 0.345, "cowrie", 24, 13, 0.027)
    oval(x, -0.39, 1.844, 0.237, 0.152, 0.117, "cowrie", 18, 8)
    oval(x, -0.493, 1.88, 0.123, 0.074, 0.053, "brown", 16, 7)
    oval(x, -0.413, 1.745, 0.223, 0.121, 0.083 if s < 0 else 0.04, "brown", 14, 7)
    oval(x, -0.417, 1.686, 0.207, 0.103, 0.059, "cowrie", 15, 7)
    for j in [-1, 1]:
        oval(x + j * 0.181, -0.424, 1.878, 0.112, 0.084, 0.073, "coral", 14, 8, 0.03)
        oval(x + j * 0.159, -0.411, 1.979, 0.072, 0.041, 0.079, "brown", 16, 8)
        oval(x + j * 0.158, -0.448, 1.976, 0.043, 0.021, 0.057, "ink", 14, 7)
        oval(x + j * 0.165, -0.469, 1.993, 0.014, 0.011, 0.014, "iv", 10, 6)
        rod(
            (x + j * 0.063, -0.443, 2.032), (x + j * 0.323, -0.321, 2.132), 0.066, "cowrie", 9, 0.04
        )
        rod((x + j * 0.162, -0.511, 1.798), (x + j * 0.178, -0.5, 1.705), 0.024, "iv", 8, 0.004)
        rod(
            (x + j * 0.229, -0.056, 2.07),
            (x + j * 0.337, 0.031, 2.291),
            0.13,
            "shell pink",
            11,
            0.009,
        )
        rod((x + j * 0.236, -0.124, 2.07), (x + j * 0.304, -0.057, 2.247), 0.078, "clay", 8, 0.012)
        oval(x + j * 0.276, 0.228, 1.089, 0.172, 0.24, 0.266, "coral", 14, 8, 0.075)
        rod(
            (x + j * 0.222, -0.208, 1.415),
            (x + j * 0.232, -0.328, 0.836),
            0.137,
            "cowrie",
            12,
            0.091,
        )
        oval(x + j * 0.242, -0.356, 0.835, 0.152, 0.167, 0.09, "cowrie", 13, 8, 0.045)
        for k in [-1, 0, 1]:
            oval(x + j * 0.24 + k * 0.072, -0.47, 0.82, 0.044, 0.107, 0.047, "iv", 9, 6)
        for k in range(14):
            t = k * 0.307
            a = (x + j * (0.3 + 0.038 * cos(t)), -0.194 + 0.176 * sin(t), 1.82 + 0.29 * cos(t))
            b = V(a) + V((j * U(0.09, 0.21), U(0.054, 0.21), 0.095 * cos(t) + 0.055))
            rod(a, b, 0.082, pick(["iv", "cowrie", "reef stone"]), 9, 0.009)
            oval(*a, 0.09, 0.064, 0.082, "shell pink" if k % 4 == 0 else "cowrie", 10, 6, 0.11)
    for k in range(8):
        a = pi * k / 7
        rod(
            (x + 0.261 * cos(a), -0.11, 2 + 0.17 * sin(a)),
            (x + 0.341 * cos(a), 0.058, 2 + 0.32 * sin(a)),
            0.083,
            "cowrie",
            9,
            0.017,
        )
    for j in range(14):
        a = j * 0.235
        oval(
            x + s * (0.35 + 0.2 * sin(a)),
            0.285,
            1.01 + a * 0.281,
            0.135 - 0.003 * j,
            0.159,
            0.164,
            pick(["coral", "cowrie", "iv"]),
            10,
            6,
            0.102,
        )
    for j in range(160):
        t = U(0, pi2)
        h = U(-1.16, 1.32)
        u = x + 0.361 * cos(t) * cos(h)
        v = -0.12 + 0.341 * sin(t) * cos(h)
        z = 1.91 + 0.36 * sin(h)
        if v < -0.296 and 1.65 < z < 2.065:
            continue
        oval(
            u, v, z, 0.047, 0.041, 0.038, pick(["cowrie", "coral", "shell pink", "iv"]), 8, 5, 0.21
        )
    for i in range(18):
        a = i * pi / 9
        oval(
            x + 0.23 * cos(a), -0.336, 1.42 + 0.212 * sin(a), 0.055, 0.059, 0.052, "iv", 9, 6, 0.09
        )
    if s > 0:
        oval(0.384, -0.48, 0.964, 0.159, 0.165, 0.164, "sea", 16, 10)
part("Braided ropes and label")
posts = [(-1.8, -0.78), (0, -0.89), (1.8, -0.78), (1.8, 0.83), (0, 0.87), (-1.8, 0.83)]
for x, y in posts:
    post(x, y, 0, 0.164, 0.064, "metal", 18, 0.038)
    post(x, y, 0.064, 0.023, 0.92, "metal")
    oval(x, y, 0.998, 0.043, 0.043, 0.043, "metal")
for a, b in zip(posts, posts[1:] + posts[:1]):
    p = V((*a, 0.949))
    q = V((*b, 0.949))
    for j in range(2):
        pts = [
            p.lerp(q, t)
            + V(
                (0, 0.01 * cos(t * 99 + pi * j), 0.011 * sin(t * 99 + pi * j) - 0.243 * sin(pi * t))
            )
            for t in seq(0, 1, 42)
        ]
        for u, v in zip(pts, pts[1:]):
            rod(u, v, 0.013, "iv", 5)
box(0, -0.641, 0.365, 0.91, 0.068, 0.221, "wood")
txt("宮古島　貝のシーサー", 0, -0.685, 0.479, 0.121, "chalk", width=0.851)

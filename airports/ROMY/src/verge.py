"""Roadside planting and infrastructure. Terminal coordinates."""

group("76 | Junction, verge and parking islands")
part("Entrance embankments")
random.seed("ROMY.verges")
for s in [-1, 1]:
    # Tree mass north of the main road, scalloped around the forecourt.
    corners = [
        (s * x, y)
        for x, y in [
            (16, -154.94),
            (25.23, -144.3),
            (31.62, -129.31),
            (180.93, -129.37),
            (180.94, -153.88),
            (75, -153.92),
        ]
    ]
    pad(corners, -0.107, 0.208, "turf")
    for a, b in zip(corners, corners[1:] + corners[:1]):
        wall(*a, *b, -0.021, 0.177, "kerb", 0.215)
    for j in range(106):
        x = s * (28 + j * 1.407)
        y = -151.31 + sin(j * 0.146) * 0.757
        hedge(x, y, U(1.07, 1.53), 1 if j % 17 in [0, 1, 2, 3] else 0, z=0.089)
        if j % 2 == 1 and abs(x) > 35:
            hedge(x, -147.4 + sin(j * 0.137), U(1.37, 2.15), 0, z=0.077)
        if j % 8 == 2 and abs(x) > 35:
            tree(x, -148.44, U(0.9, 1.41), False, 0.066)
    for j in range(11):
        t = j / 10
        hedge(
            s * (19.21 + 13.1 * t), -153.23 + 20.37 * t, U(1.26, 1.71), 1 if j < 4 else 0, z=0.094
        )
    for x in range(46, 179, 18):
        post(x * s, -154.24, 0.014, 0.056, 1.236, "iv")
        post(x * s, -154.24, 1.046, 0.063, 0.117, "orange")
    for x in [-93, -78, 111, 142]:
        u = s * abs(x)
        box(u, -154.74, 0.005, 2.46, 0.77, 0.102, "cement")
        box(u, -154.79, 0.108, 2.34, 0.61, 0.026, "iron")
        for j in range(18):
            box(u - 1.109 + j * 0.132, -154.79, 0.132, 0.04, 0.61, 0.019, "tin")
    for j in range(5):
        x = s * (24.76 + j * 1.96)
        y = -132.44 + j * 0.91
        post(x, y, 0.035, 0.081, 0.659, "metal")
        post(x, y, 0.542, 0.089, 0.081, "gold")
part("Sides of the access intersection")
for s in [-1, 1]:
    # Traffic signals on single cantilever poles. Frozen daytime state.
    x = s * 14.65
    y = -166 + s * 10.87
    post(x, y, -0.103, 0.454, 0.394, "cement")
    post(x, y, 0.281, 0.154, 6.874, "tin", 12, 0.096)
    for h in [0.355, 1.069, 4.65, 5.81, 6.89]:
        post(x, y, h, 0.166, 0.079, "metal")
    for k in [-1, 1]:
        rod((x, y, 5.87 + 0.56 * k), (x - s * 5.24, y, 5.85 + 0.088 * k), 0.056, "tin")
    rod((x, y, 5.821), (x - s * 8.94, y, 5.821), 0.098, "tin")
    box(s * 7.33, y, 5.26, 1.62, 0.25, 0.563, "slate")
    for i in range(3):
        u = s * (7.83 - i * 0.5)
        rod((u, y, 5.531), (u, y - s * 0.203, 5.531), 0.204, "coal", 16)
        rod(
            (u, y - s * 0.203, 5.531),
            (u, y - s * 0.229, 5.531),
            0.144,
            "stop" if i == 0 else "iron",
            16,
        )
        box(u, y - s * 0.263, 5.719, 0.394, 0.333, 0.041, "iron")
    for h in [0.73, 1.24]:
        box(x, y + s * 0.166, h, 0.412, 0.18, 0.441, "tin")
    # Diamond approach marks and stop lines.
    box(3.593 * s, y - s * 1.56, 0.031, 6.32, 0.481, 0.011, "chalk")
    for j in range(10):
        u = -6.3 + j * 1.394
        box(u, y - s * 1.032, 0.027, 0.564, 1.41, 0.011, "iv")
    for x in [37.52, 158.32]:
        post(x * s, -155.07, 0.013, 0.064, 2.734, "tin")
        rod((x * s, -155.12, 2.451), (x * s, -155.26, 2.451), 0.382, "tin", 20)
        rod((x * s, -155.26, 2.451), (x * s, -155.291, 2.451), 0.36, "blue", 20)
        txt("P", x * s, -155.311, 2.464, 0.519, "iv")
    for i in range(7):
        x = s * (46 + 19 * i)
        box(x, -166 + 0.41 * s, 0.012, 0.121, 0.22, 0.018, "amber")
    for j in range(3):
        u = s * (29 + 12 * j)
        # Lane edge marker studs
        for k in [-1, 1]:
            post(u, -166 + 9.6 * k, 0.008, 0.076, 0.021, "iv")
part("Parking kerbs and wayfinding")
for j in range(10):
    x = -169 + j * 34
    for y in [-113.16, -78.61]:
        post(x, y, 0.128, 1.53, 0.058, "kerb", 22)
        post(x, y, 0.186, 1.381, 0.036, "turf", 22)
    for y in [-113.89, -77.92]:
        box(x, y, 0.157, 0.159, 0.164, 1.948, "metal")
        box(x, y, 1.581, 1.383, 0.171, 0.753, "teal")
        a = pi if y > -90 else 0
        txt(
            "P   " + "ABCDEFGHIJ"[j],
            x,
            y + (0.097 if a else -0.097),
            1.951,
            0.486,
            "chalk",
            a,
            1.032,
        )
    for i in range(15):
        y = -111.19 + i * 2.127
        if abs(y + 94) < 1.34:
            continue
        hedge(x + 0.57 * sin(i * pi * 0.5), y, 0.89, 0 if i % 5 else 1, z=0.204)
part("Walkway roof gutters and crosswalk lamps")
for k in [-1, 1]:
    for y in [-65.21, -70.98]:
        box(k * 52, y, 3.385, 104, 0.141, 0.092, "tin")
        box(k * 52, y, 3.45, 104, 0.179, 0.039, "al")
        for x in [2, 12, 27, 37, 52, 62, 72, 87, 102]:
            u = k * x
            post(u + 0.185, y, 0.113, 0.063, 3.36, "al")
            for z in [0.41, 1.92, 3.17]:
                box(u + 0.169, y, z, 0.154, 0.198, 0.066, "tin")
    for x in [35.21, 48.48]:
        u = x * k
        box(u, -71.55, 0.02, 0.53, 0.53, 0.133, "cement")
        post(u, -71.55, 0.152, 0.066, 2.892, "tin")
        box(u, -71.55, 2.47, 0.864, 0.055, 0.86, "blue")
        face([(u - 0.364, -71.585, 2.54), (u + 0.364, -71.585, 2.54), (u, -71.585, 3.219)], "chalk")
        rod((u, -71.59, 3.016), (u, -71.61, 3.016), 0.056, "coal")
        for a, b in [
            ((0, 2.95), (0.03, 2.774)),
            ((0.029, 2.793), (0.124, 2.661)),
            ((0.026, 2.788), (-0.11, 2.651)),
            ((0, 2.917), (-0.104, 2.861)),
        ]:
            rod((u + a[0], -71.6, a[1]), (u + b[0], -71.6, b[1]), 0.024, "iron")
        for i in range(5):
            box(u - 0.236 + 0.118 * i, -71.613, 2.581, 0.077, 0.012, 0.041, "coal")
part("Entrance gatehouses")
for x in [-103, 79]:
    for k in [-1, 1]:
        box(x + k * 1.6, 9.562, 0.036, 0.22, 0.21, 2.869, "al")
        box(x + 2.123 * k, 11.93, 1.17, 0.144, 3.52, 1.232, "smoke")
        for d in [-1.5, -0.7, 0.7, 1.5]:
            box(x + 2.186 * k, 12 + d, 1.153, 0.133, 0.065, 1.27, "tin")
        box(x + k * 2.103, 12, 1.097, 0.391, 3.981, 0.079, "iv")
    box(x, 9.421, 2.481, 3.91, 0.118, 0.396, "teal")
    txt("業務用    SERVICE", x, 9.351, 2.672, 0.246, "iv", width=2.348)
    for u in [x + 3.04, x + 8.32]:
        box(u, 11.11, 0.024, 0.276, 2.71, 0.113, "kerb")
        post(u, 11.9, 1.312, 0.084, 0.188, "orange")
        box(u, 11.81, 0.141, 0.334, 0.42, 1.051, "gold")
        box(u, 11.581, 0.876, 0.22, 0.116, 0.216, "iron")
    for j in range(3):
        box(x + 3.88 + j * 1.42, 10, 0.034, 0.79, 0.161, 0.011, "iv")

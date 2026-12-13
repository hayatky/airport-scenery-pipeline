"""Additional fixtures in section 43. All heights precede the grade calculation."""

part("Weather stations")
for x, y in [(808, 149), (1079, 131)]:
    box(x, y, -0.156, 4.3, 3.9, 0.223, "cement")
    box(x, y - 0.8, 0.062, 1.31, 0.744, 1.53, "iv")
    for k in [-1, 1]:
        box(x + 0.328 * k, y - 1.182, 0.164, 0.619, 0.044, 1.293, "al")
        box(x + 0.328 * k, y - 1.215, 0.923, 0.057, 0.032, 0.221, "coal")
        post(x + 1.76 * k, y - 1.41, 0.051, 0.043, 1.25, "orange")
        post(x + 1.76 * k, y - 1.41, 0.58, 0.045, 0.27, "iv")
        box(x + k * 0.319, y - 0.78, 1.59, 0.64, 0.84, 0.054, "tin")
    post(x, y + 0.83, 0.06, 0.187, 0.129, "metal")
    post(x, y + 0.83, 0.17, 0.064, 2.65, "iv")
    if x == 808:
        span((x - 0.782, y + 0.83, 2.62), (x + 0.782, y + 0.83, 2.62), 0.11, 0.112, "metal")
        for k in [-1, 1]:
            span(
                (x + 0.708 * k, y + 0.83, 2.76), (x + 0.516 * k, y + 0.83, 2.41), 0.256, 0.271, "al"
            )
            rod((x + 0.611 * k, y + 0.83, 2.59), (x + 0.493 * k, y + 0.83, 2.355), 0.106, "coal")
    else:
        box(x, y + 0.83, 1.225, 0.63, 0.659, 1.249, "render")
        box(x, y + 0.83, 2.474, 0.709, 0.723, 0.085, "tin")
        post(x, y + 0.83, 2.557, 0.216, 0.054, "smoke", 16)
    post(x - 1.17, y + 1.26, 0.066, 0.051, 2.413, "orange")
    post(x - 1.17, y + 1.26, 2.45, 0.087, 0.161, "stop")
for x, k in [(-626.6, 1), (614.2, -1)]:
    for i in range(4):
        y = k * (39 + 9 * i)
        box(x, y, -0.144, 2.01, 2.01, 0.121, "cement")
        box(x, y, 0.914, 1.278, 1.21, 0.082, "al")
        for s in [-1, 1]:
            box(x + 0.5 * s, y, 0.111, 0.084, 0.758, 0.359, "tin")
            for j in range(5):
                box(x + j * 0.121 - 0.237, y + 0.589 * s, 0.554, 0.051, 0.034, 0.244, "iron")
            box(x, y + s * 0.43, 0.044, 1.153, 0.184, 0.073, "metal")
        for j in [-0.31, 0, 0.31]:
            box(x - k * 0.691, y + j, 0.816, 0.281, 0.285, 0.044, "tin")
            for t in [-0.139, 0.139]:
                box(x - k * 0.681, y + j + t, 0.524, 0.242, 0.021, 0.321, "slate")
part("Runway shoulder drainage and edging")
for k in [-1, 1]:
    for side in [-1, 1]:
        for i in range(57):
            x = k * (8.5 + 15.51 * i)
            if side < 0 and (-272 < x < 49):
                continue
            y = side * 29.813
            plane(x - 0.288, x + 0.288, y - 0.189, y + 0.189, -0.001, "tin")
            for j in range(7):
                plane(x - 0.234 + j * 0.073, x - 0.201 + j * 0.073, y - 0.154, y + 0.154, 0, "iron")
        for y in [22.5, 26.2, 29.6]:
            for lo, hi in [(1, 879)] if side > 0 else [(51, 170), (275, 879)]:
                strip(
                    min(k * lo, k * hi),
                    max(k * lo, k * hi),
                    y * side - 0.025,
                    y * side + 0.025,
                    -0.001,
                    "mastic",
                )
    for y in [-41.7, 30.52]:
        for x in [946, 979]:
            u = x * k
            box(u, y, -0.113, 0.83, 0.91, 0.091, "cement")
            post(u, y, -0.023, 0.251, 0.061, "tin", 12)
part("Inset threshold reflectors")
for k in [-1, 1]:
    for i in range(8):
        x = k * (932.5 + i * 7.92)
        y = -39.96
        post(x, y, 0.015, 0.164, 0.016, "tin", 12)
        post(x, y, 0.029, 0.099, 0.014, "sun", 10)
    for j in range(3):
        for s in [-1, 1]:
            beacon(k * 1000, s * (25.71 + j * 3.04), 0.01, "go")

# Small tufts in uneven clumps, with short grass nearest the paved area.
part("Verge clumps")
random.seed("ROMY.edge")
for j in range(6800):
    x = U(-1050, 1050)
    y = pick([-1, 1]) * U(30.14, 56.21)
    if y < 0 and (abs(x) > 885 or abs(x) < 51 or abs(x + 220) < 51):
        continue
    if abs(x) > 999 and abs(y) < 32:
        continue
    c = pick(["olive", "lime", "verge", "mown", "mown"])
    for i in range(6):
        u = x + U(-0.72, 0.72)
        v = y + U(-0.178, 0.178)
        h = U(0.115, 0.333)
        for t in [-0.06, 0.07]:
            face(
                [
                    (u - 0.021, v, -0.097),
                    (u + 0.026, v + 0.011, -0.097),
                    (u + t, v + 0.058, h - 0.129),
                    (u + t * 0.57, v - 0.004, h * 0.5 - 0.119),
                ],
                c,
            )

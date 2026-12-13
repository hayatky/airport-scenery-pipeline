# Rotunda and open-ended corridors, coordinates relative to the terminal
def bridge(no, x, y, ex, ey):
    group("3" + str(no) + " | Passenger bridge " + str(no))
    part("Fixed truss")
    dx = -9 if no == 3 else (-1 if no == 6 else 0)
    start = V((x, 19, 5.07))
    hub = V((x + dx, y, 5.07))
    end = V((ex, ey, 3.58))

    def path(a, b, side, z1, z2=None):
        f = b - a
        u = V((f.y, -f.x, 0)).normalized()
        return a + u * side + V((0, 0, z1)), b + u * side + V((0, 0, z1 if z2 == None else z2))

    def line(a, b, s, z, w, d, m):
        p, q = path(a, b, s, z)
        span(p, q, w, d, m)

    line(start, hub, 0, -0.26, 3.28, 0.51, "render")
    line(start, hub, 0, 2.89, 3.48, 0.35, "render")
    for s in [-1, 1]:
        for z in [0.21, 2.55]:
            line(start, hub, s * 1.58, z, 0.17, 0.49, "al")
        line(start, hub, s * 1.46, 1.38, 0.035, 1.97, "glass")
        line(start, hub, s * 1.43, 1.13, 0.071, 0.097, "metal")
        a, b = path(start, hub, 1.6 * s, 0.34)
        n = ceil((b - a).length / 2.64)
        for i in range(n):
            u = a.lerp(b, i / n)
            v = a.lerp(b, (i + 1) / n)
            span(u, v + V((0, 0, 2.11)), 0.18, 0.18, "al")
            span(v, u + V((0, 0, 2.11)), 0.17, 0.17, "al")
            span(u, u + V((0, 0, 2.11)), 0.13, 0.14, "iv")
    for i in range(5):
        a = start.lerp(hub, (i + 0.55) / 5)
        box(a.x, a.y, a.z + 2.68, 0.32, 1.19, 0.05, "led")
        if i % 2:
            area(a.x, a.y, a.z + 2.59, 1.58, 1.6, 60)
    part("Rotunda")
    u, v = hub.xy
    for r, z, h, m in [
        (1.21, 0, 0.23, "cement"),
        (0.86, 0.23, 3.85, "render"),
        (1.36, 4.06, 0.49, "metal"),
        (2.16, 4.55, 0.52, "al"),
        (2.17, 7.85, 0.36, "al"),
        (1.91, 8.21, 0.11, "tin"),
    ]:
        post(u, v, z, r, h, m, 32)
    for s in [-1, 1]:
        for i in range(-5, 6):
            a = i * pi / 29
            box(u + s * 1.97 * cos(a), v + 1.97 * sin(a), 5.07, 0.23, 0.24, 2.82, "render", s * a)
        box(u + 2 * s, v, 5.35, 0.099, 1.42, 1.33, "ink")
        txt(str(no), u + 2.07 * s, v, 6.02, 1.19, "chalk", s * pi / 2, 0.73)
    area(u, v, 7.628, 1.31, 1.34, 62)
    post(u, v, 8.34, 0.16, 0.21, "stop")
    # The rotunda floor stays level as far as the steel edge of the pivot.
    toe = hub.lerp(end, 1.94 / (end - hub).xy.length)
    toe.z = hub.z
    part("Telescoping tunnel")
    for j in range(3):
        a = toe.lerp(end, j / 3)
        b = toe.lerp(end, min(1, (j + 1) / 3 + 0.009))
        r = 1.25 + 0.088 * j
        h = 2.42 + 0.117 * j
        line(a, b, 0, -0.14, 2 * r + 0.19, 0.33, "tin")
        line(a, b, 0, 0.026, 2 * r, 0.063, "slate")
        line(a, b, 0, h, 2 * r + 0.29, 0.22, "al")
        line(a, b, 0, h - 0.14, 0.25, 0.063, "led")
        if j == 2:
            # End the side panels at the cab perimeter, leaving the turn clear.
            b -= (b - a).normalized() * (1.78 if no == 3 else 1.096)
        for s in [-1, 1]:
            line(a, b, r * s, h / 2, 0.13, h, "render")
            for z in [0.19, h - 0.15]:
                line(a, b, s * (r + 0.083), z, 0.087, 0.11, "metal")
            p, q = path(a, b, s * (r + 0.079), 0)
            n = ceil((q - p).length / 0.42)
            for i in range(n):
                o = p.lerp(q, i / n)
                span(o, o + V((0, 0, h)), 0.065, 0.073, "al")
            for o in [p, q]:
                span(o, o + V((0, 0, h)), 0.17, 0.18, "al")
            line(a, b, (r - 0.081) * s, 0.188, 0.043, 0.205, "tin")
            line(a, b, (r - 0.081) * s, h - 0.165, 0.05, 0.088, "al")
            line(a, b, (r - 0.071) * s, 0.764, 0.029, 0.183, "al")
            line(a, b, (r - 0.094) * s, 0.781, 0.019, 0.022, "teal")
            for t in seq(0.032, 0.967, 5):
                v = a.lerp(b, t)
                direction = V((b.y - a.y, a.x - b.x, 0)).normalized()
                n1 = v + direction * ((r - 0.075) * s) + V((0, 0, 0.056))
                span(n1, n1 + V((0, 0, h - 0.167)), 0.026, 0.022, "al")
                rod(
                    n1 + V((0, 0, 0.817)),
                    n1 + V((0, 0, 0.884)) - direction * s * 0.061,
                    0.017,
                    "tin",
                    8,
                )
            line(a, b, (r - 0.128) * s, 0.94, 0.048, 0.064, "metal")
            line(a, b, (r - 0.11) * s, -0.47, 0.16, 0.16, "iron")
        p = a.lerp(b, 0.5)
        area(p.x, p.y, p.z + h - 0.26, 1.3, 2.8, 75)
    part("Wheels, lifting cylinders and service platform")
    f = (end - hub).normalized()
    side = V((f.y, -f.x, 0)).normalized()
    along_wheel = V((f.x, f.y, 0)).normalized()
    center = hub.lerp(end, 0.812)
    center.z = 0.65
    span(center - 1.81 * side, center + 1.81 * side, 0.57, 0.54, "metal")
    for k in [-1, 1]:
        a = center + side * 1.54 * k
        post(a.x, a.y, 0.72, 0.213, 1.44, "tin")
        post(a.x, a.y, 1.97, 0.152, 1.98, "metal")
        post(a.x, a.y, 3.43, 0.215, 0.44, "al")
        for d in [-0.46, 0.46]:
            p = a + f * d
            p.z = 0.503
            for r, w, m in [(0.481, 0.247, "coal"), (0.305, 0.252, "al"), (0.14, 0.283, "tin")]:
                rod(p - w * side, p + w * side, r, m, 24)
            for b in seq(0, pi2, 7)[:-1]:
                c = p + side * k * 0.255 + along_wheel * sin(b) * 0.22 + V((0, 0, cos(b) * 0.22))
                rod(c, c + side * k * 0.024, 0.032, "iron", 6)
    p = end - f * 2 + side * 2.1
    p.z = 3.68
    span(p - f * 1.4, p + f, 1.42, 0.18, "metal")
    stair = p - f * 1.3
    bottom = stair - f * 5.82
    bottom.z = 0.1
    for s in [-1, 1]:
        a = bottom + s * side * 0.53
        b = stair + s * side * 0.53
        span(a, b, 0.104, 0.17, "tin")
        rail(a, b, 1.03, 1, "metal", 3)
    for i in range(18):
        a = bottom.lerp(stair, i / 18)
        span(a - 0.52 * side, a + 0.52 * side, 0.34, 0.08, "al")
    rail(p - f * 1.3 + side * 0.65, p + f + side * 0.65, 1.04, 0.68, "metal", 3)
    for k in [0, 1, 2]:
        points = [
            hub.lerp(end, t)
            + side * (0.7 + 0.16 * k)
            + V((0, 0, -0.49 - 0.92 * sin(pi * t * 2) ** 2 - 0.13 * k))
            for t in seq(0, 1, 34)
        ]
        for a, b in zip(points, points[1:]):
            rod(a, b, 0.056, "coal")
        for v in [points[0], points[17], points[-1]]:
            h = hub.z if v == points[0] else end.z if v == points[-1] else (hub.z + end.z) * 0.5
            post(v.x, v.y, v.z - 0.038, 0.074, h - v.z - 0.196, "iron")
            post(v.x, v.y, v.z + 0.066, 0.088, 0.078, "tin")
            post(v.x, v.y, h - 0.362, 0.099, 0.116, "metal")
    part("Cab and accordion bumper")
    if no == 3:
        p = end - f * 1.78 + side * 1.417
        q = end - f * 0.96 + side * 1.415
        span(p + 1.32 * V((0, 0, 1)), q + 1.32 * V((0, 0, 1)), 0.135, 2.64, "al")
        p = end - f * 1.78 - side * 1.421
        q = end + V((-2.17, -1.23, 0.07))
        span(p + 1.28 * V((0, 0, 1)), q + 1.28 * V((0, 0, 1)), 0.16, 2.52, "tin")
    post(ex, ey, 3.23, 1.92, 0.41, "al", 32)
    post(ex, ey, 6.28, 1.94, 0.27, "al", 32)
    for j in range(-10, 19):
        a = radians(-44 + j * 10)
        if cos(a) < -0.61:
            continue
        # Leave the rotation joint open where the telescoping passage enters.
        if V((cos(a), sin(a), 0)).dot(-f) > 0.62:
            continue
        box(ex + 1.76 * cos(a), ey + 1.76 * sin(a), 3.64, 0.116, 0.33, 2.64, "render", a)
        if 7 <= j <= 13:
            box(ex + 1.83 * cos(a), ey + 1.83 * sin(a), 4.87, 0.06, 0.33, 0.93, "smoke", a)
    box(ex, ey + 1.65, 5.98, 1.27, 0.27, 0.36, "al")
    txt("MMY  " + str(no), ex, ey + 1.81, 6.16, 0.23, "iron", pi, 1.11)
    for k in range(10):
        x = ex - (1.492 if no == 3 else 1.08) - k * (0.095 if no == 3 else 0.141)
        for s in [-1, 1]:
            box(
                x,
                ey + s * (1.19 + 0.106 * (k % 2)),
                3.62,
                0.16,
                0.147,
                2.46,
                "slate" if k % 2 else "coal",
            )
        box(x, ey, 6.04 + 0.106 * (k % 2), 0.16, 2.63, 0.148, "slate" if k % 2 else "coal")
    box(ex - 1.7, ey, 3.45, 1.59, 2.74, 0.29, "metal")
    for y in [-1.3, 1.3]:
        box(ex - 2.51, ey + y, 3.52, 0.21, 0.19, 2.79, "coal")
    box(ex - 2.51, ey, 6.26, 0.21, 2.81, 0.19, "coal")
    box(ex + 0.33, ey + 0.97, 3.64, 0.77, 0.39, 1.08, "metal")
    box(ex + 0.33, ey + 0.97, 4.73, 0.73, 0.38, 0.14, "navy")
    box(ex + 0.33, ey + 0.768, 4.737, 0.699, 0.051, 0.126, "iron")
    txt("MMY   " + str(no), ex + 0.335, ey + 0.991, 5.081, 0.073, "display", 0, 0.261)
    for k in (-1, 1):
        box(ex - 1.82, ey + k * 1.145, 3.737, 1.349, 0.072, 0.043, "gold")
        box(ex - 1.74, ey + k * 1.138, 5.836, 1.264, 0.061, 0.074, "metal")
    for i in range(7):
        post(ex - 0.77 + 0.19 * i, ey + 0.57, 6.58, 0.063, 0.05, "gold")
    for a in [ex - 0.63, ex + 0.63]:
        post(a, ey, 6.55, 0.084, 0.21, "stop")
    for d in [-1, 1]:
        u = ex + d * 1.51
        post(u, ey, 6.52, 0.038, 1.01, "metal")
        rail((u, ey - 0.81, 6.51), (u, ey + 0.81, 6.51), 1.03, 0.9, "metal", 3)

    bridge_detail(no, start, hub, toe, end, side)


run("jetway")
bridge(6, -44, 37, -52, 54.5)
bridge(5, 11.5, 37, -2, 55.6)
bridge(3, 53, 33.2, 56.4, 50.8)
group("37 | Ground handling • tugs and carts")


def wheel(x, y, r):
    for size, w, m in [(r, 0.136, "coal"), (0.64 * r, 0.14, "al"), (0.33 * r, 0.146, "iron")]:
        rod((x - w, y, r + 0.033), (x + w, y, r + 0.033), size, m, 16)


def tug(x, y, m):
    part("Tow tractor", 0.024)
    box(x, y, 0.18, 1.61, 2.84, 0.65, m)
    box(x, y - 0.72, 0.79, 1.57, 1.32, 0.37, m)
    box(x, y + 0.54, 0.81, 1.51, 1.33, 1.14, "smoke")
    box(x, y + 0.54, 1.96, 1.68, 1.51, 0.117, "iv")
    for s in (-1, 1):
        for k in (-1, 1):
            box(x + 0.743 * s, y + 0.54 + 0.63 * k, 0.86, 0.086, 0.079, 1.15, "iv")
            wheel(x + 0.794 * s, y + 0.94 * k, 0.338)
        box(x + s * 0.56, y + 1.46, 0.56, 0.29, 0.08, 0.178, "led")
        box(x + s * 0.56, y - 1.45, 0.51, 0.24, 0.07, 0.14, "cherry")
    box(x, y + 1.43, 0.26, 1.64, 0.19, 0.16, "iron")
    post(x, y + 0.39, 2.06, 0.093, 0.16, "orange")
    box(x, y + 1.224, 0.951, 0.062, 0.084, 1.024, "al")
    box(x, y - 0.169, 0.996, 0.074, 0.083, 0.964, "iv")
    for s in [-1, 1]:
        box(x + s * 0.793, y + 0.526, 1.239, 0.062, 1.27, 0.082, "al")
        box(x + s * 0.796, y + 0.36, 0.916, 0.089, 0.75, 0.28, m)
        box(x + s * 0.826, y - 0.76, 0.54, 0.046, 0.93, 0.186, "iv")
        box(x + s * 0.849, y - 1.05, 0.56, 0.022, 0.23, 0.104, "teal")
        rod((x + s * 0.769, y + 1.05, 1.78), (x + s * 0.97, y + 1.2, 1.76), 0.022, "slate")
        box(x + s * 0.973, y + 1.2, 1.57, 0.062, 0.094, 0.23, "iron")
    for i in range(5):
        box(x, y - 0.451 - 0.15 * i, 1.155, 0.95, 0.056, 0.016, "slate")
    box(x, y - 1.478, 0.264, 1.57, 0.131, 0.122, "iron")
    box(x, y - 1.51, 0.54, 0.62, 0.056, 0.178, "iv")
    for i in range(6):
        box(x, y + 1.43, 0.44 + 0.056 * i, 0.68, 0.032, 0.033, "slate")


def cart(x, y, i):
    part("Baggage dolly")
    box(x, y, 0.37, 1.66, 2.81, 0.21, "tin")
    box(x, y, 0.52, 1.61, 2.71, 0.12, "metal")
    for s in [-1, 1]:
        for k in [-1, 1]:
            wheel(x + s * 0.72, y + k * 0.88, 0.205)
        if i % 3:
            box(x, y + s * 1.36, 0.64, 1.66, 0.076, 1.24, "al")
        else:
            rail(
                (x - 0.78, y + s * 1.34, 0.61),
                (x + 0.78, y + s * 1.34, 0.61),
                0.85,
                0.71,
                "metal",
                3,
            )
    if i % 3:
        box(x, y, 1.88, 1.79, 2.86, 0.148, "iv")
        for s in [-1, 1]:
            for j in range(9):
                box(
                    x + s * 0.78,
                    y - 1.16 + j * 0.289,
                    0.65,
                    0.065,
                    0.274,
                    1.22,
                    "blue" if i % 2 else "slate",
                )
            box(x + s * 0.834, y, 1.18, 0.035, 2.58, 0.11, "iv")
            for j in [-1, 1]:
                box(x + s * 0.826, y + j * 1.26, 0.54, 0.069, 0.067, 1.34, "metal")
            for j in [-1, -0.52, 0, 0.52, 1]:
                box(x + s * 0.848, y + j, 0.68, 0.037, 0.024, 1.14, "iron")
            for j in [-1, 1]:
                box(x + 0.61 * s, y + j * 1.417, 0.67, 0.084, 0.049, 1.12, "metal")
            box(x + 0.49 * s, y - 1.424, 0.883, 0.212, 0.029, 0.086, "cherry")
        box(x, y - 1.417, 1.42, 1.46, 0.052, 0.18, "tin")
        box(x, y - 1.458, 1.48, 0.79, 0.021, 0.061, "iv")
    else:
        for j in range(12):
            box(x, y - 1.16 + j * 0.21, 0.64, 1.43, 0.082, 0.04, "al")
    for k in [-1, 1]:
        span((x + 0.489 * k, y + 1.38, 0.445), (x, y + 2.18, 0.295), 0.076, 0.074, "iron")
    span((x, y + 2.145, 0.295), (x, y + 2.47, 0.29), 0.119, 0.088, "iron")
    post(x, y + 2.365, 0.203, 0.045, 0.211, "gold")
    span((x, y - 1.32, 0.313), (x, y - 1.55, 0.31), 0.19, 0.13, "tin")


for j, (x, y) in enumerate(
    [
        (-76, 58),
        (-34, 53),
        (-21, 56),
        (22, 56),
        (29, 48),
        (77, 55),
        (82, 55),
        (115, 52),
        (-54, 25),
        (35, 25),
    ]
):
    tug(x, y, "blue" if j % 3 == 1 else "render")
    for i in range(3 if y > 40 else 1):
        cart(x, y - 3.86 * (i + 1), i + j)
part("Ramp cones")
for x in [-75, -40, -15, 20, 44, 76]:
    for y in [32, 35, 38]:
        box(x, y, 0.012, 0.47, 0.47, 0.066, "coal")
        post(x, y, 0.078, 0.195, 0.65, "orange", 12, 0.032)
        post(x, y, 0.32, 0.142, 0.116, "iv", 12, 0.116)
group("38 | High mast apron lighting")
for i, x in enumerate([-83, -30, 21, 72, 126]):
    part("Floodlight mast " + str(i + 1))
    post(x, 24, 0.012, 0.81, 1.28, "cement", 16)
    post(x, 24, 1.26, 0.51, 0.12, "metal", 16)
    post(x, 24, 1.34, 0.324, 21.46, "tin", 16, 0.167)
    post(x, 24, 22.72, 0.74, 0.22, "metal", 16)
    for j in range(8):
        a = j * pi / 4
        u = x + 1.4 * cos(a)
        v = 24 + 1.4 * sin(a)
        rod((x, 24, 22.64), (u, v, 22.64), 0.093, "iron")
        span((u, v, 22.59), (u + 0.45 * cos(a), v + 0.45 * sin(a), 22.15), 0.71, 0.25, "iron")
        span((u, v, 22.43), (u + 0.45 * cos(a), v + 0.45 * sin(a), 21.99), 0.65, 0.047, "iv")
    post(x, 24, 23, 0.12, 0.21, "stop")
    for y in [23.21, 24.79]:
        rail((x - 0.96, y, 0.02), (x + 0.98, y, 0.02), 1.09, 0.97, "gold", 2)

group("39 | Apron • service road")
part("Baggage dock pavement")
box(14, 20, -0.076, 202, 15, 0.079, "cement")
for x in range(-87, 116, 5):
    box(x, 20, 0.003, 0.029, 15, 0.007, "marl")
for y in [21.74, 26.7]:
    box(14, y, 0.003, 202, 0.162, 0.016, "iv")
for x in [-41, 9, 57]:
    for j in range(10):
        box(x - 1.64 + j * 0.36, 24, 0.021, 0.18, 5, 0.012, "iv")
for x in range(-50, 55, 8):
    box(x, 13.49, 0.02, 4.74, 0.81, 0.16, "cement")
    box(x, 13.84, 0.16, 4.71, 0.15, 0.18, "gold")
    for j in range(6):
        box(x - 2.11 + j * 0.735, 13.93, 0.16, 0.39, 0.037, 0.18, "coal")
    for s in [-1, 1]:
        u = x + 2.64 * s
        post(u, 13.79, 0.02, 0.119, 1.14, "gold")
        for z in [0.28, 0.68]:
            post(u, 13.79, z, 0.124, 0.18, "coal")
    box(x, 12.77, 3.72, 1.18, 0.25, 0.083, "led")
for x in [-38, -24, 25, 39]:
    for k in range(2):
        u = x + 2.57 * k
        for dx in [-0.79, 0.79]:
            for dy in [-0.91, 0.91]:
                box(u + dx, 16.7 + dy, 0.003, 0.23, 0.31, 0.18, "iron")
        box(u, 16.7, 0.15, 2.13, 2.25, 1.81, "al")
        box(u, 17.86, 0.32, 1.98, 0.061, 1.54, "tin")
        for j in range(4):
            box(u - 0.87 + j * 0.58, 17.91, 0.28, 0.054, 0.047, 1.65, "metal")
        for z in [0.19, 1.82]:
            box(u, 16.7, z, 2.21, 2.37, 0.113, "iron")
        txt("AKE   " + str(1619 + int(u * 7)), u, 17.97, 1.34, 0.18, "coal", pi, 1.51)

group("34 | Ramp • belt loaders & towing gear")


def loader(x, y, m):
    part("Conveyor chassis " + str(x), 0.018)
    for k in [-1, 1]:
        for v in [-1.77, 1.8]:
            wheel(x + k * 0.79, y + v, 0.341)
        box(x + k * 0.74, y, 0.48, 0.198, 5.17, 0.44, m)
        for j in range(3):
            box(x + k * 0.874, y - 1 + j * 0.46, 0.57, 0.065, 0.29, 0.094, "gold")
    box(x, y, 0.325, 1.46, 5.74, 0.47, "al")
    box(x, y - 1.7, 0.79, 1.32, 1.61, 0.47, m)
    box(x, y + 1.82, 0.798, 1.42, 1.77, 0.36, "metal")
    box(x + 0.65, y + 1.77, 1.11, 0.76, 0.64, 0.155, "ink")
    box(x + 0.65, y + 1.49, 1.24, 0.76, 0.12, 0.57, "ink")
    post(x + 0.69, y + 2.46, 1.12, 0.031, 0.48, "iron")
    post(x + 0.69, y + 2.46, 1.59, 0.22, 0.052, "iron")
    a = V((x - 0.32, y - 3.87, 0.91))
    b = V((x - 0.32, y + 3.64, 2.57))
    span(a, b, 0.93, 0.15, "coal")
    for k in [-1, 1]:
        d = V((0.515 * k, 0, 0))
        span(a + d, b + d, 0.116, 0.34, m)
        rail(a + d + V((0, 0, 0.18)), b + d + V((0, 0, 0.18)), 0.66, 1.88, "metal", 2)
        span(a + d + V((0, 0, 0.166)), b + d + V((0, 0, 0.166)), 0.098, 0.036, "gold")
        for s in [-1, 1]:
            rod(
                (x - 0.32 + 0.41 * k, y + 1.39 * s, 0.73),
                (x - 0.32 + 0.41 * k, y - s * 1.27, 1.55 - 0.28 * s),
                0.079,
                "metal",
            )
    for i in range(44):
        p = a.lerp(b, i / 44) + V((0, 0, 0.085))
        box(p.x, p.y, p.z, 0.913, 0.024, 0.026, "iron")
    for i in range(3):
        p = a.lerp(b, 0.22 + i * 0.19) + V((0, 0, 0.1))
        box(*p, 0.58, 0.69, 0.36, pick(["navy", "wine", "teal"]))
    part("Guides and steps")
    for k in [-1, 1]:
        box(x + 1.03, y + 0.88 + k * 0.39, 0.54, 0.29, 0.063, 0.98, "tin")
    for j in range(3):
        box(x + 1.04, y + 0.85, 0.33 + j * 0.31, 0.41, 0.69, 0.042, "metal")


for u, v, c in [(-69, 40, "render"), (34, 48, "blue"), (84, 37, "render"), (-92, 39, "iv")]:
    loader(u, v, c)
part("Tow bars")
for x, y in [(-37, 29), (-18, 31), (26, 30), (67, 34)]:
    for i in range(3):
        u = x + i * 0.94
        box(u, y, 0.31, 0.195, 4.84, 0.18, "gold" if i == 0 else "cherry")
        for s in [-1, 1]:
            wheel(u + s * 0.27, y, 0.173)
        rod((u - 0.32, y - 2.09, 0.4), (u + 0.32, y - 2.09, 0.4), 0.084, "metal")
        post(u, y + 2.39, 0.29, 0.145, 0.186, "iron")
part("Hose reels and electric cabinets")
for x, y in [(-40, 34), (14, 32), (49, 27)]:
    box(x, y, -0.033, 1.64, 1.12, 0.192, "cement")
    box(x, y, 0.14, 1.47, 1.01, 1.74, "al")
    for j in range(6):
        box(x, y + 0.523, 1.21 + 0.083 * j, 1.23, 0.064, 0.049, "tin")
    for k in [-1, 1]:
        post(x + k * 0.94, y, -0.065, 0.051, 1.19, "gold")
    for j in range(4):
        points = [
            (x + 0.42 * cos(a), y + 0.61 + j * 0.066, 0.74 + 0.411 * sin(a))
            for a in seq(0, pi2, 24)
        ]
        for a, b in zip(points, points[1:]):
            rod(a, b, 0.042, "coal", 6)
group("32 | Ramp • mobile steps")


def mobile(x, y):
    part("Passenger steps")
    box(x, y, 0.317, 2.54, 6.62, 0.38, "al")
    for k in [-1, 1]:
        for v in [-2.41, 2.41]:
            wheel(x + 1.2 * k, y + v, 0.31)
        p = V((x + k * 1.05, y - 3.63, 0.17))
        q = V((x + k * 1.05, y + 2.16, 3.56))
        rail(p, q, 1.21, 1.2, "metal", 4)
        span(p, q, 0.19, 0.35, "render")
        span(p + V((0, 0, 0.49)), q + V((0, 0, 0.49)), 0.107, 0.87, "al")
        span(p + V((0, 0, 0.82)), q + V((0, 0, 0.82)), 0.122, 0.21, "blue")
        for j in [-1, 1]:
            span(
                (x + k * 0.83, y + 1.83 * j, 0.56),
                (x + k * 0.83, y - 1.71 * j, 1.83 - 1.01 * j),
                0.146,
                0.13,
                "tin",
            )
        rail((x + k * 1.05, y + 2.16, 3.56), (x + k * 1.05, y + 3.74, 3.56), 1.21, 0.9, "metal", 4)
    for i in range(20):
        box(x, y - 3.51 + 0.2895 * i, 0.17 + i * 0.1695, 2, 0.29, 0.17, "al")
        box(x, y - 3.65 + 0.2895 * i, 0.341 + i * 0.1695, 2, 0.046, 0.017, "gold")
    box(x, y + 2.95, 3.4, 2.31, 1.64, 0.16, "iv")


mobile(109, 31)
mobile(114, 31)
mobile(-103, 33)

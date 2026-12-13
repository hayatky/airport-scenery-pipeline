"""Details local to the bearing and to the telescoping end of each PBB."""


def bridge_detail(no, start, hub, toe, end, side):
    up = V((0, 0, 1))
    f = (end - toe).normalized()
    along = (toe - hub).normalized()
    # Pleated fabric and a short level transition at the hinge.
    part("Pivot seal and threshold " + str(no))
    x, y = hub.xy
    for s in [-1, 1]:
        for i in range(15):
            d = i / 14
            p = hub + along * d * 1.964 + s * side * (1.197 + 0.059 * (i % 2))
            span(p, p + 2.44 * up, 0.124, 0.156, "tin" if i % 2 else "iron")
            span(
                p - side * s * 1.2 + 2.43 * up,
                p + side * s * 0.061 + 2.43 * up,
                0.144,
                0.125,
                "tin",
            )
        # Corrugated apron between the fixed structure and pivot.
        for i in range(7):
            p = hub + along * (i * 0.213) + side * s * 1.215
            q = hub + along * ((i + 1) * 0.213) + side * s * 1.215
            span(p + up * 0.919, q + up * 0.919, 0.063, 0.053, "al")
        a = toe + side * s * 1.19
        span(a - up * 0.21, a + up * 2.49, 0.105, 0.128, "al")
    for t in range(11):
        p = toe - along * (0.47 - 0.058 * t)
        span(p - side * 1.156 + up * 0.006, p + side * 1.156 + up * 0.006, 0.052, 0.019, "metal")
    post(x, y, 7.698, 0.396, 0.078, "led", 24)
    post(x, y, 7.769, 0.446, 0.129, "al", 24)
    post(x, y, 8.299, 0.49, 0.072, "iv", 24)
    for j in range(22):
        a = pi2 * j / 22
        u = x + 1.084 * cos(a)
        v = y + 1.084 * sin(a)
        post(u, v, 0.224, 0.037, 0.078, "tin", 6)
        post(u, v, 0.303, 0.023, 0.024, "iron", 8)
        u = x + 1.24 * cos(a)
        v = y + 1.24 * sin(a)
        post(u, v, 3.99, 0.039, 0.084, "iron", 6)
    for h in [0.287, 0.44, 1.68, 3.91]:
        post(x, y, h, 0.886, 0.049, "al", 32)
    box(x, y + 0.877, 0.56, 0.543, 0.147, 0.82, "tin")
    box(x, y + 0.963, 0.63, 0.491, 0.036, 0.666, "al")
    box(x + 0.182, y + 0.99, 0.774, 0.043, 0.027, 0.172, "iron")
    for k in [-1, 1]:
        rod((x + k * 0.156, y + 0.905, 1.34), (x + k * 0.156, y + 0.905, 4.09), 0.034, "metal")
    part("Truss fittings " + str(no))
    r = (hub - start).normalized()
    edge = V((r.y, -r.x, 0))
    t = atan2(r.y, r.x)
    for j in range(1, 7):
        p = start.lerp(hub, j / 7)
        span(p - up * 0.52 - edge * 1.62, p - up * 0.52 + edge * 1.62, 0.173, 0.169, "al")
        for s in [-1, 1]:
            q = p + edge * s * 1.69
            for h in [0.22, 2.48]:
                box(q.x, q.y, q.z + h - 0.122, 0.299, 0.044, 0.265, "iv", t)
                for a in [-1, 1]:
                    for b in [-1, 1]:
                        c = q + up * (h + a * 0.077) + r * b * 0.086
                        rod(c, c + edge * s * 0.041, 0.026, "metal", 6)
    for s in [-1, 1]:
        p = start + edge * s * 1.651
        q = hub + edge * s * 1.651
        span(p + 2.88 * up, q + 2.88 * up, 0.22, 0.19, "al")
        span(p + 3.087 * up, q + 3.087 * up, 0.084, 0.076, "metal")
        span(p - 0.624 * up, q - 0.624 * up, 0.089, 0.095, "tin")
        if abs(r.x) < 0.3:
            v = p.lerp(q, 0.44)
            box(v.x, v.y, 4.274, 0.103, 2.35, 0.367, "gold")
            txt("↑ 4.0 m ↑", v.x + 0.061 * s, v.y, 4.467, 0.26, "ink", s * pi / 2, 1.87)
        else:
            v = p.lerp(q, 0.62)
            box(v.x, v.y, 4.273, 0.1, 2.42, 0.367, "gold", t - pi / 2)
            w = v + edge * s * 0.066
            txt("↑ 4.0 m ↑", w.x, w.y, 4.466, 0.26, "ink", t + (pi if s < 0 else 0), 1.87)
    for k in range(3):
        span(
            start + edge * (0.86 + 0.22 * k) + up * 3.127,
            hub + edge * (0.86 + 0.22 * k) + up * 3.127,
            0.083,
            0.079,
            "metal",
        )
    for i in range(32):
        v = start.lerp(hub, i / 32)
        span(v - edge * 1.405 + up * 3.08, v + edge * 1.405 + up * 3.08, 0.038, 0.051, "iv")
    part("Bridge service equipment " + str(no))
    # Overlapping rings, cable baskets and ventilation unit.
    a = atan2(along.y, along.x)
    for j in range(3):
        d = j / 3
        p = toe.lerp(end, d + 0.047)
        v = p + up * (2.42 + 0.117 * j + 0.113)
        for t in seq(0, 1, 6):
            c = toe.lerp(end, d + 0.024 + t * 0.271)
            span(
                c - side * 1.29 + up * (2.54 + 0.117 * j),
                c + side * 1.29 + up * (2.54 + 0.117 * j),
                0.061,
                0.043,
                "iv",
            )
        for s in [-1, 1]:
            q = p + s * side * (1.38 + 0.088 * j)
            span(q - up * 0.382, q + up * (2.52 + 0.117 * j), 0.101, 0.089, "tin")
            for h in [0.11, 0.254, 2.071, 2.22]:
                r = q + up * h
                rod(r, r + side * s * 0.089, 0.034, "iron", 6)
            for t in [0.098, 0.196, 0.239]:
                v = toe.lerp(end, d + t) + side * s * (1.359 + 0.089 * j)
                span(v - 0.41 * up, v - 0.04 * up, 0.091, 0.131, "metal")
                span(v - 0.41 * up, v - 0.41 * up - side * s * 0.462, 0.11, 0.092, "tin")
    c = toe.lerp(end, 0.818) + up * 2.82
    box(*c, 2.41, 1.65, 0.072, "tin", a)
    box(*(c + 0.063 * up), 2.28, 1.51, 0.543, "iv", a)
    box(*(c + 0.61 * up), 2.36, 1.579, 0.065, "al", a)
    for k in [-1, 1]:
        v = c + along * k * 0.528
        post(v.x, v.y, c.z + 0.661, 0.412, 0.043, "iron", 24)
        post(v.x, v.y, c.z + 0.698, 0.091, 0.029, "metal", 16)
        for t in range(12):
            w = v + up * 0.717
            w.z = c.z + 0.717
            rod(w, w + V((cos(t * pi / 6), sin(t * pi / 6), 0)) * 0.397, 0.011, "tin")
        for j in range(10):
            w = c + side * k * 0.781 + along * (-0.94 + 0.206 * j)
            span(w + 0.142 * up, w + 0.491 * up, 0.042, 0.07, "iron")
    x, y = end.xy
    box(x + 0.34, y + 1.081, 4.836, 0.59, 0.119, 0.429, "iron")
    box(x + 0.34, y + 1.008, 4.889, 0.53, 0.031, 0.324, "smoke")
    for i in range(5):
        post(x + 0.08 + 0.098 * i, y + 0.859, 4.851, 0.029, 0.047, "cherry" if i == 0 else "iv")
    post(x + 0.62, y + 0.881, 4.842, 0.024, 0.136, "ink")
    oval(x + 0.62, y + 0.881, 4.983, 0.044, 0.044, 0.043, "coal")
    box(x - 2.38, y, 3.71, 0.26, 2.34, 0.039, "gold")
    for k in range(17):
        box(x - 2.38, y - 1.075 + k * 0.135, 3.748, 0.25, 0.059, 0.006, "coal", -0.29)
    box(x - 0.04, y, 6.23, 0.32, 1.14, 0.05, "led")
    area(x, y, 6.074, 0.829, 1.19, 52)
    for s in [-1, 1]:
        v = end - 2.27 * along + side * 1.542
        span(v + 0.17 * up + along * 0.457, v + 0.17 * up - along * 0.457, 0.085, 0.06, "metal")
        v += along * 0.457 * s
        span(v + 0.17 * up, v + up * 2.19, 0.067, 0.053, "tin")
        if s == 1:
            span(v + up * 2.19, v + up * 2.19 - along * 0.914, 0.086, 0.073, "tin")
    # Roof edge marker lamps and weather seals.
    for s in [-1, 1]:
        for k in range(7):
            v = toe.lerp(end, 0.687 + k * 0.035) + side * 1.532 * s + up * 0.38
            span(v - 0.179 * along, v + 0.179 * along, 0.053, 0.083, "iv" if k % 2 else "cherry")

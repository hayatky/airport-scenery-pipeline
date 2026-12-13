# Roof dimensions are in metres. Caps sit on two lime shoulders.
for key, tone in [
    ("aka", "BC5838"),
    ("burnished", "B85137"),
    ("sienna", "D37149"),
    ("shell lime", "F9EDD9"),
    ("soffit", "EBDCC2"),
    ("valley", "847466"),
]:
    mat(key, tone, 0.74, 0, 3.92, 0.002)


def cap(a, b, r=0.115):
    a, b = V(a), V(b)
    up = V((0, 0, 1))
    rod(a, b, r * 1.24, "shell lime", 12)
    rod(a + up * (r * 0.56), b + up * (r * 0.56), r, "aka", 12)
    n = max(1, round((b - a).length / 0.39))
    for j in range(n):
        p = a.lerp(b, j / n) + up * (r * 0.56)
        rod(p, p + (b - a).normalized() * 0.035, r * 1.1, "burnished", 9)


def tiled(A, B, C, D, m, spacing=0.247, detail=True):
    a, b, c, d = map(V, (A, B, C, D))
    down = V((0, 0, 0.244))
    pts = [a, b, c, d] if (c - d).length > 0.001 else [a, b, c]
    normal = (b - a).cross(c - a).normalized()
    if normal.z < 0:
        pts.reverse()
        normal = -normal
    hull([p - down for p in pts], pts, "sienna" if m == "peach" else "aka")
    face([p - down * 1.006 for p in reversed(pts)], "soffit")
    span(a - down * 0.52, b - down * 0.52, 0.26, 0.29, "ridge")
    span(a - down * 1.48, b - down * 1.48, 0.18, 0.19, "shell")
    span(a - down * 1.017, b - down * 1.017, 0.276, 0.035, "valley")
    base = (b - a).normalized()
    across = normal.cross(base)
    if (c - a).dot(across) < 0:
        across = -across
    # Intersect parallel tile runs with every edge, including oblique hips.
    px = [((p - a).dot(base), (p - a).dot(across)) for p in pts]
    l = min(u for u, v in px)
    r = max(u for u, v in px)
    n = max(1, round((r - l) / spacing))
    for i in range(n):
        u = l + (r - l) * (i + 0.5) / n
        ts = [
            y + (v - y) * (u - x) / (w - x)
            for (x, y), (w, v) in zip(px, px[1:] + px[:1])
            if min(x, w) <= u < max(x, w)
        ]
        if len(ts) != 2:
            continue
        p = a + base * u + min(ts) * across
        q = a + base * u + max(ts) * across
        if (q - p).length < 0.095:
            continue
        # The centre of the exposed half-round cover sits just above lime bedding.
        v = pick(["aka", "aka", "burnished", "sienna", "aka", "terracotta"])
        rod(p - normal * 0.024, q - normal * 0.024, 0.104, "shell lime", 8)
        rod(p + normal * 0.029, q + normal * 0.029, 0.076, v, 9)
        if min(ts) < 0.005:
            rod(
                p - across * 0.062 + normal * 0.029,
                p + across * 0.016 + normal * 0.029,
                0.083,
                v,
                10,
            )
            if detail and (b - a).length < 12:
                rod(
                    p - across * 0.068 + normal * 0.029,
                    p - across * 0.061 + normal * 0.029,
                    0.05,
                    "burnished",
                    8,
                )
        if detail and (b - a).length < 12 and (q - p).length < 7:
            for j in range(1, ceil((q - p).length / 0.44)):
                f = p + across * (j * 0.44) + normal * 0.029
                rod(f, f + across * 0.025, 0.081, "burnished", 7)
    if detail:
        n = max(1, ceil((c - a).dot(across) / 0.44))
        for j in range(1, n):
            t = j / n
            span(a.lerp(d, t), b.lerp(c, t), 0.022, 0.028, "burnished")


def folded_peak(x, y, base, peak, outline):
    apex = V((x, y, peak))
    loop = [V((u, v, base)) for u, v in outline]
    for a, b in zip(loop, loop[1:] + loop[:1]):
        tiled(a, b, apex, apex, "terracotta")
        cap(a, apex, 0.129)
    post(x, y, peak, 0.26, 0.49, "ridge", 12, 0.12)
    post(x, y, peak + 0.35, 0.143, 0.165, "iron")
    post(x, y, peak + 0.45, 0.043, 1.28, "iron")


def pitched(x, y, w, d, z, rise, axis, m="terracotta", detail=True):
    def pt(u, v, h):
        return (x + u * cos(axis) - v * sin(axis), y + u * sin(axis) + v * cos(axis), z + h)

    for k in (-1, 1):
        a, b = pt(k * w / 2, -d / 2, 0), pt(k * w / 2, d / 2, 0)
        c, e = pt(0, d / 2, rise), pt(0, -d / 2, rise)
        tiled(a, b, c, e, m, detail=detail)
        for p, q in [(a, e), (b, c)]:
            rod(p, q, 0.126, "peach", 10)
            span(V(p) - V((0, 0, 0.26)), V(q) - V((0, 0, 0.26)), 0.32, 0.46, "shell")
    cap(pt(0, -d / 2 - 0.12, rise + 0.05), pt(0, d / 2 + 0.12, rise + 0.05), 0.158)


def pyramid(x, y, rx, ry, z, h, m):
    p = [(x + rx, y, z), (x, y + ry, z), (x - rx, y, z), (x, y - ry, z)]
    t = (x, y, z + h)
    for i, a in enumerate(p):
        b = p[(i + 1) % 4]
        tiled(a, b, t, t, m)
        rod(a, t, 0.148, "ridge", 10)
        rod(V(a) + V((0, 0, 0.087)), V(t) + V((0, 0, 0.087)), 0.118, m, 10)
    post(x, y, z + h, 0.26, 0.49, "ridge", 12, 0.12)
    post(x, y, z + h + 0.45, 0.043, 1.28, "iron")


def glazing(x, y, z, length, h, angle=0, pitch=1.65, m="glass", frame="al", rows=(0.19, 0.8)):
    def panel(u, k, w, d, j, ma):
        box(x + u * cos(angle), y + u * sin(angle), z + k, w, d, j, ma, angle)

    panel(0, 0, length, 0.034, h, m)
    n = max(1, round(length / pitch))
    for u in seq(-length / 2, length / 2, n):
        panel(u, 0, 0.079, 0.15, h, frame)
    for t in (0, *rows, 1):
        panel(0, t * (h - 0.074), length, 0.145, 0.074, frame)


def wall(x1, y1, x2, y2, z, h, m="shell", w=0.22):
    span((x1, y1, z + h / 2), (x2, y2, z + h / 2), w, h, m)


def doors(x, y, z, title):
    for s in (-1, 1):
        # Sliding leaves are parked beside the clear central opening.
        for d, shift in [(1.628, 0), (1.581, -0.119)]:
            glazing(x + s * d, y + shift, z, 1.19, 2.84, 0, 1.2, "glass", "metal", (0.103, 0.476))
            box(x + s * d, y + shift - 0.079, z + 1.282, 1.185, 0.034, 0.097, "teal")
        box(x + s * 1.012, y - 0.121, z + 0.078, 0.072, 0.163, 2.677, "metal")
        box(x + s * 1.076, y - 0.219, z + 1.1, 0.042, 0.051, 0.361, "metal")
        txt("自動ドア", x + s * 1.539, y - 0.224, z + 1.33, 0.084, "iv", 0, 0.582)
    box(x, y, z, 4.41, 0.312, 0.013, "metal")
    for k in [-1, 1]:
        box(x, y + 0.265 * k, z + 2.82, 0.42, 0.179, 0.117, "coal")
    box(x, y, z + 2.84, 4.55, 0.48, 0.56, "iron")
    txt(title, x, y - 0.251, z + 3.11, 0.37, "chalk", width=3.62)

mat("enamel", "E1E6E7", 0.41, 0.27, 1.1, 0.001)
mat("PV", "233858", 0.19, 0.48)
mat("standing seam", "325A77", 0.44, 0.36, 0.88, 0.003)
mat("control", "315469", 0.12, 0.52, 0, 0, 0, 0.43)


def panel(x, y, z, w, h, a=0):
    box(x, y, z, w, 0.13, h, "iron", a)
    box(x + 0.074 * sin(a), y - 0.074 * cos(a), z + 0.045, w - 0.094, 0.03, h - 0.09, "smoke", a)
    for i in [-0.4, 0, 0.4]:
        box(
            x + i * w * cos(a) + 0.11 * sin(a),
            y + i * w * sin(a) - 0.11 * cos(a),
            z,
            0.049,
            0.05,
            h,
            "al",
            a,
        )


run("ancillary")


def building(x, y, w, d, h):
    annex_shell(x, y, w, d, h)
    part("External trim / " + str(x))
    for z in [0, h - 0.67]:
        for s in [-1, 1]:
            box(x + s * w / 2, y, z, 0.26, d + 0.15, 0.64, "stone" if z == 0 else "tin")
            if s < 0 and z == 0:
                for t in [-1, 1]:
                    box(x + t * (w / 4 + 1.22), y - d / 2, z, w / 2 - 2.44, 0.26, 0.64, "stone")
            else:
                box(x, y + s * d / 2, z, w, 0.26, 0.64, "stone" if z == 0 else "tin")
    box(x, y, h, w + 0.91, d + 0.91, 0.23, "slate")
    box(x, y, h + 0.23, w - 0.34, d - 0.34, 0.13, "cement")
    for j in range(round(h / 3.45)):
        for s in [-1, 1]:
            for u in seq(x - w / 2 + 2.06, x + w / 2 - 2.06, max(1, int((w - 3) / 3.43))):
                if s < 0 and j == 0 and abs(u - x) < 3.33:
                    continue
                panel(u, y + s * d / 2, 1.04 + j * 3.36, 2.25, 1.52, pi if s > 0 else 0)
                box(u, y + s * d / 2, 0.96 + j * 3.36, 2.6, 0.52, 0.093, "iv")
            for v in seq(y - d / 2 + 2.1, y + d / 2 - 2.1, max(1, int((d - 3) / 3.55))):
                panel(x + s * w / 2, v, 1.04 + j * 3.36, 2, 1.41, pi / 2 * s)
    for s in [-1, 1]:
        for k in [-1, 1]:
            post(x + s * (w / 2 - 0.49), y + k * (d / 2 + 0.18), 0, 0.09, h, "al")
    for s in [-1, 1]:
        box(x + s * 2.34, y - d / 2 - 0.29, 0, 0.34, 0.84, 3.52, "render")
    box(x, y - d / 2 - 0.29, 3.38, 5, 0.74, 0.22, "render")
    doors(x, y - d / 2 - 0.69, 0.115, "関係者入口   Staff")
    box(x, y - d / 2 - 1, 3.44, 6.2, 3, 0.33, "tin")
    for j in range(3):
        u = x - w / 2 + 2.33 + 2.26 * j
        box(u, y, h + 0.33, 1.76, 2.46, 1.43, "al")
        for k in range(10):
            box(u, y - 1.26, h + 0.45 + k * 0.106, 1.63, 0.072, 0.056, "slate")
        for k in [-1, 1]:
            post(u, y + k * 0.58, h + 1.76, 0.49, 0.046, "coal", 18)
            for i in range(6):
                box(u, y + k * 0.58, h + 1.81, 0.94, 0.022, 0.032, "metal", i * pi / 6)


def ring(x, y, z, r, n=12):
    return [
        (x + r * cos((i + 0.5) * pi2 / n), y + r * sin((i + 0.5) * pi2 / n), z) for i in range(n)
    ]


group("50 | Tower • operations")
part("East compound")
box(143, -4, -0.077, 125, 72, 0.082, "paving")
box(99, 20, -0.071, 36, 15, 0.082, "cement")
building(130, -5, 36, 19, 8.12)
part("Tower shaft")
x = 128
y = 8.5
box(x, y, 0, 9, 9.8, 20.7, "render")
for h in [4.26, 8.37, 12.65, 16.92, 20.22]:
    box(x, y, h, 9.3, 10.09, 0.22, "al")
    for s in [-1, 1]:
        panel(x + 4.51 * s, y + 2.54, h - 2.74, 1.09, 1.79, pi / 2 * s)
        panel(x + 2.38 * s, y + 4.92, h - 2.53, 1.23, 1.71, pi)
        box(x + 4.55 * s, y - 2.07, h - 3.93, 0.41, 1.29, 3.95, "enamel")
for k in [-1, 1]:
    post(x + 4.04 * k, y + 4.97, 0.07, 0.12, 20.27, "metal")
part("Tower gallery")
for z, r, h, t, m in [
    (19.81, 5.49, 1.37, 7.11, "enamel"),
    (21.18, 7.13, 0.44, 7.13, "tin"),
    (21.62, 5.26, 1.13, 5.46, "render"),
    (22.75, 5.49, 0.23, 5.59, "iron"),
    (26.16, 6.54, 0.29, 6.54, "iron"),
    (26.45, 6.56, 0.92, 5.09, "slate"),
    (27.37, 5.11, 0.17, 5.1, "tin"),
]:
    hull(ring(x, y, z, r), ring(x, y, z + h, t), m)
base = ring(x, y, 22.98, 5.51)
top = ring(x, y, 26.16, 6.22)
deck = ring(x, y, 21.63, 6.96)
for i in range(12):
    j = (i + 1) % 12
    face([base[i], base[j], top[j], top[i]], "control")
    span(base[i], top[i], 0.23, 0.24, "iron")
    span(top[i], top[j], 0.24, 0.26, "coal")
    rail(deck[i], deck[j], 1.03, 1.27, "metal", 4)
    p = V(base[i]).lerp(V(top[i]), 0.75)
    q = V(base[j]).lerp(V(top[j]), 0.75)
    rod(p, q, 0.044, "iron")
    if i % 3 == 0:
        post(*deck[i], 0.048, 5.66, "metal")
        post(deck[i][0], deck[i][1], 27.29, 0.089, 0.18, "stop")
part("Cab interior • schematic")
post(x, y, 22.69, 5.39, 0.26, "slate", 32)
for i in range(10):
    a = i * pi2 / 10
    dx, dy = cos(a), sin(a)

    def cab(r, z, w, d, h, m):
        box(x + r * dx, y + r * dy, z, w, d, h, m, a)

    cab(4.24, 22.95, 1.08, 2.63, 0.76, "iron")
    cab(4.22, 23.71, 1.23, 2.7, 0.072, "tin")
    cab(4.53, 23.79, 0.12, 1.37, 0.7, "coal")
    cab(4.45, 23.83, 0.05, 1.27, 0.61, "teal")
    cab(4.04, 23.81, 0.28, 0.63, 0.05, "ink")
    post(x + 3 * dx, y + 3 * dy, 22.95, 0.054, 0.41, "metal")
    cab(3, 23.36, 0.56, 0.58, 0.13, "coal")
    cab(2.73, 23.49, 0.132, 0.58, 0.68, "navy")
area(x, y, 25.72, 6, 6, 468)
part("Roof instruments")
for i in range(10):
    u = x + 3.99 * cos(i * pi / 5)
    v = y + 3.99 * sin(i * pi / 5)
    post(u, v, 27.54, 0.062, U(1.18, 3.91), "metal")
post(x, y, 27.54, 0.53, 0.44, "iv")
post(x, y, 27.98, 0.17, 3.32, "tin")
post(x, y, 31.31, 0.133, 0.24, "stop")
for u in [x - 1.94, x + 1.94]:
    oval(u, y, 28.07, 0.54, 0.54, 0.64, "iv", 16, 9)
part("Beacon mast")
for i in range(9):
    z = i * 2.5
    m = "iv" if i % 2 else "orange"
    for s in [-1, 1]:
        for k in [-1, 1]:
            u = 93 + s * 0.68
            v = -23 + k * 0.68
            post(u, v, z, 0.067, 2.5, m, 8)
            rod((u, v, z), (93 - s * 0.68, v, z + 2.5), 0.033, m)
            rod((u, v, z), (u, -23 - k * 0.68, z + 2.5), 0.033, m)
box(93, -23, 22.5, 2.43, 2.43, 0.21, "tin")
post(93, -23, 22.71, 0.57, 0.47, "coal")
post(93, -23, 23.18, 0.44, 0.54, "go")
post(93, -23, 23.73, 0.45, 0.09, "iron")
tower_trim()
group("51 | Cargo • photovoltaic warehouse")
part("Cargo yard")
box(-143, -6, -0.078, 113, 74, 0.083, "cement")
box(-131, 32, -0.074, 91, 11, 0.075, "paving")
box(-174, 70, -0.069, 21, 80, 0.075, "cement")
box(-73.5, -9, -0.068, 27, 51, 0.075, "cement")
for x in range(-193, -95, 5):
    box(x, -3, 0.005, 0.026, 67, 0.005, "marl")
for y in [-34, -25, -12, 17, 26]:
    box(-142, y, 0.006, 103, 0.031, 0.006, "marl")
part("Blue steel roof and solar array")
x = -158
y = 1
for s in [-1, 1]:
    span((x, y, 9.31), (x, y + 13.7 * s, 7.67), 55, 0.24, "standing seam")
    for i in range(148):
        u = x - 27.21 + 0.37 * i
        span((u, y, 9.45), (u, y + 13.7 * s, 7.81), 0.064, 0.088, "standing seam")
    for i in range(24):
        for j in range(9):
            u = x - 22.17 + i * 1.93
            v = 0.87 + j * 1.22
            h = 9.61 - v * 0.11971
            span((u, y + v * s, h), (u, y + (v + 1.18) * s, h - 0.141), 1.884, 0.077, "PV")
            for k in [-0.94, 0, 0.94]:
                rod(
                    (u + k, y + v * s, h + 0.039),
                    (u + k, y + (v + 1.18) * s, h - 0.101),
                    0.013,
                    "metal",
                    5,
                )
            box(u, y + v * s, h + 0.042, 1.89, 0.027, 0.029, "al")
    for k in [-1, 1]:
        u = x + 26 * k
        face([(u, y, 9.27), (u, y + 9 * s, 8.15), (u, y + 9 * s, 7.14), (u, y, 7.14)], "enamel")
        box(u, y, 0.02, 0.18, 18, 7.34, "enamel")
        for i in range(29):
            v = y + i * 0.31 * s
            box(u + k * 0.11, v, 0, 0.098, 0.053, 9.17 - i * 0.037, "al")
    box(x, y + 9 * s, 5.8, 52, 0.2, 2.43, "enamel")
    for i in range(9):
        u = x - 26 + i * 6.5
        v = y + 9 * s
        box(u, v, 0.03, 0.43, 0.46, 7.98, "al")
        span((u, v, 5.77), (u, y + 13.38 * s, 7.51), 0.176, 0.218, "tin")
        for k in [-1, 1]:
            post(u + k * 0.39, v + s * 0.57, 0.03, 0.094, 1.26, "gold")
            post(u + k * 0.39, v + s * 0.57, 0.65, 0.096, 0.25, "coal")
        if i == 8:
            continue
        if i in [0, 3, 5, 7]:
            box(u + 3.25, v, 0.04, 6.32, 0.13, 5.94, "metal")
            for k in range(36):
                box(u + 3.25, v + 0.078 * s, 0.1 + 0.16 * k, 6.14, 0.039, 0.047, "al")
        box(u + 3.25, v + 0.19 * s, 6.17, 1.52, 0.08, 0.74, "blue")
        txt(str(i + 1).zfill(2), u + 3.25, v + 0.25 * s, 6.54, 0.6, "chalk", pi if s > 0 else 0)
        box(u + 3.25, v + s * 2.6, 7.06, 1.83, 0.29, 0.064, "led")
        box(u, y + 14.35 * s, 0.017, 0.14, 10.17, 0.012, "gold")
box(x, y, 9.39, 55.46, 0.42, 0.27, "standing seam")
box(x, y, 0.022, 52, 18, 0.089, "paving")
for i in range(9):
    u = x - 26 + i * 6.5
    box(u, y, 7.46, 0.19, 18, 0.33, "tin")
    for j in range(6):
        v = y - 9 + j * 3
        span((u, v, 7.61), (u, v + 1.5, 8.99 - 0.12 * abs(v + 1.5 - y)), 0.083, 0.082, "tin")
        span((u, v + 1.5, 8.99 - 0.12 * abs(v + 1.5 - y)), (u, v + 3, 7.61), 0.083, 0.082, "tin")
    if i < 8:
        box(u + 3.25, y, 7.12, 0.44, 4.8, 0.083, "lamp")
        area(u + 3.25, y, 6.94, 4, 8, 283)
part("Air freight pallets")
for i in range(12):
    u = -181 + 4 * i
    for v in [-3, 4]:
        box(u, v, 0.122, 2.6, 2.48, 0.22, "metal")
        for j in range(3):
            for k in range(3):
                for h in range(random.randint(1, 4)):
                    a = u - 0.78 + j * 0.78
                    b = v - 0.78 + k * 0.78
                    box(
                        a,
                        b,
                        0.35 + h * 0.55,
                        0.74,
                        0.72,
                        0.542,
                        pick(["oak", "sand", "iv", "brown"]),
                    )
                    box(a, b, 0.891 + h * 0.55, 0.083, 0.715, 0.006, "iv")
                    box(a, b + 0.36, 0.482 + h * 0.55, 0.08, 0.006, 0.409, "iv")
                    box(a - 0.191, b + 0.364, 0.514 + h * 0.55, 0.191, 0.007, 0.153, "chalk")
                    box(a - 0.191, b + 0.369, 0.591 + h * 0.55, 0.122, 0.006, 0.024, "coal")
                    box(a - 0.191, b + 0.369, 0.555 + h * 0.55, 0.119, 0.006, 0.008, "slate")
        for k in [-1, 1]:
            for l in [-1, 1]:
                box(u + 0.72 * l, v + k * 1.22, 0.34, 0.064, 0.049, 2.19, "teal")
cargo_fittings()
part("Cargo annex")
building(-157, -27, 53, 11, 4.04)
box(-157, -34.591, 3.44, 6.25, 0.153, 0.59, "render")
txt("宮古空港  貨物地区", -157, -34.68, 3.735, 0.472, "blue", width=4.68)
for k in range(2):
    u = -128 + 2.42 * k
    box(u, 2, 0.03, 2.28, 6.17, 2.98, "enamel")
    for i in range(16):
        box(u, -1.14, 0.42 + i * 0.137, 1.97, 0.075, 0.055, "tin")


def truck(x, y):
    truck_trim(x, y)
    box(x, y, 0.56, 2.31, 6.72, 0.52, "iron")
    box(x, y - 2.42, 1.03, 2.37, 1.87, 1.84, "render")
    box(x, y - 3.38, 1.61, 2.09, 0.073, 1.04, "navy")
    box(x, y + 0.93, 1.08, 2.39, 4.85, 2.68, "enamel")
    for s in [-1, 1]:
        box(x + s * 1.19, y - 2.38, 1.65, 0.058, 1.46, 0.94, "smoke")
        for v in [-2.44, 2.35]:
            rod((x + s * 0.81, y + v, 0.47), (x + s * 1.24, y + v, 0.47), 0.46, "coal", 16)
            rod((x + s * 1.22, y + v, 0.47), (x + s * 1.27, y + v, 0.47), 0.238, "metal", 16)
        box(x + s * 1.21, y + 0.93, 1.71, 0.055, 4.79, 0.27, "blue")
        box(x + s * 0.81, y - 3.42, 1.14, 0.39, 0.11, 0.21, "led")
    for i in range(5):
        box(x, y - 3.42, 0.91 + i * 0.106, 1.22, 0.12, 0.049, "slate")


part("Box trucks", 0.023)
for u in [-174, -167, -148, -141]:
    truck(u, -13.23)
group("52 | Maintenance bays • inferred use")
part("Portal frame")
x = 178
y = 2
box(x, y, 0, 24, 32, 0.18, "paving")
for s in [-1, 1]:
    box(x + s * 11.91, y, 0.18, 0.23, 32, 8.31, "enamel")
    span((x, y, 10.42), (x + 12.56 * s, y, 8.52), 33, 0.245, "enamel")
    for j in range(80):
        v = y - 16 + 0.406 * j
        span((x, v, 10.56), (x + s * 12.62, v, 8.66), 0.058, 0.084, "al")
        box(x + s * 12.06, v, 0.12, 0.086, 0.052, 8.34, "al")
    for v in seq(-14, 18, 6):
        box(x + s * 11.61, v, 0.17, 0.21, 0.29, 8.16, "tin")
        span((x + s * 11.61, v, 8.33), (x, v, 10.23), 0.26, 0.29, "tin")
        span((x + s * 11.61, v, 6.62), (x + s * 8.86, v, 8.71), 0.14, 0.14, "tin")
    for v in [-14, 18]:
        face([(x, v, 10.43), (x + s * 12, v, 8.54), (x + s * 12, v, 7.19), (x, v, 7.19)], "enamel")
    box(x + s * 7.87, 18, 0.18, 8.19, 0.23, 7.18, "al")
    for i in range(5):
        u = x + s * (4.52 + 1.61 * i)
        box(u, 18.17, 0.18, 0.067, 0.084, 7.19, "metal")
        panel(u + s * 0.62, 18.16, 4.37, 1.19, 1.29, pi)
    box(x + s * 8, y, 0.18, 4, 17, 0.055, "stone")
    for j in range(5):
        box(x + s * 10.67, y - 7 + j * 3, 0.18, 1.14, 2.85, 2.3, "blue")
        for k in range(7):
            box(x + s * 10.07, y - 7 + j * 3, 0.45 + k * 0.26, 0.059, 2.62, 0.032, "metal")
box(x, -14, 0.18, 24, 0.28, 7.31, "enamel")
for u in [-8, 0, 8]:
    panel(178 + u, -14.14, 2.12, 4.1, 1.87)
    for v in [-8, 0, 8, 16]:
        box(x + u, v, 7.46, 2.51, 0.36, 0.11, "led")
        area(x + u, v, 7.28, 5, 6, 288)
for i in range(6):
    box(x, -10 + i * 4, 0.19, 5.27, 0.143, 0.028, "gold")
for u in [-3.4, 3.4]:
    box(x + u, 5, 0.19, 0.15, 26, 0.019, "gold")
part("Service van")
flush()
offset.z = 0.178
truck(182, -5)
for s in [-1, 1]:
    box(182 + s * 1.19, -1.62, 1.061, 0.098, 0.11, 2.74, "tin")
    box(182 + 0.55 * s, -1.61, 1.21, 0.068, 0.084, 2.37, "metal")
    box(182 + 0.79 * s, -1.59, 0.75, 0.42, 0.13, 0.19, "cherry")
    box(182 + s * 1.213, -4.24, 2.59, 0.064, 4.63, 0.18, "teal")
box(182, -1.54, 0.62, 2.39, 0.18, 0.21, "slate")
txt("宮 古", 182, -1.51, 2.9, 0.52, "teal", pi, 1.62)
flush()
offset.z = 0
part("Plant")
building(96, 1, 12, 35, 4.33)
for j in [-1, 1]:
    u = 154 + j * 2.94
    post(u, -5, 0, 2.62, 5.5, "iv", 32)
    post(u, -5, 5.5, 2.67, 0.36, "metal", 32, 2.31)
    for z in [0.23, 2.36, 4.94]:
        post(u, -5, z, 2.66, 0.13, "tin", 32)
    for k in range(8):
        box(u + 2.67, -5, 0.5 + k * 0.64, 0.27, 0.59, 0.064, "metal")

group("53 | Workshop • equipment")
part("Door drives, overhead hoist")
for s in [-1, 1]:
    u = 178 + s * 9.4
    box(u, 2, 6.67, 0.39, 31.9, 0.51, "gold")
    for v in [-12, -6, 0, 6, 12, 17]:
        span((178 + 11.44 * s, v, 5.08), (u, v, 6.77), 0.2, 0.21, "tin")
    box(u, 4, 7.18, 0.87, 1.46, 0.37, "coal")
    box(178 + s * 3.82, 18.23, 0.22, 0.2, 0.2, 6.98, "gold")
    for k in range(12):
        box(178 + s * 3.82, 18.24, 0.24 + k * 0.55, 0.21, 0.23, 0.24, "ink")
box(178, 4, 7.36, 20.46, 1, 0.62, "gold")
for i in range(8):
    box(178, 3.53 + i * 0.14, 7.31, 20.8, 0.055, 0.08, "brown")
box(175, 4, 6.93, 1.31, 1.24, 0.43, "iron")
for u in [174.84, 175.16]:
    post(u, 4, 4.18, 0.021, 2.85, "metal")
post(175, 4, 3.86, 0.19, 0.35, "orange")
for a, b in zip(arc(175, 3.71, 0.15, 90, 337), arc(175, 3.71, 0.15, 90, 337)[1:]):
    rod((a[0], 4, a[1]), (b[0], 4, b[1]), 0.041, "iron")
part("Parts shelves & workbenches")
for x in [170.5, 185.5]:
    for j in range(3):
        y = -11 + j * 1.95
        box(x, y, 0.18, 3.52, 0.93, 0.74, "tin")
        box(x, y, 0.92, 3.69, 0.97, 0.14, "wood")
        for k in range(4):
            box(x - 1.27 + 0.81 * k, y + 0.48, 0.24, 0.75, 0.063, 0.57, "iron")
        for k in range(6):
            box(
                x + U(-1.41, 1.41),
                y + U(-0.28, 0.28),
                1.07,
                0.36,
                0.29,
                U(0.12, 0.43),
                pick(["cherry", "blue", "iron", "al"]),
            )
for x in [167.98, 188.02]:
    for j in range(4):
        y = 4.6 + 2.85 * j
        for k in [-1, 1]:
            box(x, y + 1.31 * k, 0.19, 0.92, 0.084, 3.47, "gold")
        for i in range(4):
            box(x, y, 0.38 + i * 0.82, 1.02, 2.72, 0.079, "tin")
            for k in range(4):
                box(
                    x,
                    y - 0.88 + k * 0.59,
                    0.47 + i * 0.82,
                    0.85,
                    0.56,
                    U(0.38, 0.69),
                    pick(["oak", "stone", "sea", "cherry"]),
                )
for s in [-1, 1]:
    box(178 + 5.2 * s, -13.67, 0.18, 3.1, 0.135, 3.3, "slate")
    for j in range(18):
        box(178 + 5.2 * s, -13.56, 0.28 + 0.17 * j, 3.04, 0.068, 0.039, "al")
    box(178 + 5.2 * s, -13.63, 3.61, 3.2, 0.14, 0.51, "teal")
    txt("SERVICE", 178 + 5.2 * s, -13.53, 3.85, 0.43, "chalk", pi, 2.14)
workshop_trim()
group("54 | Tower • console trim")
part("Task chairs and displays")
for i in range(10):
    a = i * pi2 / 10
    dx, dy = cos(a), sin(a)

    def cab(r, z, w, d, h, m, off=0):
        box(128 + r * dx - off * dy, 8.5 + r * dy + off * dx, z, w, d, h, m, a)

    cab(4.398, 23.88, 0.017, 1.17, 0.51, "navy")
    for j in range(8):
        cab(4.382, 23.917 + j * 0.055, 0.008, 0.522, 0.009, "teal", -0.25)
        for k in range(4):
            cab(
                4.381,
                23.912 + j * 0.055,
                0.009,
                0.074,
                0.015,
                pick(["display", "lime", "amber", "sea"]),
                0.127 + 0.118 * k,
            )
    for j in [-1, 1]:
        cab(4.32, 23.8, 0.51, 0.44, 0.23, "ink", 0.98 * j)
        for l in range(3):
            cab(4.25, 24.04, 0.21, 0.064, 0.021, "iv", 0.98 * j + 0.111 * (l - 1))
        cab(3, 23.6, 0.35, 0.076, 0.06, "iron", 0.31 * j)
        cab(3, 23.41, 0.059, 0.057, 0.22, "metal", 0.31 * j)
    cab(3, 22.967, 0.67, 0.067, 0.06, "iron")
    cab(3, 22.974, 0.06, 0.62, 0.06, "iron")
    cab(4.05, 23.865, 0.22, 0.56, 0.02, "slate")
    for j in range(10):
        cab(4.05, 23.884, 0.2, 0.041, 0.008, "al", -0.23 + j * 0.049)
post(128, 8.5, 25.87, 3.56, 0.13, "slate", 24)
for i in range(10):
    a = i * pi2 / 10
    post(128 + 2.81 * cos(a), 8.5 + 2.81 * sin(a), 25.83, 0.133, 0.042, "lamp", 16)

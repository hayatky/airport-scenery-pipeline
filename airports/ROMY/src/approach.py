"""Centreline arrays. Explicit lengths from the ROMY AD chart. Mounts are illustrative."""


def lamp_row(x, y, z, k, flasher=False):
    r = 0.159 if flasher else 0.114
    post(x, y, z, 0.051, 0.171, "iron", 10)
    post(x, y, z + 0.117, 0.084, 0.074, "gold", 8)
    rod((x - k * 0.144, y, z + 0.219), (x + k * 0.09, y, z + 0.219), r, "gold", 14)
    rod((x + k * 0.083, y, z + 0.219), (x + k * 0.157, y, z + 0.219), r * 0.974, "coal", 14)
    rod(
        (x + k * 0.154, y, z + 0.219),
        (x + k * 0.181, y, z + 0.219),
        r * 0.819,
        "led" if flasher else "lamp",
        14,
    )
    box(x, y, z + 0.218 + r, 0.354, 0.221, 0.028, "iron")


def trestle(x, y, z, r):
    # This collection is draped onto the runway profile when the module returns.
    base = land(x, y) - ground(x, y) + 0.093 if abs(x) > 1100 else -0.053
    box(x, y, base - 0.377, 0.98, 0.89, 0.454, "cement")
    box(x, y, base + 0.076, 0.58, 0.49, 0.062, "iron")
    post(x, y, base + 0.112, r, z - base - 0.093, "orange", 10)
    post(x, y, base + (z - base) * 0.43, r + 0.006, (z - base) * 0.23, "iv", 10)
    for d in [-0.23, 0.23]:
        for t in [-0.181, 0.181]:
            post(x + d, y + t, base + 0.121, 0.025, 0.041, "tin", 6)
    if z - base > 1.88:
        for k in [-1, 1]:
            box(x + 1.36 * k, y, base - 0.32, 0.439, 0.493, 0.39, "cement")
            rod((x + 1.36 * k, y, base + 0.049), (x, y, base + 0.787 * (z - base)), 0.039, "orange")
        box(x, y, base + 0.143, 0.35, 0.36, 0.453, "tin")


for k in [-1, 1]:
    part("Approach barrette 04" if k < 0 else "Approach barrette 22")
    for distance in range(60 if k < 0 else 30, 421 if k < 0 else 901, 60 if k < 0 else 30):
        x = k * (1000 + distance)
        z = max(1.14 + distance * 0.0034, land(x, 0) - ground(x, 0) + 1.46)
        r = 15 if distance == 300 else 2.25
        for u in [-14.61, -7.54, 0, 7.54, 14.61] if r > 5 else [-1.669, 1.669]:
            trestle(x, u, z, 0.097)
        box(x, 0, z, 0.18, 2 * r + 0.37, 0.179, "orange")
        box(x, 0, z + 0.179, 0.246, 2 * r + 0.42, 0.032, "iron")
        for y in seq(-r, r, 30 if r > 5 else 4):
            lamp_row(x, y, z + 0.211, k)
        if k == 1 and distance >= 420:
            box(x, 0, z + 0.194, 0.229, 0.557, 0.51, "slate")
            lamp_row(x, 0, z + 0.686, k, True)
    if k < 0:
        part("Approach beacon 04")
        for x in [-1600, -1900]:
            z = land(x, 0) - grade(x) + 3.28
            trestle(x, 0, z, 0.109)
            box(x, 0, z, 0.46, 1.77, 0.213, "orange")
            for y in [-0.579, 0, 0.579]:
                lamp_row(x, y, z + 0.21, k, True)

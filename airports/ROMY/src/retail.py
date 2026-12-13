"""Shop fittings for the second floor and the entrance kiosk."""


def gifts(x, y, z, width, j, theme):
    n = max(3, round(width / 0.242))
    for i in range(n):
        u = x + width * ((i + 0.5) / n - 0.5)
        tint = theme[(i // 3 + j) % len(theme)]
        if j % 3 == 1:
            post(u, y, z, 0.073, 0.179, tint, 10, 0.068)
            post(u, y, z + 0.177, 0.068, 0.056, tint, 10, 0.026)
            post(u, y, z + 0.231, 0.026, 0.047, tint)
            post(u, y, z + 0.272, 0.027, 0.032, "gold")
            post(u, y, z + 0.035, 0.074, 0.098, "iv", 10, 0.072)
            box(u, y + 0.072, z + 0.064, 0.079, 0.01, 0.046, theme[(j + 2) % len(theme)])
        elif j % 3 == 0:
            for k in range(3):
                box(u, y, z + 0.078 * k, 0.94 * width / n, 0.275, 0.076, tint)
                box(u, y + 0.142, z + 0.078 * k + 0.019, 0.53 * width / n, 0.009, 0.038, "display")
            box(u, y, z + 0.234, 0.046, 0.27, 0.005, "gold")
        else:
            box(u, y, z, width / n * 0.87, 0.162, 0.255, tint)
            box(u, y + 0.087, z + 0.032, width / n * 0.78, 0.015, 0.171, "iv")
            rod(
                (u, y + 0.095, z + 0.124),
                (u, y + 0.1, z + 0.124),
                0.05,
                theme[(j + 3) % len(theme)],
                12,
            )
        if i % 3 == 0:
            box(u, y + 0.174, z - 0.024, 0.141, 0.013, 0.049, "iv")
            box(u, y + 0.183, z - 0.017, 0.076, 0.009, 0.016, "iron")


def shopfront(x, i, name):
    brand = ["indigo", "sea", "reef", "cherry", "wood", "wine", "dawn", "cyan", "olive", "brown"][i]
    theme = [brand, ["gold", "orange", "sky", "pink", "sea"][i % 5], "iv", "navy", "wine", "gold"]
    slogan = [
        "免税品",
        "島のお菓子",
        "宮古みやげ",
        "黒　糖",
        "地　酒",
        "美ら海",
        "島の恵み",
        "雪　塩",
        "おみやげ",
        "ちんすこう",
    ][i]
    box(x, -23.79, 5.082, 9.31, 7.56, 0.009, "floor" if i % 2 else "iv")
    for j in [-1, 1]:
        u = x + j * 3.64
        box(u, -20.69, 5.094, 1.64, 0.72, 0.54, "iv")
        box(u, -20.64, 5.6, 1.66, 0.89, 0.056, "oak")
        for k in range(3):
            box(u, -20.62, 5.65 + k * 0.363, 1.59, 0.4, 0.044, "al")
            gifts(u, -20.59, 5.695 + k * 0.363, 1.53, k + i, theme)
        box(u, -20.33, 6.89, 1.51, 0.061, 0.46, brand)
        txt(slogan, u, -20.284, 7.12, 0.282, "display", pi, 1.29)
        # Suspended pennant at the open edge of the storefront.
        u = x + j * 4.38
        box(u, -19.465, 6.17, 0.536, 0.028, 1.795, brand)
        box(u, -19.44, 6.28, 0.339, 0.018, 0.039, "iv")
        rod((u - 0.317, -19.47, 7.99), (u + 0.317, -19.47, 7.99), 0.034, "oak")
        rod((u, -19.47, 7.99), (u, -20, 8.15), 0.027, "oak")
        for k, t in enumerate(slogan.replace("　", "")):
            txt(t, u, -19.43, 7.741 - k * 0.291, 0.241, "display", pi)
        u = x + j * (1.82 if i % 2 else 1.68)
        # Tiered gift gondola with a continuous aisle through the centre.
        base = 5.086
        y = -19.63 if i % 3 else -19.89
        box(u, y, base, 1.49, 1.22, 0.12, "metal")
        box(u, y, base + 0.12, 1.64, 1.39, 0.51, "iv")
        box(u, y + 0.701, base + 0.17, 1.54, 0.023, 0.393, brand)
        txt(slogan, u, y + 0.72, base + 0.376, 0.219, "display", pi, 1.14)
        for k in range(3):
            v = y + 0.43 - k * 0.426
            z = base + 0.63 + k * 0.173
            box(u, v, base + 0.628, 1.64, 0.43, k * 0.173 + 0.054, "oak")
            gifts(u, v, z + 0.054, 1.55, k + i, theme)
        box(u, y - 0.602, base + 1.007, 1.63, 0.042, 0.554, "iv")
        box(u, y - 0.573, base + 1.367, 1.56, 0.023, 0.134, brand)
        for v in [-0.62, 0.62]:
            post(u + v, y - 0.642, base + 1.05, 0.018, 0.711, "al")
            box(u + v, y - 0.649, base + 1.66, 0.35, 0.038, 0.242, "chalk")
            box(u + v, y - 0.625, base + 1.822, 0.306, 0.01, 0.053, "cherry")
            box(u + v, y - 0.625, base + 1.738, 0.189, 0.012, 0.028, "brown")
        box(x + j * 3.24, -19.752, 8.186, 2.63, 0.023, 0.767, brand)
        for k in range(9):
            v = x + j * 3.24 + (k - 4) * 0.274
            for r, y0, material in [
                (0.156, -19.724, "iv"),
                (0.103, -19.718, brand),
                (0.041, -19.711, "iv"),
            ]:
                face(
                    [(v - r, y0, 8.53), (v, y0, 8.53 + r), (v + r, y0, 8.53), (v, y0, 8.53 - r)],
                    material,
                )
        box(x + j * 4.63, -23.93, 5.09, 0.18, 7.68, 3.84, "render")
    box(x, -21.38, 8.674, 9.16, 3.33, 0.106, "render")
    box(x, -19.886, 8.091, 8.99, 0.127, 0.066, "lamp")
    for v in [-2.41, 0, 2.41]:
        box(x + v, -24.88, 9.224, 1.9, 0.246, 0.082, "led")
        box(x + v, -19.29, 9.179, 2.18, 0.198, 0.142, "iv")
        for t in [-0.849, 0, 0.849]:
            post(x + v + t, -19.31, 9.071, 0.072, 0.113, "iron")
            post(x + v + t, -19.31, 9.057, 0.066, 0.016, "lamp")
    area(x, -20.02, 8.46, 7.4, 2.9, 249, (1, 0.94, 0.83))
    area(x, -25.8, 8.48, 6.26, 2.5, 185)
    txt("M I Y A K O", x, -27.517, 7.964, 0.39, brand, pi, 3.855)

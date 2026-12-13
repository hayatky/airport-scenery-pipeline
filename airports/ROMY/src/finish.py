# Add surface grain at several physical scales. Noise coordinates are expressed in metres.
for key, m in palette.items():
    if (
        key
        not in (
            "shell",
            "render",
            "iv",
            "cement",
            "paving",
            "road",
            "drive",
            "strip",
            "verge",
            "mown",
            "bitumen",
            "rubber",
            "pale asphalt",
            "ridge",
            "peach",
            "clay",
            "terracotta",
            "pebble",
            "turf",
            "coral",
            "metal",
            "al",
            "tin",
            "wood",
            "oak",
            "enamel",
            "tile",
            "floor",
            "stone",
            "kerb",
            "runway paint",
            "mark",
            "tarmac",
            "marl",
            "bark",
            "lichen",
            "navy",
            "smoke",
            "glass",
            "standing seam",
            "coal",
        )
        and not key.startswith(("concrete", "cane"))
        and key not in ("woodland", "grassland", "farmtrack", "paddy", "asphalt2", "weathered")
    ):
        continue
    T = m.node_tree
    B = T.nodes["Principled BSDF"]
    link = T.links.new

    def input_node(t, x, y):
        a = T.nodes.new("ShaderNode" + t)
        a.location = (x, y)
        return a

    def input_value(sock, value):
        if hasattr(value, "node"):
            link(value, sock)
        else:
            sock.default_value = value

    def blend(a, b, k, y):
        c = input_node("MixRGB", -237, y)
        c.blend_type = "MULTIPLY"
        input_value(c.inputs[0], k)
        input_value(c.inputs[1], a)
        input_value(c.inputs[2], b)
        return c.outputs[0]

    surface = B.inputs["Base Color"]
    base = surface.links[0].from_socket if surface.is_linked else tuple(surface.default_value)
    p = input_node("NewGeometry", -1440, -632).outputs["Position"]

    def noise(position, scale, y, detail):
        a = input_node("TexNoise", -886, y)
        link(position, a.inputs[0])
        a.inputs["Scale"].default_value = scale
        a.inputs["Detail"].default_value = detail
        return a.outputs[0]

    def scale_position(pos, sc, y):
        t = input_node("VectorMath", -1173, y)
        t.operation = "MULTIPLY"
        link(pos, t.inputs[0])
        t.inputs[1].default_value = sc
        return t.outputs[0]

    def ramp(tex, shade1, shade2, y):
        r = input_node("ValToRGB", -573, y)
        link(tex, r.inputs[0])
        for j, v in enumerate([shade1, shade2]):
            e = r.color_ramp.elements[j]
            e.position = 0.29 + j * 0.42
            e.color = (v, v, v, 1)
        return r.outputs[0]

    def bump(tex, strength, dist):
        h = input_node("Bump", -241, -1106)
        h.inputs["Strength"].default_value = strength
        h.inputs["Distance"].default_value = dist
        if B.inputs["Normal"].is_linked:
            link(B.inputs["Normal"].links[0].from_socket, h.inputs["Normal"])
        link(tex, h.inputs["Height"])
        link(h.outputs[0], B.inputs["Normal"])

    fine = noise(p, 57, -926, 3)
    if key in ["glass", "smoke", "navy"]:
        n = noise(p, 0.58, -1464, 2)
        bump(n, 0.12, 0.013)
        link(ramp(n, 0.092, 0.206, -1354), B.inputs["Roughness"])
        continue
    if key.startswith("cane") or key in [
        "woodland",
        "grassland",
        "farmtrack",
        "paddy",
        "asphalt2",
        "weathered",
    ]:
        value = noise(p, 1.941, -1327, 4)
        tint = noise(p, 0.066, -1522, 5)
        base = blend(base, ramp(value, 0.41, 1.34, -1344), 0.62, -1311)
        base = blend(base, ramp(tint, 0.63, 1.19, -1514), 0.56, -1615)
        bump(value, 0.496, 0.126)
    elif key in ["verge", "strip", "mown", "turf"]:
        field = noise(scale_position(p, (0.16, 0.65, 1), -623), 0.34, -616, 5)
        base = blend(base, ramp(field, 0.57, 1.21, -568), 0.56, -686)
        base = blend(base, ramp(noise(p, 12, -1367, 5), 0.24, 1.42, -1367), 0.69, -1012)
        bump(fine, 0.63, 0.038)
    elif key in [
        "road",
        "drive",
        "bitumen",
        "pale asphalt",
        "mark",
        "runway paint",
        "rubber",
    ] or key.startswith("concrete"):
        spec = noise(scale_position(p, (0.21, 1.78, 0.14), -661), 2.61, -646, 4)
        base = blend(base, ramp(spec, 0.71, 1.18, -578), 0.54, -698)
        base = blend(base, ramp(fine, 0.29, 1.37, -849), 0.44, -867)
        link(ramp(fine, 0.52, 0.94, -1210), B.inputs["Roughness"])
        bump(fine, 0.44, 0.009)
    elif key in ["metal", "al", "tin", "standing seam"]:
        link(ramp(fine, 0.296, 0.48, -1147), B.inputs["Roughness"])
        bump(fine, 0.13, 0.0022)
    else:
        stain = noise(scale_position(p, (1.2, 1.2, 0.072), -659), 3.6, -641, 3)
        amt = 0.26 if key in ["shell", "render", "iv", "enamel", "al", "floor", "tile"] else 0.52
        base = blend(base, ramp(stain, 0.61, 1.14, -684), amt, -656)
        base = blend(base, ramp(fine, 0.47, 1.25, -927), amt * 0.55, -861)
        bump(fine, 0.32 if key not in ["floor", "tile"] else 0.08, 0.005)
    if key in ["bitumen", "runway paint", "rubber", "mark"]:
        # Transverse grooves within the central 30 m. Attenuate subpixel relief.
        xyz = input_node("SeparateXYZ", -1160, -2020)
        link(p, xyz.inputs[0])

        def calc(op, x, y=None):
            n = input_node("Math", -902, -2010)
            n.operation = op
            input_value(n.inputs[0], x)
            if y != None:
                input_value(n.inputs[1], y)
            return n.outputs[0]

        xx, yy = xyz.outputs[0], xyz.outputs[1]
        mask = calc(
            "MULTIPLY",
            calc("LESS_THAN", calc("ABSOLUTE", xx), 1000),
            calc("LESS_THAN", calc("ABSOLUTE", yy), 15),
        )
        camera = input_node("CameraData", -1570, -1974)
        fading = calc(
            "MAXIMUM",
            0,
            calc("SUBTRACT", 1, calc("MULTIPLY", camera.outputs["View Distance"], 0.026)),
        )
        grooves = calc("FRACT", calc("MULTIPLY", xx, 26.24))
        band = calc("LESS_THAN", grooves, 0.162)
        cuts = calc("MULTIPLY", calc("MULTIPLY", mask, band), fading)
        base = blend(base, (0.714, 0.714, 0.714, 1), cuts, -1832)
        bump(calc("SUBTRACT", 1, cuts), 0.32, 0.003)
        # Spread math nodes to leave the graph legible for editing.
        for idx, node in enumerate(
            [n for n in T.nodes if n.type == "MATH" and n.location.y < -2001]
        ):
            node.location = (-1343 + 189 * (idx % 6), -2180 - 221 * (idx // 6))
    input_value(surface, base)

import bpy, sys, os, random, glob, time
from pathlib import Path
from math import *
from mathutils import Vector, Matrix
from random import uniform as U, choice as pick

D = bpy.data
S = bpy.context.scene
V = Vector
pi2 = pi * 2


def rgb(h):
    return tuple(((int(h[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)) + (1,)


palette = {}


def mat(key, col, rough=0.65, metal=0, scale=0, relief=0, light=0, clear=0):
    m = D.materials.new(key)
    m.diffuse_color = rgb(col)
    m.use_nodes = True
    tree = m.node_tree
    n = tree.nodes
    link = tree.links.new
    b = n.get("Principled BSDF")
    p = b.inputs
    p["Base Color"].default_value = rgb(col)
    p["Roughness"].default_value = rough
    p["Metallic"].default_value = metal

    def node(t, x, y):
        a = n.new("ShaderNode" + t)
        a.location = (x, y)
        return a

    if scale:
        geo = node("NewGeometry", -1050, 0)
        tex = node("TexNoise", -800, 240)
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 6
        link(geo.outputs["Position"], tex.inputs[0])
        r = node("ValToRGB", -530, 230)
        for i, k in enumerate(
            (
                (0.91, 1.055)
                if key in ("shell", "render", "floor", "paving", "iv", "cement", "enamel")
                else (
                    (0.73, 1.17)
                    if key.startswith(
                        ("concrete", "pale asphalt", "bitumen", "verge", "strip", "mown")
                    )
                    else (0.47, 1.32)
                )
            )
        ):
            e = r.color_ramp.elements[i]
            e.position = (0.25, 0.75)[i]
            e.color = tuple(c * k for c in rgb(col)[:3]) + (1,)
        link(tex.outputs[0], r.inputs[0])
        link(r.outputs[0], p["Base Color"])
        if relief:
            t = node("TexNoise", -750, -130)
            t.inputs["Scale"].default_value = max(6, scale * 9)
            link(geo.outputs["Position"], t.inputs[0])
            h = node("Bump", -400, -100)
            h.inputs["Strength"].default_value = 0.24
            h.inputs["Distance"].default_value = relief
            link(t.outputs[0], h.inputs["Height"])
            link(h.outputs[0], p["Normal"])
    if light:
        p["Emission Color"].default_value = rgb(col)
        p["Emission Strength"].default_value = light
    if clear:
        tr = node("BsdfTransparent", 60, -540)
        tr.inputs[0].default_value = (0.84, 0.93, 0.95, 1)
        mix = node("MixShader", 350, 0)
        mix.inputs[0].default_value = clear
        link(b.outputs[0], mix.inputs[1])
        link(tr.outputs[0], mix.inputs[2])
        out = n.get("Material Output")
        out.location = (600, 0)
        link(mix.outputs[0], out.inputs[0])
    palette[key] = m


for s in "iv:EBDDC4 chalk:FAF7EB stone:BCB4A1 slate:525D60 iron:30393B coal:182129 ink:0F1620 cherry:B63736 orange:ED7940 blue:17579D cyan:139DAE olive:707938 leaf:326335 lime:8DAD52 sea:39877E teal:176168 gold:E7AD49 sand:D2A679 marl:908879 brown:754734 clay:A85B45 faded:D99171 wine:732D29 pink:BF4767".split():
    mat(*s.split(":"))
for a in [
    ("shell", "ECDBBE", 0.71, 0, 1.5, 0.008),
    ("render", "F2EEE0", 0.69, 0, 2, 0.006),
    ("cement", "A6A195", 0.78, 0, 0.42, 0.012),
    ("paving", "B7ADA0", 0.66, 0, 0.4, 0.011),
    ("coral", "D7C3A3", 0.72, 0, 2, 0.024),
    ("terracotta", "C77357", 0.64, 0, 1.1, 0.012),
    ("peach", "D89679", 0.67, 0, 1.6, 0.009),
    ("ridge", "F6DFC1", 0.62, 0, 3, 0.008),
    ("metal", "B8C0BC", 0.3, 0.68),
    ("al", "E0E0DB", 0.36, 0.47),
    ("tin", "88969B", 0.41, 0.52),
    ("glass", "477980", 0.13, 0.52, 0, 0, 0, 0.68),
    ("smoke", "254557", 0.18, 0.48, 0, 0, 0, 0.24),
    ("navy", "1B3242", 0.18, 0.41),
    ("floor", "B7AD9E", 0.28, 0, 1.2, 0.003),
    ("wood", "A56940", 0.45, 0, 3, 0.005),
    ("oak", "DFAD75", 0.4, 0, 3, 0.005),
    ("lamp", "FFF0D3", 0.4, 0, 0, 0, 7),
    ("led", "EDF5FF", 0.3, 0, 0, 0, 3),
    ("stop", "FF3324", 0.35, 0, 0, 0, 4),
    ("go", "2DFBA2", 0.3, 0, 0, 0, 4),
    ("taxi", "3884FF", 0.33, 0, 0, 0, 5),
    ("sun", "FFE28B", 0.42, 0, 0, 0, 5),
]:
    mat(*a)
offset = V((0, 0, 0))
C = None
verts = []
faces = []
ids = []
slots = {}


def flush():
    global verts, faces, ids, slots
    if not faces:
        return
    mesh = D.meshes.new(label)
    mesh.from_pydata(verts, [], faces)
    for key in slots:
        mesh.materials.append(palette[key])
    mesh.polygons.foreach_set("material_index", ids)
    mesh.update()
    ob = D.objects.new(label, mesh)
    C.objects.link(ob)
    ob.location = offset
    if bevel:
        mod = ob.modifiers.new("Edge highlights", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.use_clamp_overlap = False
        mod.harden_normals = True
    verts = []
    faces = []
    ids = []
    slots = {}


def part(name, b=0):
    global label, bevel
    flush()
    label = name
    bevel = b


def group(name, x=-148, y=-405, z=0):
    global C, offset
    flush()
    C = D.collections.new(name)
    S.collection.children.link(C)
    offset = V((x, y, z))
    part(name)
    print("Building", name, flush=True)


def solid(points, polys, m):
    start = len(verts)
    verts.extend(points)
    i = slots.setdefault(m, len(slots))
    faces.extend(tuple(start + k for k in f) for f in polys)
    ids.extend([i] * len(polys))


def face(points, m):
    solid(points, [range(len(points))], m)


def hull(a, b, m):
    n = len(a)
    solid(
        a + b,
        [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)],
        m,
    )


def pad(points, z, h, m):
    hull([(x, y, z) for x, y in points], [(x, y, z + h) for x, y in points], m)


def box(x, y, z, w, d, h, m="iv", a=0):
    s = sin(a)
    c = cos(a)
    u = w * 0.5
    v = d * 0.5
    pad(
        [(x + i * c - j * s, y + i * s + j * c) for i, j in ((-u, -v), (u, -v), (u, v), (-u, v))],
        z,
        h,
        m,
    )


def span(A, B, w, h, m, roll=0):
    a = V(A)
    b = V(B)
    f = (b - a).normalized()
    r = V((-f.y, f.x, 0)).normalized() if abs(f.z) < 0.999999 else V((1, 0, 0))
    t = f.cross(r)
    u = (r * cos(roll) + t * sin(roll)) * w * 0.5
    v = (t * cos(roll) - r * sin(roll)) * h * 0.5
    hull(*[[o - u - v, o + u - v, o + u + v, o - u + v] for o in (a, b)], m)


def rod(A, B, r, m, n=8, r2=None):
    a = V(A)
    b = V(B)
    f = (b - a).normalized()
    u = V((-f.y, f.x, 0)).normalized() if abs(f.z) < 0.999999 else V((1, 0, 0))
    v = f.cross(u)
    ring = [u * cos(pi2 * i / n) + v * sin(pi2 * i / n) for i in range(n)]
    hull([a + r * k for k in ring], [b + (r if r2 == None else r2) * k for k in ring], m)


def post(x, y, z, r, h, m, n=12, top=None):
    rod((x, y, z), (x, y, z + h), r, m, n, top)


def oval(x, y, z, rx, ry, rz, m, n=10, k=6, jit=0):
    pts = []
    for j in range(1, k):
        b = pi * (j / k - 0.5)
        for i in range(n):
            a = pi2 * (i + 0.35 * (j % 2)) / n
            q = 1 + U(-jit, jit) if jit else 1
            pts.append(
                (x + q * rx * cos(a) * cos(b), y + q * ry * sin(a) * cos(b), z + q * rz * sin(b))
            )
    l = len(pts)
    pts.extend([(x, y, z - rz), (x, y, z + rz)])
    fs = [
        (i, (i // n) * n + (i + 1) % n, ((i // n) + 1) * n + (i + 1) % n, i + n)
        for i in range(l - n)
    ]
    fs.extend((l, (i + 1) % n, i) for i in range(n))
    fs.extend((l + 1, l - n + i, l - n + (i + 1) % n) for i in range(n))
    solid(pts, fs, m)


def rail(a, b, h=1.1, step=1.4, m="metal", bars=3):
    a = V(a)
    b = V(b)
    n = ceil((b - a).length / step)
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        post(*p, 0.036, h, m, 8)
    for i in range(bars):
        t = V((0, 0, h - (h - 0.18) * i / max(1, bars - 1)))
        rod(a + t, b + t, 0.041 if i == 0 else 0.018, m)


font = bpy.data.fonts.load(glob.glob("/System/Library/Fonts/* W6.ttc")[0])


def txt(s, x, y, z, size, m="chalk", a=0, width=None, flat=False, thick=0.008):
    cu = D.curves.new(s, "FONT")
    cu.body = s
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.font = font
    cu.size = size
    cu.extrude = thick
    cu.resolution_u = 4
    ob = D.objects.new(s, cu)
    C.objects.link(ob)
    ob.location = offset + V((x, y, z))
    ob.rotation_euler = (0 if flat else pi / 2, 0, a)
    cu.materials.append(palette[m])
    if width:
        ob["fit"] = width


def finish_text():
    flush()
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in list(S.objects):
        if ob.type != "FONT":
            continue
        w = ob.dimensions.x
        if w and "fit" in ob:
            ob.scale.x = ob["fit"] / w
        mesh = D.meshes.new_from_object(ob.evaluated_get(deps))
        new = D.objects.new(ob.name + " • type", mesh)
        ob.users_collection[0].objects.link(new)
        new.location = ob.location
        new.rotation_euler = ob.rotation_euler
        new.scale = ob.scale
        D.objects.remove(ob, do_unlink=True)
    for cu in list(D.curves):
        if not cu.users:
            D.curves.remove(cu)
    D.fonts.remove(font)


def area(x, y, z, w, d, power, color=(1, 0.865, 0.69), normal=(0, 0, -1)):
    l = D.lights.new("Softbox", "AREA")
    l.shape = "RECTANGLE"
    l.size = w
    l.size_y = d
    l.energy = power
    l.color = color
    ob = D.objects.new("Luminaire", l)
    C.objects.link(ob)
    ob.location = offset + V((x, y, z))
    ob.rotation_euler = V(normal).to_track_quat("-Z", "Y").to_euler()


def seq(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


def arc(x, y, r, a, b, n=24):
    return [(x + r * cos(radians(t)), y + r * sin(radians(t))) for t in seq(a, b, n)]


def ribbon(pts, w, z, m):
    vs = [V((x, y, z)) for x, y in pts]
    pairs = []
    for i, p in enumerate(vs):
        f = (vs[min(i + 1, len(vs) - 1)] - vs[max(i - 1, 0)]).normalized()
        u = V((-f.y, f.x, 0)) * w * 0.5
        pairs.append((p - u, p + u))
    for (a, b), (c, d) in zip(pairs, pairs[1:]):
        face([a, c, d, b], m)


# Repeat detailed, editable geometry with linked data, without external assets
def prototype(name, fn):
    flush()
    part(name)
    fn()
    flush()
    ob = C.objects[-1]
    mesh = ob.data
    D.objects.remove(ob, do_unlink=True)
    return mesh


def place(mesh, x, y, z, a=0, scale=1):
    ob = D.objects.new(mesh.name, mesh)
    C.objects.link(ob)
    ob.location = offset + V((x, y, z))
    ob.rotation_euler.z = a
    ob.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return ob


mat("display", "E8F6FF", 0.34, 0, 0, 0, 1.1)
mat("amber", "FFC358", 0.38, 0, 0, 0, 1.15)

# Runway chainage in metres from the south-west threshold. Altitudes in MSL.
profile = [
    (-1000, 37.9),
    (-785, 36.4),
    (-540, 38.4),
    (-480, 38.8),
    (-220, 40.9),
    (260, 45),
    (520, 45.6),
    (740, 45.6),
    (1000, 45.7),
]


def grade(x):
    for (a, h), (b, k) in zip(profile, profile[1:]):
        if x <= b:
            return h + (k - h) * max(0, (x - a) / (b - a)) - 42.8
    return 2.9


def ground(x, y):
    u = max(0, min(1, (-y - 22.5) / 230))
    return grade(x) * (1 - u)


def land(x, y):
    r = max(abs(x) - 1090, y - 281, -y - 622, 0)
    return (
        ground(x, y)
        - 0.14
        + min(1, r / 500)
        * (
            5.7 * sin(x * 0.007 - y * 0.004)
            + 2.8 * sin(y * 0.011)
            + 3.4 * cos(x * 0.004 + y * 0.008)
            - 0.0018 * r
        )
        - max(0, min(45, (r - 1700) * 0.044))
    )


def drape(points, m, z=0):
    face([(x, y, land(x, y) + z) for x, y in points], m)


def drapeline(pts, w, m, z=0.05):
    v = len(verts)
    ribbon(pts, w, 0, m)
    for i in range(v, len(verts)):
        x, y, _ = verts[i]
        verts[i] = (x, y, land(x, y) + z)


def interp(path, step=8):
    result = []
    for a, b in zip(path, path[1:]):
        a, b = V(a), V(b)
        n = max(1, ceil((a - b).length / step))
        result.extend([a.lerp(b, i / n) for i in range(n)])
    return result + [V(path[-1])]

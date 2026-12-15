"""Generate shared material trims outside Blender with uv run --with numpy."""

# RGB, roughness, metallic
FINISHES = {
    "wall": ((206, 203, 191), 163, 0),
    "metal": ((137, 149, 153), 104, 210),
    "stone": ((145, 137, 123), 202, 0),
    "tile": ((195, 188, 177), 136, 0),
    "wood": ((161, 111, 70), 147, 0),
    "louver": ((94, 103, 105), 118, 145),
    "glass": ((74, 116, 133), 49, 0),
    "paint": ((226, 220, 206), 151, 0),
    "band": ((64, 101, 113), 129, 0),
    "lamp": ((240, 226, 201), 80, 0),
    "roof": ((116, 132, 139), 132, 155),
    "concrete": ((164, 161, 155), 210, 0),
}


def generate(folder, prefix, atlas, *, seed=71, finishes=None):
    """Paint the complete padded cells. AO is local recess shading only."""
    import numpy as np
    from PIL import Image

    folder.mkdir(exist_ok=True, parents=True)
    rng = np.random.default_rng(seed)
    maps = {
        k: Image.new(mode, (atlas.size, atlas.size), value)
        for k, mode, value in [
            ("BaseColor", "RGBA", (125, 125, 125, 255)),
            ("Normal", "RGB", (128, 128, 255)),
            ("Roughness", "L", 170),
            ("Metallic", "L", 0),
            ("AO", "L", 255),
            ("Emissive", "RGB", 0),
        ]
    }

    def pixels(a):
        return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))

    for key, (left, top, right, bottom) in atlas.cells.items():
        kind = (finishes or {}).get(key, key)
        color, rough, metal = FINISHES[kind]
        h, w = bottom - top, right - left
        y, x = np.mgrid[:h, :w].astype("float32")

        def noise(scale, w=w, h=h):
            coarse = rng.normal(size=(max(2, h // scale), max(2, w // scale))).astype(
                "float32"
            )
            return np.asarray(
                Image.fromarray(coarse).resize((w, h), Image.Resampling.BICUBIC)
            )

        def seam(axis, period, width):
            return np.maximum(
                0, 1 - abs((axis + period / 2) % period - period / 2) / width
            )

        fine, grain, cloud = noise(1), noise(5), noise(56)
        relief = 0.018 * fine + 0.025 * grain
        tone = fine * 1.5 + grain * 1.8 + cloud * 3
        joint = np.zeros_like(x)
        alpha = np.full_like(x, 255)
        emission = np.zeros((h, w, 3), dtype="float32")
        if kind in {"wall", "metal", "roof", "tile", "stone", "concrete"}:
            dx, dy = {
                "roof": (32, 256),
                "tile": (50, 50),
                "stone": (86, 44),
                "concrete": (245, 126),
            }.get(kind, (142, 88))
            shift = (y // dy % 2) * dx / 2 if kind == "stone" else 0
            joint = np.maximum(seam(x + shift, dx, 2.2), seam(y, dy, 2.2))
            tone += rng.normal(0, 4, (h // dy + 1, w // dx + 2))[
                (y // dy).astype(int), ((x + shift) // dx).astype(int)
            ]
            if kind in {"metal", "roof"}:
                tone += 4 * noise(13) + np.sin(y * 2.1) * 1.6
                relief += (
                    0.32 * np.cos(x * (6.283185 / dx)) ** 8
                    if kind == "roof"
                    else 0.012 * np.sin(y)
                )
            if kind in {"stone", "concrete"}:
                tone += fine * 6 + grain * 4 - 26 * (fine > 1.87)
                relief += 0.075 * fine + 0.052 * grain
        elif kind == "wood":
            rings = np.sin(0.61 * y + 0.9 * cloud + 1.3 * np.sin(x / 95) + 0.17 * grain)
            tone += 9 * rings + 4 * np.sin(y * 2.7 + cloud)
            relief += 0.044 * rings
            joint = seam(y, 57, 2)
        elif kind == "louver":
            phase = (y % 19) / 19
            joint = seam(y, 19, 3)
            tone += 42 * (phase - 0.5)
            relief += phase * 1.6
        elif kind == "glass":
            frame = np.maximum(seam(x, 110, 5), seam(y, 148, 5))
            joint = seam(x + 5, 110, 2)
            alpha = np.where(frame > 0.1, 255, 88)
            tone += frame * 45 + 12 * (0.5 - y / h)
            relief = 0.8 * frame
            emission[:] = (12, 17, 19)
            emission[frame > 0.1] = 0
        elif kind == "lamp":
            emission[:] = np.array([240, 203, 155]) * (0.93 + 0.04 * cloud[..., None])
        relief -= joint * 0.64
        tone -= joint * 35
        gy, gx = np.gradient(relief)
        normal = np.stack((-gx, gy, np.ones_like(x)), axis=-1)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        rgb = tone[..., None] + color
        for role, array in {
            "BaseColor": np.dstack((rgb, alpha)),
            "Normal": 127.5 + 127.5 * normal,
            "AO": 255 - 62 * joint,
            "Roughness": rough + grain * 4 + cloud * 6 + joint * 29,
            "Metallic": metal * (1 - 0.34 * joint),
            "Emissive": emission,
        }.items():
            maps[role].paste(pixels(array), (left, top))
    for role, image in maps.items():
        image.save(folder / f"{prefix}_{role}.png")


def material(folder, prefix, asset, role):
    import bpy

    mat = bpy.data.materials.new(f"M_{asset}_{role}")
    if mat.node_tree is None:
        mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    uv = tree.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    uv.location = (-1150, 0)
    for i, (name, slot) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Roughness", "Roughness"),
            ("Metallic", "Metallic"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.location = (-850, 460 - 340 * i)
        tex.image = bpy.data.images.load(
            str(folder / f"{prefix}_{name}.png"), check_existing=True
        )
        tree.links.new(uv.outputs[0], tex.inputs[0])
        if name not in ("BaseColor", "Emissive"):
            tex.image.colorspace_settings.name = "Non-Color"
        output = tex.outputs["Color"]
        if name == "Normal":
            normal = tree.nodes.new("ShaderNodeNormalMap")
            normal.location = (-500, -560)
            tree.links.new(output, normal.inputs["Color"])
            output = normal.outputs["Normal"]
        if name == "BaseColor" and role == "Glass":
            tree.links.new(tex.outputs["Alpha"], shader.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
        tree.links.new(output, shader.inputs[slot])
    shader.inputs["Emission Strength"].default_value = 1
    return mat


def bake_relief(high, receiver, image, *, distance=0.25, margin=4):
    """Bake tangent +Y normals onto a dedicated, uniquely unwrapped low mesh.

    Use in a scratch scene. Supply a Non-Color image and one receiver material.
    The caller saves/composites the image into its reserved atlas rectangle.
    """
    import bpy

    scene = bpy.context.scene
    if (
        len(receiver.data.materials) != 1
        or not receiver.data.uv_layers.active
        or not high
    ):
        raise ValueError("Need source meshes and one UV-mapped receiver")
    tree = receiver.active_material.node_tree
    active = tree.nodes.active
    engine = scene.render.engine
    previous = bpy.context.view_layer.objects.active
    selected = list(bpy.context.selected_objects)
    target = tree.nodes.new("ShaderNodeTexImage")
    try:
        image.colorspace_settings.name = "Non-Color"
        target.image = image
        tree.nodes.active = target
        scene.render.engine = "CYCLES"
        bpy.ops.object.select_all(action="DESELECT")
        for obj in [*high, receiver]:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = receiver
        result = bpy.ops.object.bake(
            type="NORMAL",
            normal_space="TANGENT",
            normal_g="POS_Y",
            use_selected_to_active=True,
            cage_extrusion=distance,
            max_ray_distance=2 * distance,
            margin=margin,
            use_clear=True,
        )
        if result != {"FINISHED"}:
            raise RuntimeError(result)
    finally:
        tree.nodes.remove(target)
        tree.nodes.active = active
        scene.render.engine = engine
        bpy.ops.object.select_all(action="DESELECT")
        for obj in selected:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = previous

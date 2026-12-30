"""Optional MSFS appearance changes after building all four collections."""

import bpy


def apply_lods(profile):
    if profile not in ("ms-next", "ms-fitted"):
        raise ValueError(profile)

    def original(group):
        return bpy.data.objects[f"RJSM_Terminal_{group}_LOD1"]

    for group in ["DeckStair", "Lightbox", "BayDoors"]:
        base = original(group)
        obj = base.copy()
        obj.data = base.data.copy()
        obj.name = obj.data.name = base.name.replace("LOD1", "LOD2")
        bpy.data.collections["30_LOD2"].objects.link(obj)
        if group == "BayDoors":
            shutter = original("Shutter")
            assert len(obj.data.vertices) == 24 and len(shutter.data.vertices) == 312
            for k, v in enumerate(obj.data.vertices):
                cloud = [
                    p.co + shutter.location - obj.location
                    for p in shutter.data.vertices[k // 8 * 104 : (k // 8 + 1) * 104]
                ]
                for j in range(3):
                    bounds = [p[j] for p in cloud]
                    v.co[j] = (min if cloud[k % 8][j] == min(bounds[:8]) else max)(
                        bounds
                    )
            for i, uv in enumerate(obj.data.uv_layers.active.data):
                uv.uv = shutter.data.uv_layers.active.data[i % 24].uv
            obj.data.update()

    def distant(group):
        return bpy.data.objects[
            f"RJSM_Terminal_{group}_LOD3"
        ].data.uv_layers.active.data

    for target in ["DoorBand", "South"]:
        for dst, source in zip(distant(target), distant("WestLighting"), strict=True):
            dst.uv = source.uv

    if profile == "ms-fitted":
        # Meet the foundation above the plinth, canopy underside and roof returns.
        for group in ("BayDoors", "Lightbox", "DeckStair"):
            obj = bpy.data.objects[f"RJSM_Terminal_{group}_LOD2"]
            for vertex in obj.data.vertices:
                p = vertex.co + obj.location
                if group == "BayDoors":
                    if p.y < 15.2:
                        p.y = 15.0
                    p.z = max(p.z, 0.205)
                elif group == "Lightbox":
                    p.z += 0.183
                else:
                    p.x = max(p.x, -24.625)
                    p.y = max(p.y, -3.8)
                    p.z = max(p.z, 8.19)
                vertex.co = p - obj.location
            obj.data.update()
    bpy.context.view_layer.update()

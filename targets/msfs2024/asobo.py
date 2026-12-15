"""Initialize the Asobo extension after loading the source Blender scene."""


def enable_asobo():
    import bpy

    module = "io_scene_gltf2_msfs_2024"
    if module not in bpy.context.preferences.addons:
        result = bpy.ops.preferences.addon_enable(module=module)
        if result != {"FINISHED"}:
            raise RuntimeError(f"Cannot enable {module}: {result}")

    from io_scene_gltf2_msfs_2024.io.exp.msfs_export import Export
    from io_scene_gltf2_msfs_2024.io.exp.textureLib.msfs_texturelib import (
        export_texturelib_with_gltf,
    )

    presets = bpy.context.scene.msfs_multi_exporter_settings_presets
    settings = presets[0] if len(presets) else presets.add()
    settings.enable_msfs_extension = True
    Export.msfs_export_settings = settings
    return export_texturelib_with_gltf

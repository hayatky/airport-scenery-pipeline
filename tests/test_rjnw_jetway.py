import struct

import pytest

from airports.RJNW.scenery.jetway.export_msfs_movable import (
    ACTIONS,
    BONES,
    check_rig_export,
)


def test_wheel_orientation_binary_keys(tmp_path):
    nodes = [{"name": name} for name in BONES]
    by_name = {n["name"]: n for n in nodes}
    by_name["Wheels_Elevation"]["translation"] = [0, -3, 0]
    by_name["Wheels_Ground"]["translation"] = [0, -1, 0]
    target = {"node": list(BONES).index("Orientation"), "path": "rotation"}
    steering = {
        "name": "Wheel_Orientation",
        "channels": [{"target": target, "sampler": 0}],
        "samplers": [{"output": 0}],
    }
    doc = {
        "nodes": [*nodes, {"name": "Bogie", "skin": 0}],
        "skins": [{"joints": list(range(len(nodes)))}],
        "animations": [
            steering,
            *({"name": n} for n in ACTIONS if n != steering["name"]),
        ],
        "buffers": [{"uri": "rig.bin"}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 8, "byteLength": 100, "byteStride": 20}
        ],
        "accessors": [
            {
                "bufferView": 0,
                "byteOffset": 4,
                "componentType": 5126,
                "type": "VEC4",
                "count": 5,
            }
        ],
    }
    binary = tmp_path / "rig.bin"
    data = bytearray(108)
    for i, y in enumerate((-0.7, -0.38, 0, 0.38, 0.7)):
        struct.pack_into("<4f", data, 12 + 20 * i, 0, y, 0, (1 - y * y) ** 0.5)
    binary.write_bytes(data)
    assert check_rig_export(doc, tmp_path)[2] == (0, 0, 0, 1)
    for key, rotation in (
        (0, (0.479426, 0, 0, 0.877583)),
        (4, (0, 0, 0.1, 0.995)),
        (2, (0, 0.1, 0, 0.995)),
        (2, (0, 0, 0, -1)),
    ):
        bad = data.copy()
        struct.pack_into("<4f", bad, 12 + 20 * key, *rotation)
        binary.write_bytes(bad)
        with pytest.raises(ValueError, match="Wheel_Orientation"):
            check_rig_export(doc, tmp_path)

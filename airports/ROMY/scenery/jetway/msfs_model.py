# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender entry point for one Miyako SimObject, with its fixed pier."""

import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from airports.RJNW.scenery.jetway import export_msfs_movable as exporter
from airports.RJNW.scenery.jetway.build import cabin
from airports.ROMY.scenery.jetway.geometry import Parts, build
from airports.ROMY.scenery.jetway.msfs_bounds import PANELS, check_panels
from airports.ROMY.scenery.jetway.msfs_layout import BRIDGES, DEPLOY_DEG
from airports.ROMY.scenery.jetway.xp_model import chassis, structure


class CabPart(Parts):
    """Map Noto's hood and cab to Miyako's existing trim sheet."""

    def solid(self, points, faces):
        trim = {
            "paint": "wall",
            "metal": "frame",
            "wood": "rubber",
            "tile": "band",
            "stone": "red",
        }
        super().solid(points, [(f, trim.get(k, k)) for f, k in faces])

    def loft(self, rings, key):
        # Orient each folded panel around its own centre, joining coincident
        # rings without internal caps. The whole hood is not convex.
        count = len(rings)
        for i, (a, b) in enumerate(itertools.pairwise(rings)):
            faces = [((j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4), key) for j in range(4)]
            if i == 0:
                faces.append(((0, 1, 2, 3), key))
            if i == count - 2:
                faces.append(((4, 5, 6, 7), key))
            start = len(self.points)
            self.solid(a + b, faces)
            if i:
                del self.points[start : start + 4]
                self.faces[-len(faces) :] = [
                    tuple(v - 4 for v in face) for face in self.faces[-len(faces) :]
                ]


# The apron camera sees the open aircraft door inside the canopy. Keep the
# bumper at Contact and surround the threshold with a rigid rubber throat
# even when the simulator is still blending the six hood channels.
# The open 737 MAX 8 L1 projects through the nose-side folds. Offset
# the entire forward jamb along the fuselage, leaving Contact and IK intact.
NOSE_EXTENSION = 0.43
RIM = ((4.0, 13.09), (4.65, 13.08), (5.28, 13.19), (5.78, 13.43), (6.26, 13.86))


def canopy(parts, lod):
    shell = parts["CabShell"]
    del parts["Hood"]
    if lod == 3:
        parts["Hood"].box(0, 12.68, 4, 2.49, 0.84, 2.53, "rubber")
        return
    # Extend the forward edge of the sill, bumper and jamb only. The
    # circular cab and its side windows keep their original dimensions.
    for v in shell.points:
        if 12.23 < v.y < 12.97 and abs(abs(v.x) - 1.225) < 1e-5 and abs(v.z - 4) < 1e-5:
            v.z += 0.004
        sill = v.y > 12.23 and abs(v.x + 1.225) < 1e-5
        bumper = v.y > 12.91 and abs(v.x + 1.275) < 1e-5
        jamb = 12.12 < v.y < 12.34 and abs(v.x + 1.415) < 1e-5
        if jamb:
            v.x = -1.415 - max(0, NOSE_EXTENSION - 0.14)
        elif sill or bumper:
            v.x -= NOSE_EXTENSION
    for x in (-1.16 - NOSE_EXTENSION, 1.16):
        shell.box(x, 12.41, 4, 0.17, 0.39, 2.36, "rubber")
    shell.box(
        -NOSE_EXTENSION / 2, 12.41, 6.27, 2.51 + NOSE_EXTENSION, 0.40, 0.18, "rubber"
    )
    folds = (10, 6, 3)[lod]
    # Overlap the lower and upper leaves around the bend axis. The rear
    # slides inside the fixed throat rather than pulling away under rotation.
    for side, label in ((-1, "Left"), (1, "Right"), (0, "Roof")):
        spans = (
            RIM if side else [(x, RIM[-1][1]) for x in (-1.18, -0.58, 0, 0.58, 1.18)]
        )
        for k, (lo, hi) in enumerate(itertools.pairwise(spans)):
            upper = side and k >= 2
            leaf = label + ("Upper" if upper else "Lower") if side else label
            hood = parts["Hood_" + leaf]
            if side and k == 1:
                hi = (5.34, 13.195)
            if side and k == 2:
                lo = (5.22, 13.18)
            back = 12.23 if upper else 12.36 if not side else 12.45
            rings = []
            for i in range(2 * folds + 2):
                lip = i == 2 * folds + 1
                t = min(1, i / (2 * folds))
                d = 0.052 * (i % 2) if not lip else 0
                ring = []
                for (a, end), b in ((lo, 0), (hi, 0), (hi, 0.085), (lo, 0.085)):
                    y = back + (end - back - 0.10) * t + 0.10 * lip
                    x = (
                        side * (1.09 + d + b + (0.014 if upper else 0))
                        if side
                        else a * (1 + d / 1.18)
                    )
                    if side == -1 or (not side and a == -1.18):
                        x -= NOSE_EXTENSION
                    z = a if side else 6.21 + d + b
                    if side and a == RIM[-1][0]:
                        z = 6.04 + 0.245 * t + d
                    ring.append((x, y, z))
                rings.append(ring)
            hood.loft(rings, "rubber")
    # The top slides and rises independently of both side hinges.
    for x in (-1.105 - NOSE_EXTENSION, 1.105):
        parts["Hood_Roof"].box(x, 13.095, 5.975, 0.117, 1.51, 0.305, "rubber")


def attach_hood(obj, rig, extra):
    from mathutils import Matrix

    if not obj.name.endswith("_LOD3"):
        bone = PANELS[obj.name.split("_")[3]]
        obj.parent = rig
        obj.parent_type = "BONE"
        obj.parent_bone = bone
        obj.matrix_parent_inverse = (
            rig.pose.bones[bone].matrix @ Matrix.Translation((0, 0.16, 0))
        ).inverted()
        return
    # Distant silhouette only. Keep the complete skin/joint table at LOD3.
    obj.vertex_groups.new(name="Hood").add(
        list(range(len(obj.data.vertices))), 1, "REPLACE"
    )
    obj.modifiers.new("HoodSkin", "ARMATURE").object = rig
    obj.parent = rig


def canopy_bones():
    bones = exporter.BONES.copy()
    for side, x in (("Left", -1.13), ("Right", 1.13)):
        base = f"Hood_{side}_Deployment"
        bones[base] = ("Hood", (x, RIM[0][1], 4))
        bones[f"Hood_{side}_Bend"] = (base, (x, RIM[2][1], RIM[2][0]))
    for key in ("Hood_Top_Horizontal", "Hood_Top_Vertical"):
        bones[key] = (bones[key][0], (0, RIM[-1][1], RIM[-1][0]))
    return bones


def canopy_actions():
    actions = exporter.ACTIONS.copy()
    # The pre-shaped lip needs only fine motion around its nominal curve.
    for side in ("Left", "Right"):
        for suffix, angle in (("Deployment", -DEPLOY_DEG), ("Bend", -8)):
            key = f"Hood_{side}_{suffix}"
            actions[key] = (key, "rotation_euler", 0, 0, angle)
    for dim, axis, start, end in (
        ("Horizontal", 2, 0.08, -0.18),
        ("Vertical", 1, -0.08, 0.08),
    ):
        key = "Hood_Top_" + dim
        actions[key] = (key, "location", axis, start, end)
    return actions


def draw(parts, lod, bridge):
    structure(parts, lod, bridge, extra=bridge.extra, rise=bridge.rise)
    for name in (
        "Fixed",
        "Glass",
        "Windows",
        "Jambs",
        "Truss",
        "Lighting",
        "Signs",
        "Support",
        "VentEast",
    ):
        if name in parts:
            parts["Vestibule" + name] = parts.pop(name)
    moving = defaultdict(CabPart)
    n = (24, 16, 12, 6)[lod]
    cabin(moving, lod, n)
    canopy(moving, lod)
    chassis(moving, lod, n)
    for name, part in moving.items():
        for v in part.points:
            v.y += bridge.extra
        parts[name] = part


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    work = Path(args[0]).resolve()
    cfg = json.loads((work / "manifest.json").read_text(encoding="utf-8"))
    if "--rig" in args:
        exporter.main(
            work,
            "--official" in args,
            cfg,
            work,
            hood_skin=attach_hood,
            actions=canopy_actions(),
            bones=canopy_bones(),
        )
        check_panels(work, cfg)
    else:
        bridge = next(b for b in BRIDGES if b.config() == cfg)
        build(work, lambda p, lod: draw(p, lod, bridge))

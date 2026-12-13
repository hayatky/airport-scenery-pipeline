"""Regression check on scratch copies. Never saves over an existing .blend."""

from pathlib import Path
import bpy
import sys
import hashlib
import json
from mathutils import Vector

D = bpy.data
S = bpy.context.scene
args = sys.argv[sys.argv.index("--") + 1 :]
root = Path(__file__).resolve().parents[1]
scratch = (root / "work" / args[1]).resolve()
if scratch.parent != root / "work":
    raise ValueError("Use a single work folder name")
stage = args[0]
base = root / "model" / "ROMY.blend"
candidate = scratch / "service.blend"
manual = scratch / "manual.blend"
review = scratch / "appended.blend"
proof = scratch / "proof.json"
tower_group = "50 | Tower • operations"
tower_obj = "Tower shaft"
other_obj = "Foundation / porches"


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path):
    if path.exists():
        raise FileExistsError(path)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


def state(name):
    ob = D.objects[name]
    return {
        "tag": ob.get("manual_QA"),
        "location": list(ob.location),
        "vertex": list(ob.data.vertices[0].co),
        "n": len(ob.data.polygons),
    }


if stage == "seed":
    scratch.mkdir(exist_ok=False)
    assert Path(D.filepath).resolve() == base
    before = fingerprint(base)
    for name in [tower_obj, other_obj]:
        ob = D.objects[name]
        ob["manual_QA"] = "scratch edit • " + name
        ob.location.x += 0.237
        ob.data.vertices[0].co.z += 0.023
        ob.data.update()
    save(manual)
    proof.write_text(
        json.dumps(
            {
                "baseline": before,
                "manual": fingerprint(manual),
                "edits": {name: state(name) for name in [tower_obj, other_obj]},
            },
            indent=2,
            ensure_ascii=False,
        )
    )
elif stage in ("append", "check"):
    record = json.loads(proof.read_text())
    assert fingerprint(base) == record["baseline"]
    assert fingerprint(manual) == record["manual"]
    assert all(state(name) == edit for name, edit in record["edits"].items())
    if stage == "append":
        assert Path(D.filepath).resolve() == manual
        with D.libraries.load(str(candidate), link=False) as (src, dst):
            assert tower_group in src.collections
            dst.collections = [tower_group]
        other = dst.collections[0]
        S.collection.children.link(other)
        other.name = "QA • regenerated tower"
        other.hide_render = True
        other.hide_viewport = True
        save(review)
    else:
        assert Path(D.filepath).resolve() == review
        new = D.collections["QA • regenerated tower"]
        new_shaft = next(o for o in new.objects if o.name.startswith(tower_obj))
        assert not new_shaft.get("manual_QA")
        assert abs(new_shaft.location.x - D.objects[tower_obj].location.x + 0.237) < 0.0001
        assert (
            abs(
                new_shaft.data.vertices[0].co.z - D.objects[tower_obj].data.vertices[0].co.z + 0.023
            )
            < 0.0001
        )
        assert len(new.objects) == len(D.collections[tower_group].objects)
        assert not D.libraries and not candidate.exists()
        # Blender keeps provenance for appended IDs even after all their data have been copied.
        ids = [item for item in D.user_map() if item.library_weak_reference]
        assert all(item.library is None for item in ids)
        weak = {
            str(Path(bpy.path.abspath(item.library_weak_reference.filepath)).resolve())
            for item in ids
        }
        assert weak == {str(candidate.resolve())}
        assert set(bpy.utils.blend_paths(absolute=True)) <= weak
        assert all(ob.data and ob.library is None and ob.data.library is None for ob in new.objects)
        record["reopened_without_source_blend"] = True
        record["weak_reference_count"] = len(ids)
        record.update(
            {
                "passed": True,
                "original_sha256_unchanged": True,
                "manual_sha256_unchanged": True,
                "edits_survive_append_and_reopen": True,
                "regenerated_group": tower_group,
                "appended_objects": len(new.objects),
            }
        )
        target = scratch / "preservation.json"
        with target.open("x") as f:
            json.dump(record, f, ensure_ascii=False, indent=2)
        print("PASS: edits in both groups preserved, appended tower independent")
else:
    raise ValueError(stage)

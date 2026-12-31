# SPDX-License-Identifier: GPL-3.0-or-later
# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["bpy==4.5.17", "numpy", "pillow", "zstandard"]
# ///
"""Package selected Base05 Blender sources and test a separate edited copy."""

import hashlib
import json
import re
import shutil
import socket
import subprocess
import sys
import zipfile
from pathlib import Path

import bpy
import numpy as np
import zstandard
from PIL import Image

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[4]))
from tools.inspect_asset import inspect  # noqa: E402

if not __debug__ or bpy.app.version != (4, 5, 17):
    raise RuntimeError("Use bpy 4.5.17 without -O")


def openfile(f):
    bpy.ops.wm.open_mainfile(filepath=str(f), load_ui=False, use_scripts=False)


def digest():
    h = hashlib.sha256()
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        h.update(
            str(
                (
                    obj.name,
                    sorted(c.name for c in obj.users_collection),
                    [list(v) for v in obj.matrix_basis],
                )
            ).encode()
        )
        if obj.type != "MESH":
            continue
        m = obj.data
        for items, attr, n, dt in [
            (m.vertices, "co", 3, "f"),
            (m.loops, "vertex_index", 1, "i"),
            (m.polygons, "loop_total", 1, "i"),
            (m.polygons, "material_index", 1, "i"),
            (m.uv_layers.active.data, "uv", 2, "f"),
        ]:
            v = np.empty(len(items) * n, dtype=dt)
            items.foreach_get(attr, v)
            h.update(v.tobytes())
        h.update(str([mat.name for mat in m.materials]).encode())
    for mat in sorted(bpy.data.materials, key=lambda m: m.name):
        h.update(
            str(
                (
                    mat.name,
                    sorted(
                        (
                            n.name,
                            n.type,
                            n.image.filepath if n.type == "TEX_IMAGE" else "",
                        )
                        for n in mat.node_tree.nodes
                    ),
                    sorted(
                        (
                            link.from_node.name,
                            link.from_socket.name,
                            link.to_node.name,
                            link.to_socket.name,
                        )
                        for link in mat.node_tree.links
                    ),
                )
            ).encode()
        )
    return h.hexdigest()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def privacy(p):
    data = p.read_bytes()
    if p.suffix == ".blend":
        with zstandard.ZstdDecompressor().stream_reader(
            data, read_across_frames=True
        ) as reader:
            data = reader.read()
        assert data.startswith(b"BLENDER")
    else:
        with Image.open(p) as img:
            img.load()
            assert img.format == "PNG" and not img.getexif()
            data = b"\0" + b"\0".join(
                str(x).encode()
                for x in list(img.info.items()) + list(img.text.values())
            )
    pattern = rb"(?i)/users/|/home/|/volumes/|/private/|/tmp/|/opt/|/applications/|/work/|local-only|[A-Z]:[\\/]|\x00/[^/\x00]{1,100}/|\x00\\\\[^\x00]{1,60}\\"
    assert not re.search(pattern, data), p.name
    assert not re.search(rb"(?i)(?:desktop|laptop)-[a-z0-9]{4,}", data)
    assert Path.home().name.lower().encode() not in data.lower()
    for identifier in {socket.gethostname(), socket.gethostname().split(".")[0]}:
        if len(identifier) >= 5:
            assert identifier.lower().encode() not in data.lower(), p.name
    return len(data)


def images(folder, key):
    assert not any(
        (
            bpy.data.libraries,
            bpy.data.texts,
            bpy.data.fonts,
            bpy.data.sounds,
            bpy.data.movieclips,
            bpy.data.actions,
        )
    )
    result = {}
    for im in bpy.data.images:
        assert im.users and not im.packed_file and im.source == "FILE"
        assert re.fullmatch(
            r"//textures/T_" + key + r"_[A-Za-z0-9_]+\.png", im.filepath
        )
        path = Path(bpy.path.abspath(im.filepath)).resolve()
        assert path == folder / im.filepath[2:]
        im.reload()
        assert min(im.size) > 1
        result[im.filepath[2:]] = sha(path)
    assert set(result) == {
        f"textures/T_{key}_Opaque_{suffix}.png"
        for suffix in ("BaseColor", "Normal", "Roughness", "Metallic", "Emissive")
    }
    assert len(bpy.data.images) == 5 and all(
        o.type == "MESH" and o.parent is None and not o.constraints
        for o in bpy.data.objects
    )
    assert {
        n.image.filepath[2:]
        for mat in bpy.data.materials
        for n in mat.node_tree.nodes
        if n.type == "TEX_IMAGE"
    } == set(result)
    assert result
    return result


if len(sys.argv) != 3:
    raise SystemExit("Usage: prepare.py SELECTION.json NEW_OUTPUT_DIRECTORY")
manifest = Path(sys.argv[1]).resolve()
selection = json.loads(manifest.read_text(encoding="utf-8"))
assert isinstance(selection, list) and selection
out = Path(sys.argv[2]).resolve()
out.mkdir()
stage = out / "stage"
expected = {}
records = {}
for sim, source, pin in selection:
    assert sim in {"Common", "MSFS", "XPlane"}
    assert re.fullmatch(r"(?:[a-zA-Z0-9_-]+/)*RJSM_B05[A-Za-z0-9_]+", source)
    src = manifest.parent / source
    assert src.resolve() == src
    key = src.name
    assert all(
        k.name != key or (sim != k.parent.name and "Common" not in (sim, k.parent.name))
        for k in records
    )
    sums = src / "SHA256SUMS"
    assert not sums.is_symlink() and sha(sums) == pin
    hashes = {n: h for h, n in (line.split() for line in sums.read_text().splitlines())}
    name = key + ".blend"
    assert sha(src / name) == hashes[name] and not (src / name).is_symlink()
    openfile(src / name)
    ref = digest()
    files = images(src, key)
    where = Path(sim) / key
    dst = stage / where
    (dst / "textures").mkdir(parents=True)
    for n, h in files.items():
        assert hashes[n] == h
        shutil.copyfile(src / n, dst / n)
        expected[where / n] = h
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"_" * 1022
                    space.params.directory = b"//"
    for im in bpy.data.images:
        path = im.filepath
        im.filepath_raw = "_" * 1022
        im.filepath_raw = path
    for scene in bpy.data.scenes:
        scene.render.filepath = "//renders/"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(dst / name), relative_remap=False, compress=True
    )
    expected[where / name] = sha(dst / name)
    records[where] = (ref, files)

docs = out / "docs"
subprocess.run(
    [sys.executable, str(here / "stage.py"), "blender", str(docs)],
    check=True,
)
for lang in ("README.md", "README.en.md"):
    f = docs / lang
    title = "収録モデル" if lang == "README.md" else "Included models"
    f.write_text(
        f.read_text()
        + "\n## "
        + title
        + "\n\n"
        + "".join(
            "- `" + k.as_posix() + "/" + k.name + ".blend`\n" for k in sorted(records)
        )
    )
for entry in [
    "README.md",
    "README.en.md",
    "NOTICE.md",
    "LICENSING.md",
    "LICENSE",
    "LICENSES/CC-BY-SA-4.0.txt",
]:
    dest = stage / entry
    dest.parent.mkdir(exist_ok=True)
    shutil.copyfile(docs / entry, dest)
    expected[Path(entry)] = sha(dest)
archive = out / "trial.partial"
with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
    for n in sorted(expected):
        z.write(stage / n, n.as_posix())
root = out / "unpacked"
with zipfile.ZipFile(archive) as z:
    assert (
        z.namelist() == [n.as_posix() for n in sorted(expected)] and z.testzip() is None
    )
    z.extractall(root)
sizes = {}
for n, h in expected.items():
    assert sha(root / n) == h
    if n.suffix in {".png", ".blend"}:
        size = privacy(root / n)
    else:
        body = (root / n).read_text().lower()
        assert not any(
            k.lower() in body
            for k in [
                str(Path.home()),
                socket.gethostname(),
                "/volumes/",
                "local-only",
                "/users/",
                "/home/",
            ]
        )
        size = (root / n).stat().st_size
    sizes[str(n)] = size if n.suffix == ".blend" else (root / n).stat().st_size
for where, (ref, files) in records.items():
    folder = root / where
    openfile(folder / (where.name + ".blend"))
    assert ref == digest() and files == images(folder, where.name)
    reports = {}
    for i in range(4):
        col = f"{i + 1}0_LOD{i}"
        if col not in bpy.data.collections:
            col += ".000"
        report = inspect([col], [], "building" + (f"_lod{i}" if i else ""), False)
        reports[col] = report
        assert report["passed"] and not report["warnings"], report
    prefix = out / ("-".join(where.parts))
    prefix.with_suffix(".json").write_text(json.dumps(reports, indent=2))
    changes = {}
    for i, col in enumerate(reports):
        obj = max(bpy.data.collections[col].objects, key=lambda o: len(o.data.vertices))
        obj.location.x += 0.01
        obj.data.vertices[0].co.z += 0.001 * (i + 1)
        obj.data.uv_layers.active.data[0].uv.x += 0.0001
        changes[obj.name] = [
            obj.location.x,
            obj.data.vertices[0].co.z,
            obj.data.uv_layers.active.data[0].uv.x,
        ]
    assert len(changes) == 4
    bpy.context.view_layer.update()
    after = digest()
    test = out / "edits" / where / (where.name + ".blend")
    shutil.copytree(folder / "textures", test.parent / "textures")
    bpy.ops.wm.save_as_mainfile(filepath=str(test), relative_remap=False)
    openfile(test)
    assert (
        digest() == after and after != ref and images(test.parent, where.name) == files
    )
    for nm, values in changes.items():
        obj = bpy.data.objects[nm]
        assert values == [
            obj.location.x,
            obj.data.vertices[0].co.z,
            obj.data.uv_layers.active.data[0].uv.x,
        ]
    for i, col in enumerate(reports):
        check = inspect([col], [], "building" + (f"_lod{i}" if i else ""), True)
        assert check["passed"] and not check["warnings"]
    prefix.with_suffix(".edit.json").write_text(json.dumps(changes, indent=2))
    print(where, ref, len(files), "PNG, 4 LOD, edit OK", flush=True)
(out / "checks.json").write_text(
    json.dumps(
        dict(
            selection=selection,
            png_sha256={str(k): v for k, v in expected.items() if k.suffix == ".png"},
            expanded_bytes=sizes,
            geometry={str(k): v[0] for k, v in records.items()},
            zip_sha256=sha(archive),
        ),
        indent=2,
    )
)
print(sha(archive))
name = "RJSM-B05-Blender-TEST.zip"
archive.rename(out / name)
(out / "SHA256SUMS").write_text(sha(out / name) + "  " + name + "\n")

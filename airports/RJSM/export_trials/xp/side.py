# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare an XP sidewalk trial against the signed-off join01 OBJ and placement."""

import argparse
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
from shapely import Polygon, box, union_all

from airports.RJSM.export_trials.shared import require_hash
from airports.RJSM.export_trials.xp.prepare import INPUTS
from airports.RJSM.scenery.terminal.xp_walk_check import read

TRIM = "Custom Scenery/RJSM_Misawa/objects/RJSM_Terminal_Trim.obj"


def parse(data):
    vt, ids, spans, commands = [], [], [], []
    for line in data.splitlines():
        if line.startswith(b"VT "):
            vt.append(line[3:])
        elif line.startswith(b"IDX"):
            ids.extend(line.split()[1:])
        elif line.startswith(b"POINT_COUNTS "):
            counts = list(map(int, line.split()[1:]))
        elif line.startswith(b"TRIS "):
            spans.append(tuple(map(int, line.split()[1:])))
            commands.append(b"TRIS")
        else:
            commands.append(line)
    assert counts == [len(vt), 0, 0, len(ids)] and len(spans) == 4
    vertices = np.fromstring(b" ".join(vt), sep=" ").reshape(len(vt), 8)
    indices = np.asarray(ids, dtype=int)
    assert (
        np.isfinite(vertices).all() and indices.min() >= 0 and indices.max() < len(vt)
    )
    lods = []
    end = 0
    for start, n in spans:
        assert start == end
        end = start + n
        lods.append(vertices[indices[start:end].reshape(-1, 3)])
    assert end == len(indices)
    return commands, lods


def partition(tris, source, i):
    # Only the underside and vertical faces of the authored Walk may be re-triangulated.
    _, meshes, _ = read(source, i)
    walk = meshes["Walk"]

    def key(t):
        return tuple(sorted(map(tuple, t.round(5))))

    pending = Counter(key(t) for t in walk if t[:, 2].min() < 0)
    xyz = tris[:, :, [0, 2, 1]] * [1, -1, 1]
    mutable = []
    for j in np.flatnonzero(
        (xyz[:, :, 2].min(1) < 0)
        & (xyz[:, :, 2].max(1) < 0.16)
        & (xyz[:, :, 1].max(1) < -14.93)
    ):
        k = key(xyz[j])
        if pending[k]:
            pending[k] -= 1
            mutable.append(j)
    assert not +pending, (i, len(+pending))
    return np.delete(tris, mutable, axis=0), xyz[mutable]


def coverage(faces, axis, pos, lo, hi):
    side = faces[(abs(faces[:, :, axis] - pos) < 0.00002).all(1)]
    normals = np.cross(side[:, 1] - side[:, 0], side[:, 2] - side[:, 0])
    # OBJ8 uses clockwise winding, opposite the authoring mesh.
    assert (normals[:, axis] * (-1 if axis == 0 else 1) > 0).all()
    area = union_all([Polygon(np.delete(t, axis, axis=1)) for t in side])
    assert area.covers(box(lo, -0.4999, hi, 0.11)), (axis, area.bounds)


def compare(old, new, join, trial):
    require_hash(old, INPUTS["terminal"])
    with zipfile.ZipFile(old) as a, zipfile.ZipFile(new) as b:
        assert sorted(a.namelist()) == sorted(b.namelist())
        assert [k for k in a.namelist() if a.read(k) != b.read(k)] == [TRIM]
        cmd, before = parse(a.read(TRIM))
        other, after = parse(b.read(TRIM))
        assert cmd == other
    for i, (x, y) in enumerate(zip(before, after, strict=True)):
        fixed, _ = partition(x, join, i)
        same, faces = partition(y, trial, i)
        assert np.array_equal(fixed, same), (
            f"LOD{i} changed outside Walk sides or bottom"
        )
        assert np.all(faces.min((0, 1)) >= [-33.0001, -20.8641, -0.5001])
        assert np.all(faces.max((0, 1)) <= [33.0001, -14.9399, 0.1541])
        low = faces[faces[:, :, 2].min(1) < -0.0441]
        assert np.all(
            (low[:, :, 0].min(1) >= 32.8799) | (low[:, :, 1].max(1) <= -20.8039)
        )
        coverage(faces, 0, 33, -20.8639, -14.9401)
        coverage(faces, 1, -20.864, -32.9999, 32.9999)
        print(
            i,
            len(fixed),
            "unchanged incl. normals and UV",
            len(faces),
            "Walk side/base triangles",
            len(y) - len(x),
            "delta",
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks required")
    cli = argparse.ArgumentParser(description=__doc__)
    for k in ("old", "new", "join", "trial"):
        cli.add_argument(k, type=Path)
    compare(**vars(cli.parse_args()))

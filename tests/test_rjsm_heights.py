# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic overlay only. The exact trial dumps are checked offline separately."""

import hashlib
import struct

import pytest

from airports.RJSM.export_trials.xp import verify04 as check


def atom(name, data):
    return name[::-1] + struct.pack("<I", len(data) + 8) + data


def test_draped_profile(monkeypatch):
    pool = atom(b"POOL", struct.pack("<IB", 2, 3))
    scale = atom(
        b"SCAL", struct.pack("<6f", 0.015625, 141.375, 0.015625, 40.6875, 360, 0)
    )
    cmds = atom(b"CMDS", bytes.fromhex("02000000000300010000080000010003010801000200"))
    binary = b"XPLNEDSF\x01\0\0\0" + atom(b"GEOD", pool + scale) + cmds + bytes(16)
    base = b"A\n800\nDSF2TEXT\n\n\n# pool\n# obj\n\nDIVISIONS 32\nHEIGHTS 0.03125 0.0  # max encodeable 2047.96875\nOBJECT 0 1 2 3\n# Result code: 0\n"
    monkeypatch.setattr(check, "BASE", hashlib.sha256(base).hexdigest())
    monkeypatch.setitem(check.PINS, "A-fac7", hashlib.sha256(binary).hexdigest())
    first = base.replace(b"A\n", b"I\n", 1).replace(
        b"\n\n# pool", b"\n# file: A-fac7.dsf\n\n# pool"
    )
    second = first.replace(
        b"0.0  # max encodeable 2047.", b"-1.0  # max encodeable 2046."
    )
    for dump in (first, second):
        check.check_dump("A-fac7", binary, base, dump)
    for invalid in (
        first.replace(b"2047.", b"2046."),
        first.replace(b"0.03125", b"0.06250"),
        first.replace(b"OBJECT ", b"OBJECT_MSL "),
        first.replace(b"# pool", b"# changed"),
        first.replace(b"code: 0", b"code: 1"),
        first + first,
    ):
        with pytest.raises(ValueError):
            check.check_dump("A-fac7", binary, base, invalid)
    with pytest.raises(ValueError, match="unrecognized overlay"):
        check.check_dump("A-fac7", binary + b"x", base, first)
    with pytest.raises(ValueError, match="draped"):
        check.structure(binary.replace(pool, pool[:-1] + b"\x04"))


def test_archive_rejects_hidden_a_or_mixed_texture(tmp_path, monkeypatch):
    """A replacement DSF must never hide a different DSF in the actual ZIP."""
    import json
    import zipfile

    key = "Custom Scenery/RJSM_Misawa/Earth nav data/+40+140/+40+141.dsf"
    members = {key: b"B", **{f"objects/{i}.png": bytes([i]) for i in range(30)}}
    ref = {k: hashlib.sha256(data).hexdigest() for k, data in members.items()}
    monkeypatch.setitem(check.PINS, "B-fac7-str1", ref[key])
    (tmp_path / "files-B.json").write_text(json.dumps(ref))
    (tmp_path / "replacement-B.dsf").write_bytes(b"B")
    for patch in ({}, {key: b"A"}, {"objects/1.png": b"old"}):
        with zipfile.ZipFile(tmp_path / "candidate.zip", "w") as z:
            for name, data in (members | patch).items():
                z.writestr(name, data)
        if patch:
            with pytest.raises(ValueError):
                check.archive(tmp_path)
        else:
            check.archive(tmp_path)

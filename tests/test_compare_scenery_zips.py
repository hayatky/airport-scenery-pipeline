# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from tools.compare_scenery_zips import inventory, main


def test_repack(tmp_path, monkeypatch, capsys):
    base, extra, out = [
        tmp_path / name for name in ("base.zip", "extra.zip", "out.zip")
    ]
    with ZipFile(base, "w") as z:
        z.writestr("airport/a.obj", b"model")
        z.writestr("airport/old.txt", b"old")
    with ZipFile(extra, "w") as z:
        z.writestr("optional/paving.dsf", b"dsf")
    monkeypatch.setattr(
        sys, "argv", ["compare", str(base), str(out), "--extra-reference", str(extra)]
    )
    for changed in (False, True):
        with ZipFile(out, "w", ZIP_DEFLATED) as z:
            z.writestr("optional/paving.dsf", b"dsf")
            z.writestr("airport/a.obj", b"MODEL" if changed else b"model")
            z.writestr("airport/new.txt" if changed else "airport/old.txt", b"old")
        assert main() == int(changed)
        result = json.loads(capsys.readouterr().out)
        if changed:
            assert result == dict(
                unchanged=1,
                changed=["airport/a.obj"],
                added=["airport/new.txt"],
                removed=["airport/old.txt"],
            )
        else:
            assert result["unchanged"] == 3


@pytest.mark.parametrize("name", ["../x", "/x", "X", "folder\\x"])
def test_reject_ambiguous_path(tmp_path, name):
    path = tmp_path / "test.zip"
    with ZipFile(path, "w") as z:
        z.writestr("x", b"x")
        z.writestr(name, b"x")
    with pytest.raises(ValueError, match="ambiguous"):
        inventory([path])

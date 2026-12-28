# SPDX-License-Identifier: GPL-3.0-or-later
import pytest

from tools.check_airports import main


def test_no_airports(tmp_path, capsys):
    assert main(tmp_path) == 1
    assert "No airports" in capsys.readouterr().err


@pytest.mark.parametrize("failure", ["", "check", "plan"])
def test_registered_airports(tmp_path, capsys, failure):
    for name in ("ZZZZ", "AAAA", "AAAA/work/airports/BBBB"):
        folder = tmp_path / "airports" / name
        folder.mkdir(parents=True)
        (folder / "airport.json").write_text("{}")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools/pipeline.py").write_text(
        "import sys\n"
        "command, option, airport = sys.argv[1:]\n"
        "with open('calls', 'a') as calls:\n"
        "    print(command, option, airport, file=calls)\n"
        f"sys.exit(airport == 'AAAA' and command == {failure!r})\n"
    )

    assert main(tmp_path) == (1 if failure else 0)
    assert (tmp_path / "calls").read_text().splitlines() == [
        "check --airport AAAA",
        "plan --airport AAAA",
        "check --airport ZZZZ",
        "plan --airport ZZZZ",
    ]
    if failure:
        assert f"AAAA: {failure}" in capsys.readouterr().err

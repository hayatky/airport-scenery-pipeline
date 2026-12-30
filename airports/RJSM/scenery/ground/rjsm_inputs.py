# SPDX-License-Identifier: GPL-3.0-or-later
"""Common local input locations for the civil scenery generators."""

import hashlib
import os
from pathlib import Path

WORK = Path(
    os.getenv("RJSM_WORK_ROOT", Path(__file__).resolve().parents[2] / "work")
).resolve()
F02_PAYLOAD = Path(
    os.getenv("RJSM_F02_PAYLOAD", WORK / "export/ground-f02/payload")
).resolve()
FONT = Path(os.getenv("RJSM_NOTO_JP", WORK / "inputs/NotoSansJP.ttf")).resolve()
SHA = "c2f3b4d463500a2ddcd3849cded1fceeb9fd6d1c32e6cbecd568453ba50fc68f"
URL = "https://raw.githubusercontent.com/google/fonts/295d98a7a0c17c68f1341eaeea354e7960ea70d3/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf"


def font_path():
    if not FONT.is_file():
        raise FileNotFoundError(
            f"{FONT}: run scenery/ground/rjsm_inputs.py or set RJSM_NOTO_JP"
        )
    if hashlib.sha256(FONT.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"Unexpected Noto Sans JP digest: {FONT}")
    return FONT


if __name__ == "__main__":
    if not FONT.exists():
        from urllib.request import urlopen

        with urlopen(URL, timeout=45) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA:
            raise ValueError("Unexpected download digest")
        FONT.parent.mkdir(parents=True, exist_ok=True)
        with FONT.open("xb") as out:
            out.write(data)
    print(font_path(), SHA)


def terminal(candidate: str) -> Path:
    """Select a fresh preview model while retaining existing comparison defaults."""
    variable = "RJSM_XP_TERMINAL" if candidate.startswith("xp-") else "RJSM_TERMINAL"
    return Path(
        os.getenv(variable, WORK / "terminal" / candidate / "RJSM_Terminal.blend")
    ).resolve()

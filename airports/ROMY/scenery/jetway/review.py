# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.jetway.visual import review  # noqa: E402

review(HERE)

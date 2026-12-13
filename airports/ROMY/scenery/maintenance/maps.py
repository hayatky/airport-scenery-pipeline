# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.ROMY.scenery.jetway.atlas import CELLS as CELLS
from airports.ROMY.scenery.jetway.atlas import PAD as PAD
from airports.ROMY.scenery.jetway.atlas import SIZE as SIZE
from airports.ROMY.scenery.jetway.atlas import STRETCH as STRETCH
from airports.ROMY.scenery.jetway.atlas import paint


def generate(folder, prefix):
    paint(folder, prefix, "SERVICE", "#237178")

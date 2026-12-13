# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.cargo.measure import measure  # noqa: E402

measure(HERE, ["55"], "Reinforced concrete apparatus hall", [0, 0], [25, 17])

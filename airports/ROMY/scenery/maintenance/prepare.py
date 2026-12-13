# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.ROMY.scenery.jetway.workflow import main
from airports.ROMY.scenery.maintenance.maps import generate

if __name__ == "__main__":
    main(Path(__file__).resolve().parent, generate)

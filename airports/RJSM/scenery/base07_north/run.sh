#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
s=$(cd "$(dirname "$0")" && pwd)
ms(){ uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"; }
mkdir -p "$1"
for variant in Arc Bay Hall; do
  d="$1/RJSM_B07North$variant"
  uv run "$s/atlas.py" "$1" "$variant"
  ms "$s/build.py" "$d"
  ms "$s/qa.py" "$d"
  (cd "$d"; shasum -a 256 RJSM*.blend manifest.json textures/*.png >SHA256SUMS)
done
ms "$s/geometry.py" "$1"

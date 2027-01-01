#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
export PYTHONDONTWRITEBYTECODE=1
g=airports/RJSM/scenery/base07_tower
d="$1/RJSM_B07SMainTower"
b=${BLENDER:-blender}
ms(){ uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python -B "$@"; }
mkdir -p "$1"
mkdir "$d"
cp "$g/tower.json" "$d/manifest.json"
cp "$g/placements.json" "$1/"
uv run "$g/textures.py" "$d" --warm
ms "$g/build.py" "$d"
ms "$g/geometry.py" "$1"
ms "$g/reopen.py" "$1"
m="$d/RJSM_B07SMainTower.blend"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family building --strict-warnings --output "$d/qa.json"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P "$g/edit.py"
(cd "$d"; shasum -a 256 *.blend manifest.json textures/*.png > SHA256SUMS)
"$b" -b --factory-startup "$m" -t 5 --python-exit-code 1 -P "$g/views.py"

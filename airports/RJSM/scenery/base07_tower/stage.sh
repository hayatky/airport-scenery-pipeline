#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
id=RJSM_B07SMainTower
from="$1/$id"
to="$2/$id"
mkdir "$2"
mkdir "$to"
cp "$1/placements.json" "$2/"
cp -R "$from/$id.blend" "$from/manifest.json" "$from/textures" "$from/SHA256SUMS" "$to/"
(cd "$to"; shasum -a 256 -c SHA256SUMS)

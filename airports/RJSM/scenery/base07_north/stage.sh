#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
s=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$2"
if [ -e "$2/placements.json" ]; then
    uv run --no-project python "$s/placements.py" | cmp - "$2/placements.json"
else
    uv run --no-project python "$s/placements.py" > "$2/placements.json"
fi
for v in Arc Bay Hall; do
  name="RJSM_B07North$v"
  src="$1/$name"
  dst="$2/$name"
  mkdir "$dst"
  cp -R "$src/$name.blend" "$src/manifest.json" "$src/textures" "$src/SHA256SUMS" "$dst/"
  (cd "$dst"; shasum -a 256 -c SHA256SUMS)
done

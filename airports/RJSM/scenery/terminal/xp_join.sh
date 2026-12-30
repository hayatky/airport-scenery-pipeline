#!/bin/bash
# Add the closed XP lounge entrance to a checked, separate model.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[[ $# == 2 && $1 == /* && $2 == /* && -f "$1/lounge.json" && -d "$1/probe" && ! -e "$2" ]]
scene() { "$B" -b --factory-startup --python-exit-code 1 -P "$@"; }
scene "$S/xp_join.py" -- "$1" "$2"
scene "$S/lounge_reload.py" -- "$2"
diff -qr "$1/textures" "$2/textures"
uv run --no-project --with numpy --with shapely python "$S/xp_join_check.py" "$1" "$2" > "$2/portal.log"
(cd "$2" && shasum -a 256 RJSM_Terminal.blend textures/*.png probe/*.gltf probe/*.bin > SHA256SUMS)

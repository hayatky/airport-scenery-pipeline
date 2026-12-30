#!/bin/bash
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[[ $# == 2 && $1 == /* && $2 == /* && -d "$1/probe" && ! -e "$2" ]]
G=$1
out=$2
"$B" -b --factory-startup "$G/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/xp_side02.py" -- "$out"
"$B" -b --factory-startup --python-exit-code 1 -P "$S/lounge_reload.py" -- "$out"
uv run --no-project --with numpy --with shapely python "$S/xp_side02_check.py" "$G" "$out" > "$out/side.log"
uv run --no-project --with numpy python "$S/xp_side02_surface.py" "$G" "$out" > "$out/surface.log"
diff -qr "$G/textures" "$out/textures"
(cd "$out" && shasum -a 256 RJSM_Terminal.blend textures/*.png probe/*.gltf probe/*.bin > SHA256SUMS)

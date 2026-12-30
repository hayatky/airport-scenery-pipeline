#!/bin/bash
# No previous model or work directory required.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd)
[[ $# == 2 && $2 == /* && ( $1 == ms-next || $1 == ms-fitted ) ]]
mkdir "$2"
export BLENDER_USER_CONFIG="$2/config" BLENDER_USER_SCRIPTS="$2/scripts" BLENDER_USER_EXTENSIONS="$2/extensions"
py() {
  uv run --no-project --python 3.14 --with numpy==2.6.0 --with pillow==13.0.0 --with shapely==2.2.0 --with fonttools==4.69.1 python "$@"
}
py "$S/surfaces.py" "$2/assets" "${FONT_W5:-/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc}"
py "$S/glyphs.py" "$2/assets" "${FONT_W7:-/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc}"
for phase in base entry check; do
  uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$S/msfs45_input.py" "$phase" "$2/assets" "$2" "$1"
done
(cd "$2/$1" && shasum -a 256 RJSM_Terminal.blend textures/*.png probe/*.bin probe/*.gltf > SHA256SUMS)

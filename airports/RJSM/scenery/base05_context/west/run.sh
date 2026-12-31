# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
s=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?Supply a new output directory}"
d="$1/RJSM_B05ContextWest"
run_bpy() {
    uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$@"
}
uv run --no-project "$s/atlas.py" "$1"
run_bpy "$s/build.py" "$d"
run_bpy "$s/../qa.py" "$d"
(cd "$d"; shasum -a 256 RJSM*.blend manifest.json textures/*.png > SHA256SUMS)

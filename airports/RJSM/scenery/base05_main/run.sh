#!/bin/sh
set -eu
g=airports/RJSM/scenery/base05_main
d="$1/RJSM_B05$2"
b=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p "$1"
mkdir "$d"
cp "$g/$2/manifest.json" "$d/"
uv run "$g/textures.py" "$d" "${3:-}"
uv run --isolated --no-project --python 3.11 --with bpy==4.5.17 --with 'numpy<2' python "$g/build.py" "${3:-}" "${4:-}" "${5:-}" "$d"
m="$d/RJSM_B05$2.blend"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family building --strict-warnings --output "$d/qa.json"
"$b" -b --factory-startup "$m" --python-exit-code 1 -P "$g/edit.py"
(cd "$d"; shasum -a 256 *.blend manifest.json textures/*.png > SHA256SUMS)
"$b" -b --factory-startup "$m" -t 5 --python-exit-code 1 -P "$g/views.py"

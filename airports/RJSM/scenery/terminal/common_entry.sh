set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
R=$PWD/airports/RJSM
S=$R/scenery/terminal
D=$2
"$B" -b --factory-startup "$1/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/common_entry.py" -- "$D"
model="$D/RJSM_Terminal.blend"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family showcase_terminal --strict-warnings --output "$D/inspect.json"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$R/export_probe.py"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$S/common_entry_views.py" -- queue-day checkin-day outside-day arrive-day inside-day route-day outside-night inside-night route1-day route2-day route3-day
diff -qr "$1/textures" "$D/textures"
uv run --with numpy --with shapely python "$S/common_entry_check.py" "$1" "$D" > "$D/sections.json"

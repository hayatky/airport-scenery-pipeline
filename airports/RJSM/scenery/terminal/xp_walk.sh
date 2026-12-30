set -eu
B=/Applications/Blender.app/Contents/MacOS/Blender
R=$PWD/airports/RJSM
S=$R/scenery/terminal
D=$2
"$B" -b --factory-startup "$1/RJSM_Terminal.blend" --python-exit-code 1 -P "$S/xp_walk.py" -- "$D"
model="$D/RJSM_Terminal.blend"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P tools/inspect_asset.py -- --all-lods --profile-family showcase_terminal --strict-warnings --output "$D/inspect.json"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$R/export_probe.py"
"$B" -b --factory-startup "$model" --python-exit-code 1 -P "$S/xp_walk_views.py" -- west-day east-day along-day along1-day along2-day along3-day west-night east-night along-night
uv run --with numpy --with shapely python "$S/xp_walk_check.py" "$1" "$D" > "$D/walk.json"
diff -qr "$1/textures" "$D/textures"

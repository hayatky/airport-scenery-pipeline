set -eu
g=airports/RJSM/scenery/ground/staff09
m=airports/RJSM/work/forecourt/ms04/final
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
uv run "$g/prepare.py" "$m/access/msfs" "$m/p2-native/msfs" "$1"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$m/access/msfs" "$1" > "$1/build.log" 2>&1
"$b" -b --factory-startup --python-exit-code 1 -P "$1/msfs/export_projected.py" -- --probe > "$1/probe.log" 2>&1
uv run "$g/check.py" "$m/access/msfs" "$1"

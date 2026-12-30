set -eu
g=airports/RJSM/scenery/ground/margin06
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
uv run "$g/prepare.py" "$1" "$2"
uv run "$g/gate.py" "$1" "$2"
for k in p1 p2-native; do
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$2" "$k" > "$2/$k/build.log" 2>&1
"$b" -b --factory-startup --python-exit-code 1 -P "$2/$k/msfs/export_projected.py" -- --probe > "$2/$k/probe.log" 2>&1
done
uv run "$g/check.py" "$1" "$2"

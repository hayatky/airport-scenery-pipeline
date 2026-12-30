set -eu
g=airports/RJSM/scenery/ground/ms04
b=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
uv run "$g/prepare.py" "$1" "$2" "$3"
"$b" -b --factory-startup --python-exit-code 1 -P "$g/build.py" -- "$3" > "$3/build.log" 2>&1
for key in p1 p2 access p2-native; do
 "$b" -b --factory-startup --python-exit-code 1 -P "$3/$key/msfs/export_projected.py" -- --probe > "$3/$key/probe.log" 2>&1
done
uv run "$g/check.py" "$1" "$2" "$3"
uv run "$g/turns.py" "$3"

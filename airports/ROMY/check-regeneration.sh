#!/bin/zsh
set -eu
cd "${0:a:h}"
dir="${1:-test-$(date +%Y%m%d-%H%M%S)}"
blender=/Applications/Blender.app/Contents/MacOS/Blender
function check_copy() {
  "$blender" -b --factory-startup "$1" -t 4 --python-exit-code 1 -P src/preserve.py -- "$2" "$dir"
}
check_copy model/ROMY.blend seed
zsh blender.sh build "work/$dir/service.blend" service
zsh blender.sh verify "work/$dir/service.blend" "work/$dir/part.json" 50 51 52 53 54
check_copy "work/$dir/manual.blend" append
mv "work/$dir/service.blend" "work/$dir/service.offline.blend"
check_copy "work/$dir/appended.blend" check
mv "work/$dir/service.offline.blend" "work/$dir/service.blend"

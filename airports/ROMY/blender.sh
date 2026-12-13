#!/bin/zsh
set -eu
cd "${0:a:h}"
export PYTHONDONTWRITEBYTECODE=1
B=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p work
case "$1" in
 build) shift; "$B" -b --factory-startup -t 10 --python-exit-code 1 -P src/build.py -- "$@";;
 inventory|render|verify|surfaces|walk|contact|clay) action=$1; file=$2; shift 2; "$B" -b --factory-startup "$file" -t 10 --python-exit-code 1 -P src/$action.py -- "$@";;
esac

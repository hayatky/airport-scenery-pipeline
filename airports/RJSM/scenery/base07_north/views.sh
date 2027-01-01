#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
s=$(cd "$(dirname "$0")" && pwd)
for v in Arc Bay Hall; do
  d="$1/RJSM_B07North$v"
  "${BLENDER:-blender}" -b --factory-startup "$d/RJSM_B07North$v.blend" -t 5 --python-exit-code 1 -P "$s/views.py" -- "$d/views"
done

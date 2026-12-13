#!/bin/zsh
# Run from the project directory. Each run must use a fresh output directory.
set -eu
out="${1:-images}"
file="${2:-model/ROMY.blend}"
date '+BATCH_START %Y-%m-%d %H:%M:%S %Z'
zsh blender.sh render "$file" "$out" 2560 24 1 3 2 5 19
zsh blender.sh render "$file" "$out" 1920 18 4 54 11 12 13 14 15 8 31 23 38 7 45 57 60 16 37 71 82 168 126
zsh blender.sh render "$file" "$out" 1600 14 47 58 44 159 33 65 64 67 146 34 61 10 90 92 88 93 74 86 21 72 73 20 76 84 32 99 55 101 107 171 98 6 120 127 24 128 114 119 121 115 118 26 27 130 9 132 28 134 29 136 51 56 167 165
date '+BATCH_END %Y-%m-%d %H:%M:%S %Z'

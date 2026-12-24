#!/bin/bash
# Build and show the hut corner: bash tools/hub_show.sh [model] key=value... (keys of hub_show.py)
cd "$(dirname "$0")/.." || exit 1; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
rm -f output/hub/corner/new_*.png
if [ "$1" = model ]; then shift; "$B" -b --factory-startup --python-exit-code 1 --python tools/hub_corner.py > output/hub/corner/build.log 2>&1; grep -E "TRIANGLES|corner|Error|line" output/hub/corner/build.log | cut -c1-500; fi
"$B" -b --factory-startup --python-exit-code 1 --python tools/hub_show.py -- "$@" > output/hub/corner/show.log 2>&1; grep -E "Trace|light mean|cube mean|Error|line [0-9]|show done" output/hub/corner/show.log | cut -c1-300

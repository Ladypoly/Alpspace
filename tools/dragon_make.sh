#!/bin/sh
# Dragon's Rest from nothing, in this order: snow grid, test rides, bones (sculpted, thinned, unwrapped), the mountain, what is seen from afar, the act, the C# for Unity.
# sh tools/dragon_make.sh    PYTHON and BLENDER name the programs. Then in Unity: DragonBuild Open, Import, Place, ActAll.Place ["dragon"], Light, AlpLight.Bake, Finish
set -e
cd "$(dirname "$0")/.."; P="${PYTHON:-python}"; B="${BLENDER:-blender}"; R="-b --factory-startup --threads 4 --python-exit-code 1"; mkdir -p output/dragon
"$P" tools/slopes/dragon_ground.py
"$P" tools/dragon_rides.py
"$P" tools/slopes/dragon_bones.py
"$B" $R --python tools/slopes/dragon_low.py
"$P" tools/slopes/dragon_skin.py
"$B" $R --python tools/slopes/dragon_rest_build.py -- dragon_rest
"$B" -b --factory-startup --threads 4 output/dragon_rest/dragon_rest.blend --python-exit-code 1 --python tools/slopes/dragon_rest_far.py
"$B" $R --python tools/act_dragon.py
sh tools/dragon.sh
sh tools/dragon_act.sh

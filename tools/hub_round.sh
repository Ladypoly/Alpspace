#!/bin/bash
# hub_round.sh name [bake args]: bake into output/hub/draft (or final when F=1), then render every view into output/hub/<name>
cd /r/UNITY/Altspace/Alpspace; n=$1; shift; O=R:/UNITY/Altspace/Alpspace/output/hub/draft; [ "$F" = 1 ] && O=R:/UNITY/Altspace/Alpspace/Assets/Alpspace/Hub
tools/hub_run.sh hub_glowtex.py | grep -i error; cp Assets/Alpspace/Hub/{Glow,Fire,Cloth}_*.png output/hub/draft/ 2>/dev/null
tools/hub_run.sh hub_bake.py out=$O "$@" | grep -E "bake|rror"; tools/hub_run.sh hub_preview.py dir=output/hub/$n tex=$O w=${W:-1280} | grep -E "rror|done"

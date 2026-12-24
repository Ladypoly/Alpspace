#!/bin/bash
# hub_sheet.sh out cols cell files...  (paths relative to the project root)
cd /r/UNITY/Altspace/Alpspace; o=$1; c=$2; s=$3; shift 3; a=(); for f in "$@"; do a+=("R:/UNITY/Altspace/Alpspace/$f"); done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/hub_sheet.py -- "R:/UNITY/Altspace/Alpspace/$o" $c $s "${a[@]}" 2>&1 | grep -i error

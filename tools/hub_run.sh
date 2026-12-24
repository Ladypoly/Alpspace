#!/bin/bash
# hub_run.sh script.py [args]: headless Blender, quiet output
cd /r/UNITY/Altspace/Alpspace; s=$1; shift
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 7 --python "tools/$s" -- "$@" 2>&1 | grep -v -E "^(Blender 5|Read prefs|Fra:|Info:|$)|export starting|export finished|FBX export"; exit ${PIPESTATUS[0]}

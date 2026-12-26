#!/bin/sh
set -e  # a patch that fails must not leave a half patched file behind
# joins what builds Moon Drop into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/AlpSlope.cs tools/AlpBuild.cs tools/AlpLight.cs tools/AlpBundle.cs tools/HutBuild.cs tools/AlpLog.cs tools/AlpBend.cs tools/MoonBuild.cs" && { grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in $F; do grep -vE '^using ' "$f"; done; } > output/moon/MoonAll.cs
sh tools/moon_guard.sh output/moon/MoonAll.cs

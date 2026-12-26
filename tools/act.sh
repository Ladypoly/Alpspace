#!/bin/sh
# joins what tools/ActBuild.cs needs into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/RideGraph.cs tools/AlpSlope.cs tools/AlpBuild.cs tools/ActBuild.cs" && { grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in $F; do grep -vE '^using ' "$f"; done; } > output/ActAll.cs

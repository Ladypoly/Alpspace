#!/bin/sh
# joins tools/WatchPlay.cs with what it needs into the one file that script run takes
cd "$(dirname "$0")/.." && { grep -hE '^using ' tools/WatchPlay.cs tools/RideGraph.cs tools/AlpSlope.cs tools/AlpBuild.cs | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in tools/WatchPlay.cs tools/RideGraph.cs tools/AlpSlope.cs tools/AlpBuild.cs; do grep -vE '^using ' "$f"; done; } > output/WatchPlay.cs

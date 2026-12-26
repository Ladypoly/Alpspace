#!/bin/sh
# joins the ride tools into the one file that script run takes
cd "$(dirname "$0")/.." && { grep -hE '^using ' tools/RideGraph.cs tools/RideBuild.cs tools/RackBuild.cs tools/CabinBuild.cs tools/DockBuild.cs tools/HubBuild.cs tools/AlpSlope.cs tools/AlpBuild.cs | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in tools/RideGraph.cs tools/RideBuild.cs tools/RackBuild.cs tools/CabinBuild.cs tools/DockBuild.cs tools/HubBuild.cs tools/AlpSlope.cs tools/AlpBuild.cs; do grep -vE '^using ' "$f"; done; } > output/RideAll.cs

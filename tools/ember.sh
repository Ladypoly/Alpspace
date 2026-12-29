#!/bin/sh
# joins the slope, light, bend and Ember Bowl tools into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/AlpSlope.cs tools/AlpBuild.cs tools/AlpLight.cs tools/AlpBundle.cs tools/HutBuild.cs tools/AlpBend.cs tools/EmberBuild.cs" && { { echo "using Newtonsoft.Json.Linq;"; grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sed 's/$/;/'; } | sort -u; for f in $F; do grep -vE '^using ' "$f"; done; } > output/EmberAll.cs

#!/bin/sh
# joins what builds Midnight Fair into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/AlpSlope.cs tools/AlpBuild.cs tools/AlpLight.cs tools/AlpBundle.cs tools/HutBuild.cs tools/AlpLog.cs tools/AlpBend.cs tools/FairBuild.cs" && { { echo "using Newtonsoft.Json.Linq;"; grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sed 's/$/;/'; } | sort -u; for f in $F; do grep -vE "^using " "$f"; done; } | sed "/Id = \"midnight_fair\"/s/N = [0-9]*/N = 59/" > output/long_fair/FairAll.cs

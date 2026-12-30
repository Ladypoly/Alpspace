#!/bin/sh
# joins what builds The Frozen Wave into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/AlpSlope.cs tools/AlpBuild.cs tools/AlpLight.cs tools/AlpBundle.cs tools/HutBuild.cs tools/AlpLog.cs tools/WaveBuild.cs" && { grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in $F; do grep -vE '^using ' "$f"; done; } > ${WAVE_ALL:-output/wave/WaveAll.cs}

#!/bin/sh
# joins what builds Runaway Express into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/AlpSlope.cs tools/AlpBuild.cs tools/AlpLight.cs tools/AlpBundle.cs tools/HutBuild.cs tools/AlpLog.cs tools/AlpBend.cs tools/AlpFar.cs tools/RailsBuild.cs" && { grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in $F; do grep -vE '^using ' "$f"; done | sed 's/^    class Picture /    public class Picture /;s/^    static Picture Read(/    public static Picture Read(/'; } > output/RailsAll.cs

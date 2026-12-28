#!/bin/sh
# joins the edge finder into the one file that script run takes
cd "$(dirname "$0")/.." && F="tools/AlpSlope.cs tools/AlpBuild.cs tools/EdgeBuild.cs" && { grep -hE '^using ' $F | tr ';' '\n' | sed 's/^ *//;s/\r//' | grep -E '^using ' | sort -u | sed 's/$/;/'; for f in $F; do grep -vE '^using ' "$f"; done | sed 's/^    static Transform Fresh(/    public static Transform Fresh(/'; } > output/EdgeAll.cs

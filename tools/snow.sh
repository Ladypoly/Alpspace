#!/bin/sh
# tools/SnowBuild.cs's SnowPlan with what it needs, as the one file that script run takes
cd "$(dirname "$0")/.." && sh tools/hutplay.sh && { grep -hE '^using ' output/HutPlayAll.cs; for f in output/HutPlayAll.cs; do grep -vE '^using ' "$f"; done; } > output/SnowAll.cs

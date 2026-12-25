#!/usr/bin/env bash
# The eight later board and ski designs, two tries each, with the same local model as tools/art_generate.sh. tools/gear_art.py packs the chosen ones.
M=${ZIMAGE:-/r/AI/Models/YuE/art/z-image-turbo}; SD=${SDCLI:-/d/AI/Emberframe/runtimes/sd-master-1052-f5df5f8/sd-cli.exe}
mkdir -p output/art/skins
gen(){ for s in $2 $(($2 + 50)); do o=output/art/skins/$1_$s.png; [ -f $o ] || "$SD" --diffusion-model $M/z_image_turbo-Q4_K.gguf --vae $M/ae.safetensors --llm $M/Qwen3-4B-Instruct-2507-Q4_K_M.gguf --cfg-scale 1.0 --steps 8 --diffusion-fa -W 512 -H 1536 --seed $s -o $o -p "$3" >/dev/null 2>&1; echo "$1 $s $([ -f $o ] && echo done || echo FAILED)"; done; }
B="Very tall narrow full bleed graphic artwork, the picture runs to every edge, bold vector shapes, thick outlines, extreme sports style of the early 2000s, high contrast, no frame, no border, no white margin, no text, no letters"
gen cow 5 "A cheeky brown and white alpine cow with a huge golden cowbell and a crown of alpine flowers, standing upright, pattern of red and white edelweiss flowers behind it, turquoise background. $B"
gen marmot 6 "A laughing marmot in ski goggles surfing down on an avalanche of white snow, orange and teal zigzag stripes behind it. $B"
gen wolf 7 "A howling wolf made of sharp angular shards in icy blue and white, big full moon above, dark navy pine forest below, hot red lightning. $B"
gen koi 8 "A wide wall of cracked black volcanic rock with glowing orange lava veins filling the whole rectangular picture from the left edge to the right edge, one big koi fish of glowing orange lava swimming upwards in front of it, sparks and flames. $B"
gen fox 9 "A nine tailed white arctic fox leaping, tails flowing like ribbons in pink, violet and cyan, dark violet starry background. $B"
gen ibex 10 "A mighty ibex with enormous curved golden horns, white lightning bolts, electric blue and black storm clouds. $B"
gen whale 11 "A giant humpback whale swimming upwards through a galaxy of stars and planets, nebula in teal, magenta and deep blue. $B"
gen stag 12 "A majestic stag with antlers growing into green and violet northern lights, dark mountain silhouettes below, emerald and violet colours. $B"

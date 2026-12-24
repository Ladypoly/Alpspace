#!/usr/bin/env bash
# Local art with stable-diffusion.cpp and Z-Image Turbo (Apache-2.0). Usage: tools/art_generate.sh
M=${ZIMAGE:-/r/AI/Models/YuE/art/z-image-turbo}; SD=${SDCLI:-/d/AI/Emberframe/runtimes/sd-master-1052-f5df5f8/sd-cli.exe}
gen(){ [ -f output/art/$1.png ] || "$SD" --diffusion-model $M/z_image_turbo-Q4_K.gguf --vae $M/ae.safetensors --llm $M/Qwen3-4B-Instruct-2507-Q4_K_M.gguf --cfg-scale 1.0 --steps 8 --diffusion-fa -W $2 -H $3 --seed $4 -o output/art/$1.png -p "$5" >/dev/null 2>&1; echo "$1 done"; }
R="Wide panorama of a jagged snow covered alpine mountain range at golden hour, warm orange sunlight on the snow faces, deep blue shadows, crisp stylized video game background painting, layered ridges, valley mist at the bottom, plain clear pale sky above, no people, no text"
gen range_a 2048 640 11 "$R"
gen range_b 2048 640 27 "$R, needle sharp dolomite rock towers"
gen range_c 2048 640 35 "$R, one huge pyramid peak like the Matterhorn left of the middle, glacier"
gen range_d 2048 640 58 "$R, broad distant low ridges fading into haze"
T="on a plain solid bright magenta background, full object visible, centered, stylized realistic video game asset, warm golden sunlight from the right, blue shadow on the left, no ground, no text"
gen tree_a 768 1152 3 "One tall slender alpine spruce tree with thick heavy snow on every branch, $T"
gen tree_b 768 1152 8 "One broad old fir tree with heavy snow load on drooping branches, dark green needles visible, $T"
gen tree_c 768 1152 14 "One small bushy young spruce tree covered in snow, $T"
B="flat graphic design print artwork, bold vector shapes, thick outlines, extreme sports style of the early 2000s, high contrast, fills the whole image, no text, no letters"
gen board_race 512 1536 5 "Vertical snowboard top sheet artwork, a red dragon made of flames racing downward, black and white checker pattern, $B"
gen board_trick 512 1536 6 "Vertical snowboard top sheet artwork, a wild yellow yeti with sunglasses and stars, purple background, $B"
gen board_free 512 1536 7 "Vertical snowboard top sheet artwork, blue mountains, ocean wave of snow and a rising sun, cyan and orange, $B"
gen board_gold 512 1536 9 "Vertical snowboard top sheet artwork, golden phoenix with magenta lightning on black, $B"
P="vintage ski travel poster illustration, screen print, few flat colours, no text, no letters"
gen poster_a 768 1024 21 "A skier leaping over a red cable car above snowy alps, $P"
gen poster_b 768 1024 22 "A snowboarder upside down over a mountain village at sunset, $P"
gen snow_detail 1024 1024 31 "Top down seamless texture of wind packed fresh powder snow with fine ripples, even soft light, uniform, pale, no objects"
gen cloud_sea 2048 640 41 "Wide panorama of a sea of clouds seen from above at golden hour, soft fluffy cloud tops lit warm pink and orange, blue shadows, plain clear sky above, no mountains, stylized video game background painting"

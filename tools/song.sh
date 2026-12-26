# a song for the jukebox and the rides: mp3 160k at -14 LUFS, no metadata but the title. tools/song.sh "<file.wav>" "<Title>" <name-in-small-letters> -> output/songs/<name>.mp3
one() { f="$1"; t="$2"; o="output/songs/$3.mp3"
j=$(ffmpeg -nostats -hide_banner -i "$f" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'); v() { echo "$j" | grep "\"$1\"" | cut -d'"' -f4; }
echo "$t: $(v input_i) LUFS peak $(v input_tp) range $(v input_lra)"
ffmpeg -nostats -v error -y -i "$f" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true" -ar 48000 -map 0:a -map_metadata -1 -metadata title="$t" -c:a libmp3lame -b:a 160k "$o"; ls -l "$o" | awk '{print $5,$9}'; ffmpeg -nostats -hide_banner -i "$o" -af silencedetect=n=-45dB:d=.6 -f null - 2>&1 | grep -a silence_ | tr '\n' ' '; echo; }
mkdir -p output/songs; one "$1" "$2" "$3"

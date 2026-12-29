#!/bin/sh
# Size copies of existing renders for responsive delivery. No crop or colour grade.
set -eu
cd "$(dirname "$0")/../PROJECT_UCL"
mkdir -p guide/stills
encode_web_asset() {
    input=$1
    filename=$2
    width=$3
    quality=$4
    "${FFMPEG:-ffmpeg}" -nostdin -loglevel error -y -i "$input" -map_metadata -1 -frames:v 1 \
      -vf "scale='min($width,iw)':-2:flags=lanczos" -pix_fmt yuv420p \
      -c:v libwebp -quality "$quality" -compression_level 5 "guide/stills/$filename.webp"
}
for name in quad stair theatre light east; do
    encode_web_asset "stills/$name.jpg" "$name-thumb" 216 83
    encode_web_asset "stills/$name.jpg" "$name-sm" 928 87
    encode_web_asset "stills/$name.jpg" "$name-lg" 1792 89
done
encode_web_asset '20_London/tests/Prints17/3101-C.png' bentham-thumb 216 83
encode_web_asset stills/house.jpg house 1200 84
encode_web_asset stills/dusk.jpg dusk 1200 84
encode_web_asset stills/aerial.jpg aerial 1280 85

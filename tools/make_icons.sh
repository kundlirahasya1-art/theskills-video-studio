#!/usr/bin/env bash
# Asli social icons: npm `simple-icons` (CC0) -> rsvg-convert PNG. Haath se draw nahi.
# Chalao: bash tools/make_icons.sh   (npm + rsvg-convert chahiye; network sirf npm registry tak)
set -e
OUT="$(cd "$(dirname "$0")/.." && pwd)/brands/assets/icons"; mkdir -p "$OUT"
T="$(mktemp -d)"; cd "$T"; npm install simple-icons --no-save --silent
I=node_modules/simple-icons/icons
for p in "facebook 1877F2" "instagram E1306C" "youtube FF0000"; do
  set -- $p; sed "s/<svg /<svg fill=\"#$2\" /" "$I/$1.svg" > "$1_c.svg"
  rsvg-convert -w 400 -h 400 "$1_c.svg" -o "$OUT/$1.png"
done
echo "Icons ban gaye: $OUT"

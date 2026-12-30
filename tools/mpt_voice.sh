#!/bin/bash
# Free Hindi voiceover via MoneyPrinterTurbo's edge-tts, saved for Verma Studio Editor (vs.py).
# Usage: bash tools/mpt_voice.sh <name> <madhur|swara> "<Hindi text>"   (or a .txt file instead of text)
# Output: input/voice/<name>.mp3  -> then: python3 vs.py reel --clips ... --voice input/voice/<name>.mp3 --music <mp3>
# Runs from the Mac's own Terminal (needs internet to Microsoft's free voice service).
set -e
NAME="$1"; WHO="$2"; TEXT="$3"
if [ -z "$NAME" ] || [ -z "$WHO" ] || [ -z "$TEXT" ]; then
  echo 'Use: bash tools/mpt_voice.sh <name> <madhur|swara> "<Hindi text or file.txt>"'; exit 1; fi
case "$WHO" in
  madhur) VOICE=hi-IN-MadhurNeural ;;
  swara)  VOICE=hi-IN-SwaraNeural ;;
  *) echo "Awaaz: madhur (aadmi) ya swara (aurat)"; exit 1 ;;
esac
HERE="$(cd "$(dirname "$0")/.." && pwd)"
MPT="${MPT_DIR:-$HOME/Desktop/MoneyPrinterTurbo}"
TTS="$MPT/.venv/bin/edge-tts"
[ -x "$TTS" ] || { echo "edge-tts nahi mila: $TTS (MoneyPrinterTurbo setup dekho)"; exit 1; }
mkdir -p "$HERE/input/voice"
OUT="$HERE/input/voice/$NAME.mp3"
if [ -f "$TEXT" ]; then "$TTS" --voice "$VOICE" --file "$TEXT" --write-media "$OUT"
else "$TTS" --voice "$VOICE" --text "$TEXT" --write-media "$OUT"; fi
echo "Awaaz ban gayi: input/voice/$NAME.mp3"
echo "Music ke liye: $MPT/resource/songs/ (29 tracks; license pakka nahi, kamai wali video se pehle check)"

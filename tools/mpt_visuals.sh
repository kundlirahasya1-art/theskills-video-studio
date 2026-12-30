#!/usr/bin/env bash
# Visuals from MoneyPrinterTurbo (MIT, github.com/harry0703/MoneyPrinterTurbo), editing stays in Verma Studio Editor.
# Downloads free stock video clips (Pexels by default) that match search words, then copies them to
# input/stock/<name>/ so `python3 vs.py reel --clips input/stock/<name>/*.mp4 ...` can edit them.
#
# Use (from ~/Desktop/theskills-video-studio, in the Mac's Terminal):
#   bash tools/mpt_visuals.sh <name> "<search words, comma separated, English>" [9:16|16:9] [seconds]
# Example:
#   bash tools/mpt_visuals.sh parchhai_p1 "old haveli at night, narrow lane rain, candle flicker, foggy street" 9:16 50
#
# Needs once: MoneyPrinterTurbo set up at ~/Desktop/MoneyPrinterTurbo with a free Pexels key in its config.toml
# (see docs/moneyprinter-visuals.md). This script never asks for or prints any key.
set -euo pipefail
NAME="${1:?name chahiye, jaise parchhai_p1}"
TERMS="${2:?search words chahiye (English, comma se alag)}"
ASPECT="${3:-9:16}"
SECS="${4:-50}"
MPT="${MPT_DIR:-$HOME/Desktop/MoneyPrinterTurbo}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$HERE/input/stock/$NAME"

[ -d "$MPT" ] || { echo "MoneyPrinterTurbo nahi mila: $MPT (docs/moneyprinter-visuals.md dekho)"; exit 1; }
[ -f "$MPT/config.toml" ] || { echo "$MPT/config.toml nahi mila: setup baaki hai (docs/moneyprinter-visuals.md)"; exit 1; }
case "$NAME" in *[!A-Za-z0-9_-]*) echo "name mein sirf a-z, 0-9, _ ya - rakho"; exit 1;; esac
case "$ASPECT" in 9:16|16:9|1:1) ;; *) echo "aspect 9:16, 16:9 ya 1:1"; exit 1;; esac
case "$SECS" in ''|*[!0-9]*) echo "seconds sirf number"; exit 1;; esac

# A silent script of the right length: no AI script and no AI voice, only clip search.
SCRIPT="$(python3 -c "import sys; print(' '.join(['.']*max(1,int(sys.argv[1])//2)))" "$SECS")"

cd "$MPT"
PY="python3"; [ -x ".venv/bin/python" ] && PY=".venv/bin/python"
# Use whichever free stock source has a key in config.toml (Pexels paused new keys in Dec 2026; Pixabay works).
SRC="${MPT_SOURCE:-$(python3 - <<'PYEOF'
import re
s=open('config.toml').read()
def has(name):
    m=re.search(r'^\s*'+name+r'\s*=\s*\[(.*?)\]', s, re.M|re.S)
    return bool(m and any(k.strip() for k in re.findall(r'"([^"]*)"', m.group(1))))
print('pexels' if has('pexels_api_keys') else 'pixabay' if has('pixabay_api_keys') else '')
PYEOF
)}"
[ -n "$SRC" ] || { echo "config.toml mein Pexels ya Pixabay ki key nahi mili (docs/moneyprinter-visuals.md dekho)"; exit 1; }
case "$SRC" in pexels|pixabay) ;; *) echo "sirf free sources: pexels ya pixabay"; exit 1;; esac
echo "Source: $SRC"
mkdir -p "$HERE/input/stock"
LOG="$HERE/input/stock/_last_mpt.log"
set +e
"$PY" cli.py --video-script "$SCRIPT" --video-terms "$TERMS" --video-source "$SRC" \
      --video-aspect "$ASPECT" --voice-name no-voice --stop-at materials >"$LOG.out" 2>"$LOG"
CODE=$?
set -e
RES="$(tail -1 "$LOG.out" 2>/dev/null || true)"
if [ "$CODE" -ne 0 ] && [ -z "$RES" ]; then
  echo "MoneyPrinterTurbo ruk gaya (code $CODE). Aakhri lines:"; tail -15 "$LOG" | grep -viE "key|token|secret" || true
  echo "Poora log: $LOG"; exit 1
fi
# The CLI prints one JSON line; at --stop-at materials it holds "materials": [clip paths] (and the task id).
LIST="$(printf '%s' "$RES" | python3 -c "
import json,sys
d=json.load(sys.stdin)
r=d.get('result',d)
for p in (r.get('materials') or d.get('materials') or []): print(p)
" 2>/dev/null || true)"
[ -n "$LIST" ] || { echo "MoneyPrinterTurbo se clips nahi aaye. Jawab: ${RES:0:400}"; exit 1; }

mkdir -p "$OUT"
n=0
while IFS= read -r f; do
  [ -n "$f" ] || continue
  case "$f" in /*) ;; *) f="$MPT/$f";; esac
  [ -f "$f" ] || continue
  n=$((n+1)); cp "$f" "$OUT/$(printf '%s_%02d.mp4' "$NAME" "$n")"
done <<< "$LIST"
[ "$n" -gt 0 ] || { echo "Clips ki list aayi par files nahi mili. Jawab: ${RES:0:400}"; exit 1; }
echo "Ho gaya: $n clips -> $OUT"
echo "License: Pexels clips free hain; asli insaan/brand wale clips mein dhyaan rakho. Sources: $MPT/storage/tasks/"
echo "Agla step: python3 vs.py reel --clips $OUT/*.mp4 --voice <voice.mp3> --captions <captions.txt> --karaoke --music <mood.mp3>"

#!/usr/bin/env python3
"""Optional: faster-whisper se asli word timestamps (free, local, koi API/paid key nahi).

Install (sirf agar chahiye):   pip3 install faster-whisper
Chalao:
  python3 tools/whisper_srt.py input/voice.mp3 --lang hi --model small --out output/voice
Banata hai:
  output/voice.words.json   -> vs.py build --words output/voice.words.json   (karaoke captions asli timing par)
  output/voice.srt          -> vs.py reel/slideshow --captions output/voice.srt
faster-whisper install nahi hai to ye saaf bata deta hai; build tab text-length wale andaze par hi chalta rahega.
Pehli baar model download hota hai (internet chahiye, ek hi baar).
Hindi mein kabhi kabhi shabd galat aate hain: words.json / .srt ko text editor mein theek kar lo.
"""
import argparse, json, sys
from pathlib import Path


def _srt_t(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--lang", default="hi")
    ap.add_argument("--model", default="small", help="tiny/base/small/medium (Hindi ke liye small ya medium)")
    ap.add_argument("--out", help="output prefix (default: audio ke naam par)")
    ap.add_argument("--words-per-line", type=int, default=5)
    a = ap.parse_args()
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper install nahi hai (optional). Chahiye to:  pip3 install faster-whisper\n"
                 "Bina iske bhi build chalta hai (captions ki timing text ki lambai se andaza hogi).")
    if not Path(a.audio).exists():
        sys.exit(f"Audio nahi mila: {a.audio}")
    out = Path(a.out) if a.out else Path(a.audio).with_suffix("")
    out.parent.mkdir(parents=True, exist_ok=True)
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, info = model.transcribe(a.audio, language=a.lang, word_timestamps=True, vad_filter=True)
    words = []
    for sg in segs:
        for w in (sg.words or []):
            t = w.word.strip()
            if t:
                words.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
    Path(f"{out}.words.json").write_text(json.dumps({"lang": a.lang, "words": words}, ensure_ascii=False, indent=1), encoding="utf-8")
    lines, n = [], a.words_per_line
    for i in range(0, len(words), n):
        c = words[i:i + n]
        lines.append(f"{len(lines)+1}\n{_srt_t(c[0]['s'])} --> {_srt_t(c[-1]['e'])}\n{' '.join(x['w'] for x in c)}\n")
    Path(f"{out}.srt").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(words)} shabd -> {out}.words.json, {out}.srt")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Optional fallback awaaz: edge-tts (free, koi key nahi), jab ElevenLabs Aarav ka download block ho.

Install (sirf agar chahiye):  pip3 install edge-tts
Chalao:
  python3 tools/edge_tts_voice.py input/script.txt --out input/voice.mp3
  python3 tools/edge_tts_voice.py "गुरु ज्ञान का कारक है" --out input/voice.mp3 --rate -5%
Default voice: hi-IN-MadhurNeural (aadmi ki Hindi awaaz). Doosri: --voice hi-IN-SwaraNeural.
Saath mein .srt bhi banta hai (edge-tts ki apni sentence timing).

Dhyan rakho (honest):
 * Ye Microsoft ki online Edge-read-aloud service use karta hai (unofficial, free). Kabhi bhi band/badal sakti hai; internet chahiye.
 * Awaaz Aarav jaisi nahi hogi. Brand ki asli awaaz ElevenLabs Aarav hi hai; ye sirf plan-B hai.
 * Koi asli insaan ki awaaz copy/clone nahi karni (deepfake mana).
"""
import argparse, asyncio, sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", help="text ya .txt file ka path")
    ap.add_argument("--out", default="input/voice.mp3")
    ap.add_argument("--voice", default="hi-IN-MadhurNeural")
    ap.add_argument("--rate", default="+0%", help="speed, jaise -5%% ya +10%%. Default natural.")
    a = ap.parse_args()
    try:
        import edge_tts
    except ImportError:
        sys.exit("edge-tts install nahi hai (optional). Chahiye to:  pip3 install edge-tts")
    p = Path(a.text)
    text = p.read_text(encoding="utf-8") if p.exists() else a.text
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)

    async def run():
        com = edge_tts.Communicate(text, a.voice, rate=a.rate)
        sub = edge_tts.SubMaker()
        with open(out, "wb") as f:
            async for ch in com.stream():
                if ch["type"] == "audio":
                    f.write(ch["data"])
                elif ch["type"] in ("WordBoundary", "SentenceBoundary"):
                    sub.feed(ch)
        out.with_suffix(".srt").write_text(sub.get_srt(), encoding="utf-8")

    try:
        asyncio.run(run())
    except Exception as e:
        sys.exit(f"edge-tts fail: {e}\n(Service block/offline ho sakti hai. Plan-C: ElevenLabs mp3 ko khud Downloads se input/ mein daalo.)")
    print(f"Awaaz ban gayi: {out} (+ {out.with_suffix('.srt')})")


if __name__ == "__main__":
    main()

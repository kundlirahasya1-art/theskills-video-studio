# Visuals from MoneyPrinterTurbo, editing in Verma Studio Editor (Mohit, 30 Dec 2026)

**Rule:** MoneyPrinterTurbo (MIT, `github.com/harry0703/MoneyPrinterTurbo`) is used **only to fetch visuals**
(free stock video clips by search words). Script = Jerry. Voice = ElevenLabs (or our own later).
**All editing (cut, captions, logo, music, transitions, end card) = Verma Studio Editor.** Do not publish
MoneyPrinterTurbo's own finished videos: one-click template videos risk YouTube's "inauthentic content" rule.

## One-time setup on the Mac (Mohit, about 10 minutes, free)
1. Free Pexels API key: pexels.com/api → sign up → copy the key. (Never send it in chat.)
2. In the Mac's **Terminal**:
   ```bash
   cd ~/Desktop
   git clone https://github.com/harry0703/MoneyPrinterTurbo.git
   cd MoneyPrinterTurbo
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   cp config.example.toml config.toml
   open -e config.toml     # find  pexels_api_keys = []  and write  pexels_api_keys = ["YOUR_KEY"]  then save
   ```
   Needs Python 3.11 or newer (`python3 --version`). If older: install Python 3.11+ from python.org first.

## Every time (one line, Mac Terminal)
```bash
cd ~/Desktop/theskills-video-studio && git pull
bash tools/mpt_visuals.sh parchhai_p1 "old haveli at night, narrow lane rain, candle flicker, foggy street" 9:16 50
```
Clips land in `input/stock/parchhai_p1/`. Then edit with Verma Studio Editor:
```bash
python3 vs.py reel --clips input/stock/parchhai_p1/*.mp4 --voice input/parchhai_p1.mp3 \
  --captions input/parchhai_p1.txt --karaoke --music input/tense.mp3 --transition fade --preset cinematic
```

## When to use stock clips vs our AI photos
| Need | Use |
|---|---|
| Same characters across parts (Viraj, Monika...) | `vs.py image` (our AI photos, same faces) |
| Atmosphere / B-roll: rain, fog, city lanes, candles, sky, crowds | MoneyPrinterTurbo stock clips |
| Mix both | clips for mood + photos for characters, joined in `vs.py build` / `reel` |

## Care
- Pexels/Pixabay clips have their own licence: fine for normal use, but avoid clips that show a recognisable
  brand or a real person in a way that suggests they are part of our story.
- MoneyPrinterTurbo also has **paid** AI video sources (Seedance, WaveSpeed, Aigei...). Never use a paid source
  without Mohit's yes; our wrapper only uses Pexels.
- Claude's cloud shell and the Mac bridge shell cannot reach Pexels, so this runs from the Mac's Terminal.

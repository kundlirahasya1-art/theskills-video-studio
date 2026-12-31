# Visuals from MoneyPrinterTurbo, editing in Verma Studio Editor (Mohit, 30 Dec 2026)

**Rule:** MoneyPrinterTurbo (MIT, `github.com/harry0703/MoneyPrinterTurbo`) is used **only to fetch visuals**
(free stock video clips by search words). Script = Jerry. Voice = ElevenLabs (or our own later).
**All editing (cut, captions, logo, music, transitions, end card) = Verma Studio Editor.** Do not publish
MoneyPrinterTurbo's own finished videos: one-click template videos risk YouTube's "inauthentic content" rule.

## One-time setup on the Mac (Mohit, about 10 minutes, free)
1. Free stock key (never send it in chat):
   - **Pixabay** (use this): sign in at pixabay.com, open pixabay.com/api/docs/ and copy "Your API key" (shown in the Parameters table). Put it as `pixabay_api_keys = ["KEY"]`.
   - Pexels paused new API keys (seen 30 Dec 2026: "New API key issuance is currently paused"). If you already have a Pexels key, `pexels_api_keys = ["KEY"]` also works.
2. In the Mac's **Terminal**:
   ```bash
   cd ~/Desktop
   git clone https://github.com/harry0703/MoneyPrinterTurbo.git
   cd MoneyPrinterTurbo
   python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
   cp config.example.toml config.toml
   open -e config.toml     # find  pixabay_api_keys = []  and write  pixabay_api_keys = ["YOUR_KEY"]  then save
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
  without Mohit's yes; our wrapper only uses Pexels or Pixabay (free).
- Claude's cloud shell and the Mac bridge shell cannot reach Pexels/Pixabay, so this runs from the Mac's Terminal.

## Voice + music from MoneyPrinterTurbo (30 Dec 2026)
> **31 Dec 2026 update (Mohit):** MoneyPrinterTurbo ki awaaz (Madhur/Swara) ab use nahi karni. Awaaz app se (ElevenLabs), AI clips/photos Gemini se, MoneyPrinterTurbo sirf graphics/effects/stock clips ke liye. Neeche ka `mpt_voice.sh` sirf tab jab Mohit khud maange.

One setup, three parts: **MoneyPrinterTurbo** brings free clips + free voice, **FFmpeg** does the cutting/mixing,
**Verma Studio Editor (vs.py)** does all editing (captions, brand, hook/CTA, music ducking).
```
bash tools/mpt_visuals.sh night_city "sunset sky, city night" 9:16 15     # clips  -> input/stock/night_city/
bash tools/mpt_voice.sh intro swara "हर शाम एक नया मौका है..."             # voice  -> input/voice/intro.mp3
python3 vs.py reel --clips input/stock/night_city/*.mp4 --voice input/voice/intro.mp3 \
  --music ~/Desktop/MoneyPrinterTurbo/resource/songs/output003.mp3 --captions script.txt --brand theskills --aspect 9:16
```
- Voices: `madhur` (male, hi-IN-MadhurNeural) or `swara` (female, hi-IN-SwaraNeural). Free Microsoft Edge voices,
  not an official licence: fine for tests; check before a monetised channel. No default is fixed yet (Mohit to decide).
- Write the voice text in Devanagari: it sounds more natural than Roman Hinglish.
- Music tracks in `resource/songs/` (29): licence not confirmed. Horror/romantic sound effects: free from Pixabay
  Audio (download by hand for now).
- First test, 30 Dec 2026: 1 Pixabay clip + Madhur/Swara voice + music → 14 sec sample, worked.

## Background sounds library (31 Dec 2026)
On Mohit's Mac: `input/sounds/<mood>/` (not in git; list + licence in `input/sounds/SOURCES.md`).
Moods: horror, suspense, romantic, emotional, happy, devotional (3 each) + sfx (whoosh x2, heartbeat, door creak,
rain+thunder). All from Pixabay, free licence, and each page was checked to NOT say "Content ID Registered"
(most Pixabay *music* is Content ID registered and can get a YouTube claim, so prefer these files or check the page).
Use: `--music input/sounds/horror/horror_02_horror-trailer.mp3` (vs.py ducks it under the voice).
Prefer these over `MoneyPrinterTurbo/resource/songs/` (licence unknown).

### More added later on 31 Dec 2026
- New moods: mystery, epic, motivational, calm, comedy (3 each, comedy 2). `--mood mystery` etc.
- `songs/` (5): free Hindi/Indian songs with vocals, several are AI-made on Pixabay. Content ID checked. Use as
  `--mood songs:3` or `--music input/sounds/songs/<file>`; keep voiceover off or very short over a vocal song.
- `sfx/` now 21: whoosh/swoosh, boom impact, riser, pop, ding, camera shutter, typing, footsteps, wind, applause,
  evil laugh, ghost whisper, scream, clock ticking, glitch, magic sparkle, heartbeat, door creak, rain+thunder.
- **Visual effects overlays** (videos): `input/effects/<type>/` = lightleak, filmgrain, particles, smoke, bokeh,
  sparks, rain (2 each). List: `input/effects/SOURCES.md`. Not wired into vs.py yet (Mohit dislikes CapCut-style
  effects: use lightly, only when the scene needs it). One-off ffmpeg example (light leak on a finished video):
  `ffmpeg -i in.mp4 -stream_loop -1 -i input/effects/lightleak/<file>.mp4 -filter_complex "[1:v]scale=1080:1920,format=gbrp[o];[0:v]format=gbrp[b];[b][o]blend=all_mode=screen:shortest=1,format=yuv420p" -c:a copy out.mp4`

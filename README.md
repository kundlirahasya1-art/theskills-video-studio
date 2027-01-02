# Verma Studio Editor
*(the repo/folder name stays `theskills-video-studio` — do not change the clone/git links; Mohit simply calls it "Verma Studio Editor" so it is easy to remember)*

Free video maker for **KundliRahasya, EasyMeds, TheSkills**. FFmpeg + Python only (no pip install, no credits).
Runs on Mohit's Mac / with Claude.

**29 Dec 2026 upgrade (Mohit, voice):** the `slideshow` Ken Burns zoom is now subject-aware by default (it pulls a little
towards wherever a "subject" is detected in the photo — not the old straight-centre zoom), moves smoothly with
ease-in/out, and adds light film grain + a breathing vignette so a still photo "feels like video", not CapCut-style
sticker effects (Mohit does not like those). For the old behaviour, add the `--plain` flag.
There is also a new `--grade natural` — light white balance/contrast, with no stylised tint (different from
warm/cinema/bright/punch). The plan for making a talking head (lip-sync + head motion) from a photo is in
`docs/photo-animation-plan.md` — that will be a separate set-up, apart from this tool.

**29 Dec 2026: AI photo maker (`image`)** — the editor now also makes new photos itself (Cloudflare FLUX, ~45 photos a day
free, andaza). Put the Cloudflare ID/token in `~/.verma-studio.env` once (guide: `docs/ai-images.md`), then:
`python3 vs.py image --prompts input/part1_prompts.txt --style comic --characters "Viraj: ..." --name p1`

## What it does (and what it does not)
**Does (free, any length of video):**
- Photos + voice-over -> slow-zoom video (`slideshow`)
- Joins separate clips into a 9:16 reel (`reel`)
- Videos with big text cards, such as "quote / tip" reels (`textcards`)
- Cuts many short vertical shorts out of a 1-3 hour long video (`shorts`)
- Auto-timed captions from a script (`captions`), music + voice mix, brand colours/font

**Does not:** make moving "hyper-realistic" AI video footage itself (photos can now be made with `image`). That comes from AI tools such as Google Flow / Veo, or
from a real shoot / free stock clips (Pexels, Pixabay). This repo joins them, cuts them and adds captions, which saves
credits (take only a few useful clips from AI; do everything else here).

## Install (Mac, once)
```bash
brew install ffmpeg        # python3 is already on the Mac
git clone <this repo's link> && cd theskills-video-studio
python3 vs.py -h
```

## Everyday work
```bash
# 1) Photos + voice + auto captions (script.txt holds the spoken text)
python3 vs.py slideshow --images input/1.jpg input/2.jpg input/3.jpg \
  --voice input/voice.mp3 --captions input/script.txt --brand kundlirahasya --out output/reel1.mp4

# 2) Join clips + music
python3 vs.py reel --clips input/a.mp4 input/b.mp4 --music input/music.mp3 \
  --captions input/script.txt --brand easymeds --out output/reel2.mp4

# 3) Text cards (each line in the script = one card)
python3 vs.py textcards --script input/cards.txt --voice input/voice.mp3 --brand theskills --out output/tip1.mp4

# 4) Long video -> 20 shorts of 45 sec (blurred background, the whole frame is visible)
python3 vs.py shorts --input input/long.mp4 --seg 45 --count 20 --blur

# 5) SRT only
python3 vs.py captions --script input/script.txt --audio input/voice.mp3 --out output/captions.srt
```
`--aspect 16:9` (YouTube) or `1:1` also work. Default 9:16.

## New: CapCut-like result (build) + web page
**1) One command (`build`)** — a complete branded video from scenes.json: Devanagari animated captions (words light up one by one),
animated on-screen text, transitions, logo + English name chip (top-left), bottom bar (site), end card (subscribe / follow / bell),
audio loudnorm, and a frame check at the end (`*_check/`).
```bash
python3 vs.py build --scenes input/scenes.json --voice input/voice.mp3 --brand kundlirahasya \
  --platform youtube --aspect 16:9 --xfade 0.4 --out output/video.mp4
# to remove an AI watermark: --delogo x=568:y=1126:w=64:h=64   |   music: --music input/music.mp3
```
`scenes.json`: `{"scenes":[{"clip":"a.mp4","text":"on screen","say":"spoken text","sec":8}, ...]}` (clip in the folder next to input/).
Sample: `templates/example-scenes.json`. Ready template: `templates/sarkari-naukri-youtube.json` (20 scenes).
Caption timing is estimated from the text length; for exact timing see `docs/whisper.md`.

**2) Web page ("Mera Video Banao" — Make my video)**
```bash
python3 vs.py web        # then http://127.0.0.1:8765 in the browser
```
Choose a template, drop in the clips together (in name order), add the voice, press "Banao" (Make). It runs only on your computer.

## Brands
`brands/kundlirahasya.json`, `easymeds.json`, `theskills.json`: colours, font, caption size. Change them as you like.
**Hindi captions** need a Devanagari font. `Kohinoor Devanagari` is already on the Mac.
How accurately captions are timed: auto-timing from the script is an estimate. For exact timing see `docs/whisper.md`.

## Long video (1-3 hours)
Give a long voice-over file + lots of photos/clips. FFmpeg has no limit; it just takes time
(a zoom slideshow renders at roughly real-time speed: a 5-min 1080p video in ~5 min, a 1-hour video in ~1 hour; often faster on an Apple-chip Mac). Steps: `docs/long-videos.md`.

## Free routes to hyper-realism (honest)
See `docs/realism.md`.

# build v2 (28 Dec 2026): kya badla

Sab free/open-source. Naya paid API nahi, Blender mein koi badlav nahi. Optional: `faster-whisper`, `edge-tts` (sirf agar chahiye).

| # | Badlav | Kahan |
|---|---|---|
| 1 | `--platform` default ab `none` (Instagram Reels mein beech mein end card kabhi nahi). `youtube` = subscribe/bell card, sirf YouTube ke liye | `vs_build.py` |
| 2 | Alag drawbox/logo/chip passes ki jagah **ek full-frame transparent PNG** (`overlay=0:0`): top-left logo+naam+site, top-right YouTube icon+channel, bottom bar IG left / site center / FB right, **beech khaali** | `vs_overlay.py` |
| 3 | Awaaz: voice par `highpass=f=80` + `loudnorm=I=-12:TP=-1.0:LRA=7`; music par `sidechaincompress` ducking (voice ke time music dabti hai) | `vs_build.py` |
| 4 | Asli word timing: `tools/whisper_srt.py` (optional faster-whisper) -> `words.json` -> `build --words` | `tools/` |
| 5 | ElevenLabs download block ho to plan-B: `tools/edge_tts_voice.py` (hi-IN-MadhurNeural) | `tools/`, `docs/audio-fallback.md` |
| 6 | 7 alag check PNG ki jagah **ek 4x2 QA contact-sheet** (`<out>_qa.png`) + render se pehle ffprobe preflight (clip missing, resolution, fps, duration) | `vs_build.py` |
| 7 | Standing rules lint: "free/मुफ़्त", guarantee, nakli urgency, darr wale shabd, aur bina animated text wala scene -> build ruk jata hai | `vs_build.py` |

## Command
```bash
python3 vs.py build --scenes input/scenes.json --voice input/voice.mp3 --brand kundlirahasya \
  --aspect 9:16 --xfade 0 --out output/reel.mp4
# optional: --music input/music.mp3  --words output/voice.words.json  --platform youtube  --no-qa  --no-strict
```
`--no-strict`: text-less scene sirf warning. Honest-marketing lint ka koi bypass nahi hai.

## Overlay ke liye ek baar
- `rsvg-convert`: Mac `brew install librsvg`.
- Icons already `brands/assets/icons/` mein hain (npm `simple-icons`, CC0). Dobara banane ke liye: `bash tools/make_icons.sh`.
- Brand JSON mein `instagram_handle`, `facebook_handle`, `youtube_name` bharo. Khaali ho to brand ka naam dikhta hai. Handle invent mat karo.
- Logo: brand ka asli PNG (`logo` + `logo_crop`). Khud logo kabhi nahi banana.

## Clips ke liye (Flow/Gemini)
1080x1920, 6-8 sec, natural speed, **bina text/logo ke** (text aur logo yahin lagte hain), beech ka frame saaf. Kisi asli insaan ki shakal/awaaz ki nakal nahi.

## Preflight kya dekhta hai
Missing clip, ffprobe se padh na paye, `< aadhi` resolution (error), resolution mismatch / ajeeb fps / chhoti clip jo dohrayegi / landscape clip / voice scenes se lambi / Devanagari font nahi (warning).

## Honest limits
- `whisper_srt.py` aur `edge_tts_voice.py` yahan ke sandbox mein sirf import/API check tak test hue (model download aur Microsoft service yahan block hain). Mac par pehli baar chalakar dekho.
- QA sheet 8 frames hai, har frame nahi. Beech khaali hai ya nahi, aankh se dekhna hai.
- Lint regex shabdon par chalta hai; naye shabd `BANNED` list (`vs_build.py`) mein jodo.

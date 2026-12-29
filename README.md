# Verma Studio Editor
*(repo/folder ka naam `theskills-video-studio` hi rahega — clone/git links mat badalna, bas Mohit isko "Verma Studio Editor" bolenge taaki yaad rahe)*

Free video maker for **KundliRahasya, EasyMeds, TheSkills**. Sirf FFmpeg + Python (koi pip install nahi, koi credit nahi).
Mohit ke Mac par / Claude ke saath chalta hai.

**29 Dec 2026 upgrade (Mohit, voice):** `slideshow` ka Ken-Burns zoom ab by default subject-aware hai (jahan photo mein
"subject" detect hota hai usi taraf thoda zoom khinchta hai — purana seedha-center zoom nahi), ease-in/out se smooth
move karta hai, aur halka film-grain + saans leta vignette daalta hai taaki khadi photo "video jaisi" lage, CapCut
jaise sticker-effects nahi (Mohit ko wo pasand nahi). Purana wala chahiye to `--plain` flag lagao.
Naya `--grade natural` bhi hai — halka white-balance/contrast, bina kisi stylized tint ke (warm/cinema/bright/punch
se alag). Photo se talking-head (lip-sync + head motion) banane ka plan `docs/photo-animation-plan.md` mein hai —
ye isi tool se alag, separate setup hoga.

**29 Dec 2026: AI photo maker (`image`)** — ab editor khud nayi photos bhi banata hai (Cloudflare FLUX, roz ~45 photos
free, andaza). Ek baar Cloudflare ID/token `~/.verma-studio.env` mein daalo (guide: `docs/ai-images.md`), phir:
`python3 vs.py image --prompts input/part1_prompts.txt --style comic --characters "Viraj: ..." --name p1`

## Ye kya karta hai (aur kya nahi)
**Karta hai (free, kitni bhi lambi video):**
- Photos + voice-over -> slow-zoom wali video (`slideshow`)
- Alag-alag clips jodkar 9:16 reel (`reel`)
- Bade text cards wali video, jaise "quote / tip" reels (`textcards`)
- 1-3 ghante ki lambi video se kai chhote vertical shorts kaatna (`shorts`)
- Script se auto-timed captions (`captions`), music + voice mix, brand ke rang/font

**Nahi karta:** chalti hui "hyper-realistic" AI video footage khud nahi banata (photos ab `image` se ban jaati hain). Wo Google Flow / Veo jaise AI tools ya
asli shoot / free stock clips (Pexels, Pixabay) se aati hai. Ye repo unhe jodta, kaat-ta, caption lagata hai, isse
credit bachte hain (AI se sirf kuch kaam ki clips lo, baaki sab yahan).

## Install (Mac, ek baar)
```bash
brew install ffmpeg        # python3 Mac me pehle se hota hai
git clone <is repo ka link> && cd theskills-video-studio
python3 vs.py -h
```

## Roz ka kaam
```bash
# 1) Photos + voice + auto captions (script.txt me bolne wala text)
python3 vs.py slideshow --images input/1.jpg input/2.jpg input/3.jpg \
  --voice input/voice.mp3 --captions input/script.txt --brand kundlirahasya --out output/reel1.mp4

# 2) Clips jodo + music
python3 vs.py reel --clips input/a.mp4 input/b.mp4 --music input/music.mp3 \
  --captions input/script.txt --brand easymeds --out output/reel2.mp4

# 3) Text cards (script me har line = ek card)
python3 vs.py textcards --script input/cards.txt --voice input/voice.mp3 --brand theskills --out output/tip1.mp4

# 4) Lambi video -> 45 sec ke 20 shorts (blur background, poori frame dikhti hai)
python3 vs.py shorts --input input/long.mp4 --seg 45 --count 20 --blur

# 5) Sirf SRT chahiye
python3 vs.py captions --script input/script.txt --audio input/voice.mp3 --out output/captions.srt
```
`--aspect 16:9` (YouTube) ya `1:1` bhi chalta hai. Default 9:16.

## Naya: CapCut jaisa nateeja (build) + web page
**1) Ek command (`build`)** — scenes.json se poora branded video: Devanagari animated captions (shabd ek-ek chamakte hain),
animated screen-text, transitions, logo + English naam chip (top-left), bottom bar (site), end card (subscribe / follow / bell),
awaaz loudnorm, aur aakhir mein frame check (`*_check/`).
```bash
python3 vs.py build --scenes input/scenes.json --voice input/voice.mp3 --brand kundlirahasya \
  --platform youtube --aspect 16:9 --xfade 0.4 --out output/video.mp4
# AI watermark hatana ho: --delogo x=568:y=1126:w=64:h=64   |   music: --music input/music.mp3
```
`scenes.json`: `{"scenes":[{"clip":"a.mp4","text":"screen par","say":"bolne wala text","sec":8}, ...]}` (clip input/ke saath wale folder mein).
Namuna: `templates/example-scenes.json`. Tayyar template: `templates/sarkari-naukri-youtube.json` (20 scenes).
Captions ki timing text ki lambai se andaza hai; pakki timing ke liye `docs/whisper.md`.

**2) Web page ("Mera Video Banao")**
```bash
python3 vs.py web        # phir browser mein http://127.0.0.1:8765
```
Template chuno, clips ek saath daalo (naam ke order mein), awaaz daalo, "Banao". Sirf aapke computer par chalta hai.

## Brands
`brands/kundlirahasya.json`, `easymeds.json`, `theskills.json`: rang, font, caption size. Apne hisaab se badlo.
**Hindi captions** ke liye Devanagari font chahiye. Mac par `Kohinoor Devanagari` pehle se hota hai.
Captions kitni sahi timing me aayengi: script se auto-timing andaaza hai. Pakki timing ke liye `docs/whisper.md`.

## Lambi video (1-3 ghante)
Voice-over ki lambi file + bahut saari photos/clips do. FFmpeg ko koi limit nahi, bas time lagta hai
(zoom wali slideshow lagbhag real-time speed se banti hai: 5 min ki 1080p video ~5 min me. 1 ghante ki video ~1 ghanta; Apple chip Mac par aksar tez). Steps: `docs/long-videos.md`.

## Free hyper-realistic ke raaste (honest)
Dekho `docs/realism.md`.

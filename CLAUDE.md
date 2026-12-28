# Claude ke liye niyam (is repo me)

- Ye FFmpeg + Python (sirf standard library) ka video toolkit hai. Naya package install mat karo, network band ho sakta hai.
- Sab kaam `vs.py` ke subcommands se: slideshow, reel, textcards, shorts, captions. Pehle `python3 vs.py -h`.
- Mohit ki input files `input/` me, output `output/` me. `input/` aur `output/` git me nahi jaate (.gitignore).
- Brand ka naam: kundlirahasya, easymeds, theskills (brands/*.json). Rang/font wahin se.
- Test pehle chhota (60 sec) phir poora. Output ka ek frame dekhkar caption ka size/position check karo.
- Hindi captions: Devanagari font chahiye (Mac: Kohinoor Devanagari). Hinglish me bhi chalta hai.
- AI-generated "hyper-realistic" clips yahan nahi banti: unrealistic vaade mat karo (docs/realism.md).
- Kisi asli insaan ki shakal/awaaz ka deepfake mat banao.
- Secrets (API key, token) kabhi file me mat daalo.
- **Reel format template (27 Dec 2026):** `docs/template-ad-insight-explainer.md` — ek reusable "insight explainer" reel structure (talking-head + illustration cutaways + ek authority/statue card), teeno brands (kundlirahasya/easymeds/theskills) ke liye. Jab Mohit "is format mein" ya ek gyan/explainer-type reel maange, pehle ye doc padho.
- **Gemini bhi kaam karta hai (16 Dec 2026 se):** AI se photo/image/clip *generate* karna ho (YouTube ke liye ho ya kisi bhi website ke liye), ye iska kaam nahi hai — ye sirf FFmpeg se existing clips/photos edit karta hai. Wo kaam Mohit ke Kundli Rahasya Google ID (kundlirahasya1@gmail.com) ke Gemini account mein hota hai (pinned chat/skill "suresh"). Agar koi aisa task yahan aaye, Mohit ko bata do ki ye Gemini wali chat mein karna hai.
- **Standing rule (Mohit, 16 Dec 2026) — har video par lagu, koi bhi brand, YouTube ho ya Instagram:**
  1. **Brand ka apna logo asli use karo, khud mat banao.** Pehle brand ke apne repo me dekho (jaise `kundlirahasya` repo ka `brand/kr-video-logo-overlay.png`) — placeholder/invented logo kabhi mat banao.
  2. Logo akela kabhi mat lagao — logo ke saath/neeche channel/brand ka naam bhi likha hona chahiye (top-left par, watermark jagah par).
  3. Jahan bhi clips/photos chal rahi hon, un par kuch na kuch text zaroor dikhna chahiye, aur wo **animated** ho (fade/slide/typing jaisa kuch move/appear kare) — plain static text kabhi mat chhodo.
  4. **Speed default normal/natural** — heavy slow-motion (2x se zyada stretch) sirf tab jab Mohit explicitly bole.
  5. **Social icons (YouTube/Instagram/Facebook) asli downloaded logo se banao, hath se mat draw karo.** Npm package `simple-icons` se official brand-shape+color SVG nikalo, `rsvg-convert` se PNG banao (network allow hai for npm/pip registries):
     ```
     cd /tmp && mkdir sm_icons && cd sm_icons && npm install simple-icons --no-save --silent
     cd node_modules/simple-icons/icons
     sed 's/<svg /<svg fill="#1877F2" /' facebook.svg > facebook_colored.svg   # FB blue
     sed 's/<svg /<svg fill="#E1306C" /' instagram.svg > instagram_colored.svg # IG pink
     sed 's/<svg /<svg fill="#FF0000" /' youtube.svg > youtube_colored.svg    # YT red
     rsvg-convert -w 400 -h 400 facebook_colored.svg -o fb_icon.png   # waisa hi instagram/youtube ke liye
     ```
     Ye official-jaisa shape+color icon deta hai (open-license, "follow us" use ke liye hi bana hai) — isse behtar kabhi mat samjho hath se draw kiya glyph use karna.
  6. **Final approved layout (16 Dec 2026, "Sun in 1st House" video se):**
     - Top-left: brand ka apna logo + naam (e.g. "Kundli Rahasya" + kundlirahasya.com), chhota sa.
     - Top-right: YouTube ka real logo (upar se nikala), neeche channel ka naam.
     - Bottom bar (poori video mein, caption se upar, ~110px): left Instagram icon + page handle, center website naam bada, right Facebook icon + page handle.
     - **Center of frame hamesha clear** — koi overlay beech mein nahi, sirf corners/edges par.
     - Video-wide ek hi full-frame transparent PNG overlay banao (sab elements uss par) aur ek hi ffmpeg `overlay=0:0` pass se poori video par laga do — har element alag-alag overlay karne se behtar.

- **build v2 (28 Dec 2026):** `docs/build-v2.md` padho. `build` ab: default `--platform none`; ek full-frame overlay PNG (`vs_overlay.py`, approved layout, beech khaali); voice `highpass+loudnorm`, music par sidechain ducking; `--words` (optional `tools/whisper_srt.py`); render se pehle ffprobe preflight + honest-marketing lint; aakhir mein ek 4x2 QA contact-sheet (`*_qa.png`) — use dekho, beech khaali aur text/logo sahi hai ya nahi.
- **Awaaz:** pehle ElevenLabs Aarav (Mohit mp3 khud download karta hai). Block ho to `docs/audio-fallback.md` (edge-tts `hi-IN-MadhurNeural`, optional).
- **Max 2 posts/din** (Jinn rule). Instagram par post Mohit khud karta hai; public action sirf uske saaf OK ke baad.
- Sirf free/open-source tools. Naya paid API nahi. Blender ka kuch nahi badla.

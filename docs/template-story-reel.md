# Template: Story Reel (illustrated, speech-bubble style) — 29 Dec 2026

Reference: Mohit ki Instagram screen-recording (AI manhwa-style story reel, "The Rules of Falling for You", ~16K likes).

## Reference ka structure
- 15-20 AI-illustrated panels (same characters har panel mein), 9:16.
- Har panel par comic **speech/thought bubble** + naam ka chhota pink tag (Meera / Ashutosh).
- Kabhi full panel, kabhi **split panel** (upar-neeche 2 images).
- Slow Ken Burns zoom/pan, 2-3 sec per panel, hard cut ya halka fade.
- Awaaz: music/ambience; text hi kahani kehta hai.
- Caption chhota ("Some secrets refuse to stay buried") + series naam + "Watch this series".

## Hamare liye (KundliRahasya / EasyMeds / TheSkills)
1. Kahani/script: 12-18 panels, har panel 1 line (max ~10 words), cliffhanger/curiosity end.
2. Images: Flow (Nano Banana, 9:16, 0 credits). **Characters same rakhne ke liye** pehle ek character-sheet photo banao, har agle prompt mein wahi reference + "same character, same outfit". Chehre asli insaan ke na hon.
3. Edit: `tools/pyar_reel_engine.py` (Python+OpenCV+PIL+ffmpeg) engine ban chuka hai: Ken Burns, grade/vignette/grain/dust, 5 transitions (flash-zoom, push, whip, RGB glitch, iris), animated headline, captions, logo overlay. Story reel ke liye ise generalize karna hai: bubbles (naam-tag ke saath), split panel, panel list JSON se.
4. Honest rules wahi: koi "free", darr, pakka vaada nahi; logo+naam top-left, bar neeche, animated text.

## Engine chalane ke liye
- `npm i @expo-google-fonts/noto-sans-devanagari` (font path script ke upar), `pip: opencv-python-headless pillow numpy`.
- Overlay PNG: `KR_overlay_logo_1080x1920.png`. Render ~6 min/40 sec (2 CPU).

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
- **Gemini bhi kaam karta hai (16 Dec 2026 se):** AI se photo/image/clip *generate* karna ho (YouTube ke liye ho ya kisi bhi website ke liye), ye iska kaam nahi hai — ye sirf FFmpeg se existing clips/photos edit karta hai. Wo kaam Mohit ke Kundli Rahasya Google ID (kundlirahasya1@gmail.com) ke Gemini account mein hota hai (pinned chat/skill "suresh"). Agar koi aisa task yahan aaye, Mohit ko bata do ki ye Gemini wali chat mein karna hai.
- **Standing rule (Mohit, 16 Dec 2026) — har video par lagu, YouTube ho ya Instagram:**
  1. YouTube channel ka logo akela kabhi mat lagao — logo ke neeche channel ka naam bhi likha hona chahiye (logo+naam ek saath, watermark jagah par).
  2. Jahan bhi clips/photos chal rahi hon, un par kuch na kuch text zaroor dikhna chahiye, aur wo **animated** ho (fade/slide/typing jaisa kuch move/appear kare) — plain static text kabhi mat chhodo.

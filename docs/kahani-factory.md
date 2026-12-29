# Kahani Factory: photo se video tak (29 Dec 2026)

Comic-style suspense kahaniyan, 5-6 parts, har part ~50 sec (Instagram Reels, YouTube Shorts, Facebook).
Voice: ElevenLabs. Photos: **Verma Studio Editor ka `image` command (Cloudflare, free)**. Editing: Verma Studio Editor.

## Har part ka tareeka
1. **Script** (Hindi) + har line ke liye ek scene. ~12 scenes = ~50 sec.
2. **Photo prompts** file banao: `input/<story>_p<N>_prompts.txt`, har line ek scene, **English** mein,
   sirf scene ka description (style/kirdaar command khud jodta hai). Text/speech bubble prompt mein mat likho.
3. **Photos** (Mac ke Terminal se, kyunki Claude ke shell se Cloudflare nahi khulta):
   ```bash
   cd ~/Desktop/theskills-video-studio && git pull
   python3 vs.py image --prompts input/<story>_p1_prompts.txt --style horror-comic --name <story>_p1 \
     --characters "<har kirdaar ek line mein: umar, shakal, baal, kapde>"
   ```
   Agle parts mein same chehre ke liye Part 1 ki sabse achhi photo ko `--ref input/ai/<story>_p1_01.jpg` do.
   Photos: `input/ai/`. Ek photo ~210 neurons, roz ~45 free (5:30 AM IST reset).
4. **Video:** voice + photos + karaoke captions + music (mood ke hisaab se), brand logo/naam top-left.
   ```bash
   python3 vs.py slideshow --images input/ai/<story>_p1_*.jpg --voice input/<story>_p1.mp3 \
     --captions input/<story>_p1.txt --karaoke --music input/<mood>.mp3 --preset cinematic --out output/<story>_p1.mp4
   ```
5. Part ke aakhir mein cliffhanger + "Part N+1 jaldi…" card.

## Niyam
- Token/ID sirf Mac ki `~/.verma-studio.env` mein. Chat ya GitHub mein kabhi nahi.
- Asli insaan (celebrity/neta/padosi) ki shakal nahi. Copyright wale characters nahi.
- Darr wali kahani theek hai, par kisi dharm/jaati ka mazaak ya hinsa ka tareeka nahi.
- Kahani Factory ka apna logo ban jaane tak koi nakli logo mat lagao (standing rule 1).

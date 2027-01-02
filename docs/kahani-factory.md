# Kahani Factory: from photo to video (29 Dec 2026)

Comic-style suspense stories, 5-6 parts, each part ~50 sec (Instagram Reels, YouTube Shorts, Facebook).
Voice: ElevenLabs. Photos: **Verma Studio Editor's `image` command (Cloudflare, free)**. Editing: Verma Studio Editor.

## Method for each part
1. **Script** (Hindi) + one scene for each line. ~12 scenes = ~50 sec.
2. Make a **photo prompts** file: `input/<story>_p<N>_prompts.txt`, one scene per line, in **English**,
   only the scene description (the command adds the style and characters itself). Do not write text or speech bubbles in the prompt.
3. **Photos** (from the Mac's Terminal, because Cloudflare does not open from Claude's shell):
   ```bash
   cd ~/Desktop/theskills-video-studio && git pull
   python3 vs.py image --prompts input/<story>_p1_prompts.txt --style horror-comic --name <story>_p1 \
     --characters "<each character on one line: age, face, hair, clothes>"
   ```
   For the same faces in later parts, pass Part 1's best photo as `--ref input/ai/<story>_p1_01.jpg`.
   Photos: `input/ai/`. One photo is ~210 neurons, about 45 free per day (resets at 5:30 AM IST).
4. **Video:** voice + photos + karaoke captions + music (to suit the mood), brand logo/name top-left.
   ```bash
   python3 vs.py slideshow --images input/ai/<story>_p1_*.jpg --voice input/<story>_p1.mp3 \
     --captions input/<story>_p1.txt --karaoke --music input/<mood>.mp3 --preset cinematic --out output/<story>_p1.mp4
   ```
5. At the end of the part, a cliffhanger + a "Part N+1 jaldi…" (Part N+1 coming soon) card.

## Rules
- The token/ID lives only in the Mac's `~/.verma-studio.env`. Never in chat or on GitHub.
- No real person's face (celebrity, politician, neighbour). No copyrighted characters.
- Scary stories are fine, but no mocking of any religion or caste, and no how-to for violence.
- Until Kahani Factory has its own logo, do not use a made-up logo (standing rule 1).

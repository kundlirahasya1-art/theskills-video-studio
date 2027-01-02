# Rules for Claude (in this repo)

**START HERE (2 Jan 2027, every Claude account):** first read `verma-ai-company/docs/START-HERE.md` (clone `kundlirahasya1-art/verma-ai-company` if missing): every repo, skill, agent, plugin, Mac app and account we use.


**LANGUAGE RULE for all output (Mohit, 31 Dec 2026, very important, every project, today's and future ones):**
Mohit may write to Claude in any language or style (Hindi, Punjabi, Hinglish, English, voice notes, slang, even abusive words). That is only how he talks to Claude. **Anything Claude makes for anyone else must be in clean, professional English (British spelling, e.g. "colour", "organisation"; never mixed):** emails, WhatsApp/SMS messages, Excel/Sheets, PPT/Slides, Word/Docs, PDFs, reports, proposals, invoices, website copy, app text, social posts, captions, commit messages and PR text.
- Never put Hindi, Punjabi, Hinglish, slang or abusive words in such material, and never copy Mohit's chat wording into it. Rewrite his idea in polite, correct English.
- Proof-read before sending: spelling, grammar, names, numbers, dates. Draft emails/messages are shown to Mohit before they go out.
- Only exception: content that is meant for a Hindi audience and already exists in Hindi (e.g. the Hindi version of a site, Hindi reel captions/voiceover), and only when Mohit asks for Hindi for that piece. Even then: correct standard Hindi, no slang.
- Chat replies to Mohit himself can stay in simple Hinglish (his reading language).
- New project or repo: copy this rule into its CLAUDE.md on day one.


- Mohit calls this **"Verma Studio Editor"** (since 29 Dec 2026) — the folder/repo name stays `theskills-video-studio`
  (git clone links are built from it; do not change it); only the banner/README display name is "Verma Studio Editor".
- This is an FFmpeg + Python (standard library only) video toolkit. Do not install new packages; the network may be off.
- The `slideshow` Ken Burns zoom is now subject-aware + grain/vignette by default (29 Dec 2026, Mohit asked for it on a voice
  call) — `_bbox_centroid` (already present, pure ffmpeg, no pip install) decides the zoom centre;
  `--plain` brings back the old straight-centre one. Mohit does not like CapCut-style sticker/filter effects
  (he strongly disliked them) — remember this before adding any new "effect".
- **Zoom shake FIX (31 Dec 2026, Mohit said it several times):** NEVER use `zoompan` for Ken Burns — it rounds x/y to whole
  pixels on every frame and a yuv420 crop only takes even offsets, so the photo wobbles/jerks.
  The right method (used in slideshow): `format=rgb24` → 2x canvas → `scale=...:eval=frame` (even size) → `crop` →
  lanczos to the final size. A 4x canvas for pans. When writing a new effect, use this same pattern.
- **`--grade natural` (29 Dec 2026):** the "make the colour/lighting natural" request is met by this — a light
  white balance + a very gentle S-curve, no tint/push. Warm/cinema/bright/punch are separate stylised looks;
  do not mix them with "natural".
- **Mohit rejected both Blender and CapCut (29 Dec 2026)** — Blender is "hours of work" (a job for a dedicated 3D
  artist), and CapCut felt "nothing special" to him. Both routes are closed for now: if a future session
  suggests them, first confirm with Mohit again and do not push hard.
- **Blender reopened (2 Jan 2027, Mohit said on a call "I am using Blender"):** the 29 Dec rejection is now lifted. The Blender MCP is connected on the Mac (`mcp__remote-devices__Blender__*`). For big 3D scene/building shots, the Director should offer it as an option alongside Raea.
- **Photo → talking-head (lip-sync + head motion) plan is written:** `docs/photo-animation-plan.md` — this is not a `vs.py`
  job (it is generative, not editing); a separate small side tool (SadTalker, on the M1 Mac) will be built. Hand
  movement is out of scope for now (too heavy). Set up/test this as soon as the Mac bridge connects.
- **Raea (1 Jan 2027, Mohit):** 3D/motion graphics maker, installed on the Mac (`~/.local/bin/raea`, free, no key). Claude writes a `.tsx` scene, Mohit renders it on the Mac GPU, then vs.py adds brand, captions and music. Guide: `docs/raea.md`; first test `tools/raea/easymeds_test.tsx`.
- **Director (1 Jan 2027, Mohit):** one agent above all repos (`.claude/skills/director/`, map `verma-ai-company/docs/DIRECTOR-MAP.md`); for video/audio/photo work the Director picks the best tool from `docs/TOOLS.md` (17 tools: vs.py, FFmpeg, MoneyPrinterTurbo, Raea, Colab GPU, SadTalker, Gemini, FLUX, shader, ElevenLabs, Whisper, sounds, icons, ui-ux-pro-max, Jerry, Reel Reader, reel formats), shows the Recommended one first, then gets the work done.
- All work through `vs.py` subcommands: slideshow, reel, textcards, shorts, captions. Start with `python3 vs.py -h`.
- Mohit's input files go in `input/`, output in `output/`. `input/` and `output/` do not go into git (.gitignore).
- Brand names: kundlirahasya, easymeds, theskills (brands/*.json). Colours/fonts come from there.
- Test short first (60 sec), then the full one. Look at one frame of the output to check the caption size/position.
- Hindi captions: a Devanagari font is needed (Mac: Kohinoor Devanagari). Hinglish works too.
- AI-generated "hyper-realistic" clips are not made here: do not make unrealistic promises (docs/realism.md).
- Never make a deepfake of any real person's face/voice.
- Never put secrets (API key, token) in a file.
- **Reel format template (27 Dec 2026):** `docs/template-ad-insight-explainer.md` — a reusable "insight explainer" reel structure (talking head + illustration cutaways + an authority/statue card) for all three brands (kundlirahasya/easymeds/theskills). When Mohit asks for a reel "is format mein" (in this format) or a knowledge/explainer-type reel, read this doc first.
- **The 3 video levels (Mohit, 31 Dec 2026), every project (KundliRahasya, EasyMeds, TheSkills, Kahani Factory) and every platform:** (1) **Editing** = Verma Studio Editor (vs.py) + FFmpeg + MoneyPrinterTurbo graphics/effects/stock clips. (2) **AI video clips and photos = Gemini** (Mohit's subscription, Kundli Rahasya ID: Veo clips + Nano Banana photos). (3) **Voice = from an app** (ElevenLabs; if Mohit gives a file from another app, use that). No more MoneyPrinterTurbo Madhur/Swara voices (Mohit: they did not sound right).
- **Reel style "step series" (Mohit, 31 Dec 2026):** every knowledge/list reel (KundliRahasya, EasyMeds, TheSkills, Kahani Factory trailer) uses this format: a 1-second hook (big 2-line title + PEHLE/BAAD before-after slider), a "3 of 10" counter + progress bar, a card for each step (big title + problem pill + a clear picture in the middle + a self-typing "> ..." box below), section sign cards, and at the end a checklist recap + "Save karo / Follow". Full method: `theskills-video-studio/docs/reel-style-step-series.md`.
- **UI/UX design skill (31 Dec 2026, Mohit):** `.claude/skills/ui-ux-pro-max/` (MIT, `github.com/nextlevelbuilder/ui-ux-pro-max-skill`, the same copy that is in all three website repos). For choosing colours/fonts/layout for thumbnails, end cards, posters and reel cards: `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<query>" --domain <domain>`. The brand's own colours in `brands/*.json` come first; this is only a help.
- **AI photo maker (29 Dec 2026, Mohit asked for it):** `python3 vs.py image` — Cloudflare Workers AI (FLUX.2 klein 4B default, daily free quota 10,000 neurons ≈ 45 photos 9:16, andaza). Mohit keeps the ID/token himself in `~/.verma-studio.env` — never in the repo/chat. For the same character use `--characters` + `--ref`. Full guide: `docs/ai-images.md`. The full Kahani Factory method (script → prompts → photos → video): `docs/kahani-factory.md`. **Visuals (30 Dec 2026, Mohit):** MoneyPrinterTurbo (MIT, `~/Desktop/MoneyPrinterTurbo`) only for fetching stock video clips — `tools/mpt_visuals.sh`, guide `docs/moneyprinter-visuals.md`; editing always from this repo (vs.py). A photo *video clip* (moving AI video) is still not made here.
- **Gemini also works (since 16 Dec 2026):** if an AI video clip or a Gemini-quality photo is needed, that work happens in the Gemini account on Mohit's Kundli Rahasya Google ID (kundlirahasya1@gmail.com) (pinned chat/skill "suresh"). If such a task comes here, tell Mohit it has to be done in the Gemini chat.
- **Standing rule (Mohit, 16 Dec 2026) — applies to every video, any brand, YouTube or Instagram:**
  **0. (Mohit, 31 Dec 2026, company professionalism; towards a Pvt Ltd) EVERY video, whichever website/brand it belongs to
  (KundliRahasya, EasyMeds, TheSkills, Kahani Factory or any new project later), must have: (a) that brand's real LOGO, (b) the
  brand/website NAME below the logo, (c) the real icon + handle for every place the brand exists: Instagram, YouTube,
  Facebook, and the Google Play badge too if the app is live on the Play Store. All details are in `brands/<brand>.json` (logo,
  site, socials, play_store). If a field is empty (null), ask Mohit and fill it in the json; do not finalise/publish a video
  without the real logo. When a new brand comes, first create its `brands/<name>.json`.**
  1. **Use the brand's own real logo; do not make one yourself.** First look in the brand's own repo (for example the `kundlirahasya` repo's `brand/kr-video-logo-overlay.png`) — never make a placeholder/invented logo.
  2. Never put the logo alone — the channel/brand name must also be written next to/below it (top-left, in the watermark position).
  3. Wherever clips/photos are playing, some text must always be visible on them, and it must be **animated** (something like a fade/slide/typing that moves/appears) — never leave plain static text.
  4. **Speed defaults to normal/natural** — heavy slow motion (stretching more than 2x) only when Mohit explicitly asks.
  5. **Make the social icons (YouTube/Instagram/Facebook) from the real downloaded logos; do not draw them by hand.** Take the official brand-shape+colour SVG from the npm package `simple-icons` and make a PNG with `rsvg-convert` (the network allows the npm/pip registries):
     ```
     cd /tmp && mkdir sm_icons && cd sm_icons && npm install simple-icons --no-save --silent
     cd node_modules/simple-icons/icons
     sed 's/<svg /<svg fill="#1877F2" /' facebook.svg > facebook_colored.svg   # FB blue
     sed 's/<svg /<svg fill="#E1306C" /' instagram.svg > instagram_colored.svg # IG pink
     sed 's/<svg /<svg fill="#FF0000" /' youtube.svg > youtube_colored.svg    # YT red
     rsvg-convert -w 400 -h 400 facebook_colored.svg -o fb_icon.png   # the same for instagram/youtube
     ```
     This gives an official-looking shape+colour icon (open licence, made exactly for "follow us" use) — never think a hand-drawn glyph is better than this.
  6. **Final approved layout (16 Dec 2026, from the "Sun in 1st House" video):**
     - Top-left: the brand's own logo + name (e.g. "Kundli Rahasya" + kundlirahasya.com), small.
     - Top-right: YouTube's real logo (taken as above), with the channel name below.
     - Bottom bar (throughout the video, above the captions, ~110px): Instagram icon + page handle on the left, the website name large in the centre, Facebook icon + page handle on the right.
     - **The centre of the frame always stays clear** — no overlay in the middle, only at the corners/edges.
     - Make a single video-wide full-frame transparent PNG overlay (all elements on it) and apply it to the whole video in a single ffmpeg `overlay=0:0` pass — better than overlaying each element separately.
  7. **Background music/sound to match the scene's mood (29 Dec 2026)** — every video (Instagram/YouTube, any brand: KundliRahasya, EasyMeds, TheSkills, Kahani Factory) must have background music/sound that matches the scene's mood: horror scene → horror/tension sound, romantic/emotional scene → soft romantic music, suspense → tense score, and so on. Music/sound clips can come from anywhere (free/stock — Pixabay Audio, YouTube Audio Library, freesound.org and so on, licence-free). Keep the music volume lower under voiceover/dialogue (ducking) so the voice is not drowned. **Library (31 Dec 2026, Mohit):** on the Mac in `input/sounds/<mood>/` (list + licence: `input/sounds/SOURCES.md`); with `--mood horror` (or `horror:2`) vs.py adds it itself. Read every script (KundliRahasya, TheSkills, EasyMeds, Kahani Factory), choose the mood of each scene and add the sound, without being asked. If a new sound/effect is needed, get it from Pixabay; if the page says "Content ID Registered", do not take it; and add it to SOURCES.md.
- **Remind Mohit when a new Mac arrives (31 Dec 2026, Mohit):** Mohit will buy a new MacBook (M5 or the latest). Whenever a new device appears on the Mac bridge (get_device_info's device name differs from "sajeers-macbook-air"), first of all tell Mohit: "Naya Mac mila: LM Studio (free, offline AI, `lms` CLI) install karein?" (New Mac found: install LM Studio?) With it, small jobs (captions, hashtags, title options, Jerry's first ideas) run free and save Claude tokens; coding stays with Claude. For local AI, RAM matters more than the chip: get 24 GB or more (andaza). Do not put LM Studio on the old MacBook Air (decision of 31 Dec: too weak, saves no cost). On a new device, first show the "welcome list": what ran on the old Mac (apps, Terminal tools, repos, skills, accounts) and an offer to install the free items one by one: `verma-ai-company/docs/NEW-DEVICE-SETUP.md`. Mohit's yes before every download; Mohit does sign-ins/keys himself. When something new is installed on the Mac, update that list.

**Which tool, every task (Mohit, 1 Jan 2027, always):** before any task a tool can help with (video, audio, pictures, design, website, security), read `verma-ai-company/docs/WHICH-TOOL.md` and show Mohit the **Recommended** tool first (where, time, cost) plus 1-2 other options, as a multiple-choice question. Then start on the recommended one unless it costs money or cannot be undone. Mohit does not have to remember our tools.
- **End card (2 Jan 2027, Mohit):** every reel ends on a full-screen branded card: centred logo, brand name, website, the CTA lines one by one (Like / Subscribe / Bell or Follow), then "Follow us" with the real YouTube, Instagram and Facebook icons. In `vs.py build` put `"endcard": true` in scenes.json (or pass `--endcard`); the last scene becomes the card background. Nothing on it may overlap.

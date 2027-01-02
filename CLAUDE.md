# Claude ke liye niyam (is repo me)

**START HERE (2 Jan 2027, every Claude account):** first read `verma-ai-company/docs/START-HERE.md` (clone `kundlirahasya1-art/verma-ai-company` if missing): every repo, skill, agent, plugin, Mac app and account we use.


**LANGUAGE RULE for all output (Mohit, 31 Dec 2026, very important, every project, today's and future ones):**
Mohit may write to Claude in any language or style (Hindi, Punjabi, Hinglish, English, voice notes, slang, even abusive words). That is only how he talks to Claude. **Anything Claude makes for anyone else must be in clean, professional English (British spelling, e.g. "colour", "organisation"; never mixed):** emails, WhatsApp/SMS messages, Excel/Sheets, PPT/Slides, Word/Docs, PDFs, reports, proposals, invoices, website copy, app text, social posts, captions, commit messages and PR text.
- Never put Hindi, Punjabi, Hinglish, slang or abusive words in such material, and never copy Mohit's chat wording into it. Rewrite his idea in polite, correct English.
- Proof-read before sending: spelling, grammar, names, numbers, dates. Draft emails/messages are shown to Mohit before they go out.
- Only exception: content that is meant for a Hindi audience and already exists in Hindi (e.g. the Hindi version of a site, Hindi reel captions/voiceover), and only when Mohit asks for Hindi for that piece. Even then: correct standard Hindi, no slang.
- Chat replies to Mohit himself can stay in simple Hinglish (his reading language).
- New project or repo: copy this rule into its CLAUDE.md on day one.


- Mohit isko **"Verma Studio Editor"** bolte hain (29 Dec 2026 se) — folder/repo ka naam `theskills-video-studio` hi hai
  (git clone links isi se bante hain, isko mat badalna), bas banner/README mein display-naam "Verma Studio Editor" hai.
- Ye FFmpeg + Python (sirf standard library) ka video toolkit hai. Naya package install mat karo, network band ho sakta hai.
- `slideshow` ka Ken-Burns zoom ab subject-aware + grain/vignette hai by default (29 Dec 2026, Mohit ne voice call mein
  maanga) — `_bbox_centroid` (pehle se maujood, pure ffmpeg, koi pip install nahi) se zoom centre decide hota hai,
  `--plain` se purana seedha-center wala wapas milta hai. CapCut jaise sticker/filter effects Mohit ko pasand nahi
  ("chutiya" bola unhone) — koi bhi naya "effect" add karne se pehle ye yaad rakhna.
- **Zoom kaanpna FIX (31 Dec 2026, Mohit kai baar bole):** Ken Burns mein `zoompan` KABHI mat lagana — wo har frame
  x/y poore pixel par round karta hai aur yuv420 crop sirf even offset leta hai, isliye photo hilti/jhatke khaati hai.
  Sahi tareeka (slideshow mein laga hai): `format=rgb24` → 2x canvas → `scale=...:eval=frame` (even size) → `crop` →
  lanczos se final size. Pan ke liye 4x canvas. Naya effect likho to yahi pattern use karo.
- **`--grade natural` (29 Dec 2026):** "color/lighting natural karo" wala ask isi se poora hota hai — halka
  white-balance + bahut dheemi S-curve, koi tint/push nahi. Warm/cinema/bright/punch alag stylized looks hain,
  inhe mat ghulao "natural" ke saath.
- **Blender aur CapCut dono reject kiye Mohit ne (29 Dec 2026)** — Blender "ghanton ka kaam" hai (dedicated 3D artist
  wala), CapCut mein "kuch khaas nahi" laga unhe. Dono route abhi ke liye band: agar future mein koi aur session
  inko suggest kare, pehle Mohit se dobara confirm karo, zyada zor mat daalo.
- **Blender dobara khula (2 Jan 2027, Mohit ne call par kaha "I am using Blender"):** 29 Dec ka reject ab hat gaya. Mac par Blender MCP juda hua hai (`mcp__remote-devices__Blender__*`). Bade 3D scene/building wale shots ke liye Director isse Raea ke saath option mein rakhe.
- **Photo → talking-head (lip-sync + head motion) plan likha hai:** `docs/photo-animation-plan.md` — ye `vs.py` ka
  kaam nahi hai (generative hai, edit nahi), alag chhota side-tool (SadTalker, M1 Mac par) banaya jaayega. Hand
  movement abhi scope se bahar hai (bahut heavy). Mac bridge se connect hote hi yahi set up/test karna hai.
- **Raea (1 Jan 2027, Mohit):** 3D/motion graphics maker, installed on the Mac (`~/.local/bin/raea`, free, no key). Claude writes a `.tsx` scene, Mohit renders it on the Mac GPU, then vs.py adds brand, captions and music. Guide: `docs/raea.md`; first test `tools/raea/easymeds_test.tsx`.
- **Director (1 Jan 2027, Mohit):** Sab repos ke upar ek agent (`.claude/skills/director/`, map `verma-ai-company/docs/DIRECTOR-MAP.md`); video/audio/photo kaam mein Director `docs/TOOLS.md` (17 tools: vs.py, FFmpeg, MoneyPrinterTurbo, Raea, Colab GPU, SadTalker, Gemini, FLUX, shader, ElevenLabs, Whisper, sounds, icons, ui-ux-pro-max, Jerry, Reel Reader, reel formats) se best tool chunta hai, Recommended pehle dikhata hai, fir kaam karwata hai.
- Sab kaam `vs.py` ke subcommands se: slideshow, reel, textcards, shorts, captions. Pehle `python3 vs.py -h`.
- Mohit ki input files `input/` me, output `output/` me. `input/` aur `output/` git me nahi jaate (.gitignore).
- Brand ka naam: kundlirahasya, easymeds, theskills (brands/*.json). Rang/font wahin se.
- Test pehle chhota (60 sec) phir poora. Output ka ek frame dekhkar caption ka size/position check karo.
- Hindi captions: Devanagari font chahiye (Mac: Kohinoor Devanagari). Hinglish me bhi chalta hai.
- AI-generated "hyper-realistic" clips yahan nahi banti: unrealistic vaade mat karo (docs/realism.md).
- Kisi asli insaan ki shakal/awaaz ka deepfake mat banao.
- Secrets (API key, token) kabhi file me mat daalo.
- **Reel format template (27 Dec 2026):** `docs/template-ad-insight-explainer.md` — ek reusable "insight explainer" reel structure (talking-head + illustration cutaways + ek authority/statue card), teeno brands (kundlirahasya/easymeds/theskills) ke liye. Jab Mohit "is format mein" ya ek gyan/explainer-type reel maange, pehle ye doc padho.
- **Video ke 3 level (Mohit, 31 Dec 2026), har project (KundliRahasya, EasyMeds, TheSkills, Kahani Factory) aur har platform:** (1) **Editing** = Verma Studio Editor (vs.py) + FFmpeg + MoneyPrinterTurbo ke graphics/effects/stock clips. (2) **AI video clips aur photos = Gemini** (Mohit ka subscription, Kundli Rahasya ID: Veo clips + Nano Banana photos). (3) **Awaaz = app se** (ElevenLabs; Mohit kisi aur app ki file dein to wahi). MoneyPrinterTurbo ki Madhur/Swara awaaz ab nahi (Mohit: sahi nahi lagi).
- **Reel style "step series" (Mohit, 31 Dec 2026):** gyan/list wali har reel (KundliRahasya, EasyMeds, TheSkills, Kahani Factory trailer) is format mein: 1 sec hook (bada 2-line title + PEHLE/BAAD before-after slider), "3 of 10" counter + progress bar, har step ka card (bada title + problem pill + beech mein saaf picture + neeche khud type hota "> ..." box), section sign cards, aakhir mein checklist recap + "Save karo / Follow". Poora tareeka: `theskills-video-studio/docs/reel-style-step-series.md`.
- **UI/UX design skill (31 Dec 2026, Mohit):** `.claude/skills/ui-ux-pro-max/` (MIT, `github.com/nextlevelbuilder/ui-ux-pro-max-skill`, wahi copy jo teeno website repos mein hai). Thumbnail, end card, poster, reel cards ke rang/font/layout chunne ke liye: `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<query>" --domain <domain>`. Brand ke apne rang `brands/*.json` pehle; ye sirf madad ke liye.
- **AI photo maker (29 Dec 2026, Mohit ne maanga):** `python3 vs.py image` — Cloudflare Workers AI (FLUX.2 klein 4B default, roz free quota 10,000 neurons ≈ 45 photos 9:16, andaza). ID/token Mohit khud `~/.verma-studio.env` mein rakhte hain — kabhi repo/chat mein nahi. Same kirdaar ke liye `--characters` + `--ref`. Poori guide: `docs/ai-images.md`. Kahani Factory ka poora tareeka (script → prompts → photos → video): `docs/kahani-factory.md`. **Visuals (30 Dec 2026, Mohit):** MoneyPrinterTurbo (MIT, `~/Desktop/MoneyPrinterTurbo`) sirf stock video clips laane ke liye — `tools/mpt_visuals.sh`, guide `docs/moneyprinter-visuals.md`; editing hamesha isi repo (vs.py) se. Photo *video clip* (chalta hua AI video) abhi bhi yahan nahi banta.
- **Gemini bhi kaam karta hai (16 Dec 2026 se):** AI se video clip ya Gemini-quality photo chahiye ho to wo kaam Mohit ke Kundli Rahasya Google ID (kundlirahasya1@gmail.com) ke Gemini account mein hota hai (pinned chat/skill "suresh"). Agar koi aisa task yahan aaye, Mohit ko bata do ki ye Gemini wali chat mein karna hai.
- **Standing rule (Mohit, 16 Dec 2026) — har video par lagu, koi bhi brand, YouTube ho ya Instagram:**
  **0. (Mohit, 31 Dec 2026, company professionalism; Pvt Ltd ki taraf) HAR video mein, chahe kisi bhi website/brand ki ho
  (KundliRahasya, EasyMeds, TheSkills, Kahani Factory ya aage koi naya project): (a) us brand ka asli LOGO, (b) logo ke
  neeche brand/website ka NAAM, (c) jahan-jahan brand maujood hai un sab ke asli icon + handle: Instagram, YouTube,
  Facebook, aur app Play Store par live ho to Google Play badge bhi. Sab details `brands/<brand>.json` mein (logo,
  site, socials, play_store). Jo field khaali (null) ho, Mohit se poochho aur json mein bharo; bina asli logo ke video
  final/publish mat karo. Naya brand aaye to pehle uski `brands/<naam>.json` banao.**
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
  7. **Background music/sound, scene-ke-mood ke hisaab se (29 Dec 2026)** — har video (Instagram/YouTube, koi bhi brand: KundliRahasya, EasyMeds, TheSkills, Kahani Factory) mein background music/sound zaroor ho, scene ke mood se match karta hua: horror scene → horror/tension sound, romantic/emotional scene → soft romantic music, suspense → tense score, waghera. Music/sound clips kahin se bhi (free/stock — Pixabay Audio, YouTube Audio Library, freesound.org waghera, license-free) le sakte hain. Voiceover/dialogue ke upar music ka volume kam rakho (ducking) taaki awaaz dab na jaaye. **Library (31 Dec 2026, Mohit):** Mac par `input/sounds/<mood>/` (list + licence: `input/sounds/SOURCES.md`); `--mood horror` (ya `horror:2`) se vs.py khud laga deta hai. Har script (KundliRahasya, TheSkills, EasyMeds, Kahani Factory) padh ke har scene ka mood chuno aur sound lagao, bina kahe. Nayi awaaz/effect chahiye to Pixabay se lao, page par "Content ID Registered" ho to mat lo, aur SOURCES.md mein jodo.
- **Naya Mac aaye to yaad dilao (31 Dec 2026, Mohit):** Mohit naya MacBook (M5 ya latest) lenge. Jab bhi Mac bridge par koi naya device dikhe (get_device_info ka device naam "sajeers-macbook-air" se alag ho), sabse pehle Mohit ko bolo: "Naya Mac mila: LM Studio (free, offline AI, `lms` CLI) install karein?" Isse chhote kaam (captions, hashtags, title options, Jerry ke shuruaati idea) free mein honge aur Claude ke tokens bachenge; coding Claude se hi. Local AI ke liye RAM chip se zyada zaroori hai: 24 GB ya zyada lena (andaza). Purane MacBook Air par LM Studio mat lagao (31 Dec faisla: kamzor, koi kharcha nahi bachta). Naye device par sabse pehle "welcome list" dikhao: purane Mac par jo chalta tha (apps, Terminal tools, repos, skills, accounts) aur free cheezein ek-ek karke install karne ka offer: `verma-ai-company/docs/NEW-DEVICE-SETUP.md`. Har download se pehle Mohit ki haan; sign-in/key Mohit khud. Mac par kuch naya install ho to wo list update karo.

**Which tool, every task (Mohit, 1 Jan 2027, always):** before any task a tool can help with (video, audio, pictures, design, website, security), read `verma-ai-company/docs/WHICH-TOOL.md` and show Mohit the **Recommended** tool first (where, time, cost) plus 1-2 other options, as a multiple-choice question. Then start on the recommended one unless it costs money or cannot be undone. Mohit does not have to remember our tools.
- **End card (2 Jan 2027, Mohit):** every reel ends on a full-screen branded card: centred logo, brand name, website, the CTA lines one by one (Like / Subscribe / Bell or Follow), then "Follow us" with the real YouTube, Instagram and Facebook icons. In `vs.py build` put `"endcard": true` in scenes.json (or pass `--endcard`); the last scene becomes the card background. Nothing on it may overlap.

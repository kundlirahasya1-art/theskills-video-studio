# Verma Studio Editor: every tool we have (1 January 2027)

One place for every video, audio and picture tool that Verma Studio Editor can use. The **Director** skill (`.claude/skills/director/`) reads this list and picks the right tool for each job. Company-wide list (websites and security too): `verma-ai-company/docs/WHICH-TOOL.md`.

| # | Tool | What it is good at | Where it runs | How to call it | Cost | Guide |
|---|---|---|---|---|---|---|
| 1 | **vs.py** (this repo) | Editing: slideshow, reel, textcards, shorts, build (scenes.json to a branded video), captions, edit (cut by text), web page, image | Cloud container or Mac | `python3 vs.py <command> -h` | Free | README.md |
| 2 | **FFmpeg** | Cut, join, colour, overlay, audio mix and ducking | Cloud or Mac | used by vs.py | Free | CLAUDE.md |
| 3 | **MoneyPrinterTurbo** | Free Pixabay stock video clips | Mac `~/Desktop/MoneyPrinterTurbo` | `tools/mpt_visuals.sh` | Free | docs/moneyprinter-visuals.md |
| 4 | **Raea** | New animated graphics: 3D objects, motion titles, charts, simple games | Mac GPU (Metal); Linux x86_64 possible, not tested | Claude writes `scene.tsx`, Mohit runs `raea render scene.tsx out.mp4` | Free | docs/raea.md |
| 5 | **Google Colab free GPU** (T4) | Heavy AI jobs: talking face (SadTalker), later other GPU work | Colab in the browser (Mohit signs in) | `verma-ai-company/docs/colab/sadtalker-talking-photo.ipynb` | Free tier | verma-ai-company/docs/COLAB-GPU.md |
| 6 | **SadTalker on the Mac** | Talking face when Colab is not available (10-15 s only, slow) | Mac `~/Desktop/SadTalker` | see plan | Free | docs/photo-animation-plan.md |
| 7 | **Gemini** (Veo, Nano Banana) | AI video clips and realistic AI photos | Gemini app, Kundli Rahasya Google ID | Gemini "suresh" skill | Mohit's subscription | CLAUDE.md |
| 8 | **Cloudflare FLUX** | Many quick AI photos | Cloud | `python3 vs.py image` | Free daily quota | docs/ai-images.md |
| 9 | **Procedural shader** | Photos made by code (sky, Earth, abstract backgrounds) | Cloud (headless Chrome) | `tools/procedural/` | Free | docs/reel-style-step-series.md |
| 10 | **ElevenLabs** | Voiceover | App (Mohit makes the file) | Mohit sends the audio | Mohit's plan | CLAUDE.md |
| 11 | **Whisper** (mlx-whisper) | Speech to text, captions from audio, reel transcripts | Mac | `~/Desktop/tg_reels/run.sh` pattern | Free | docs/whisper.md |
| 12 | **Sound library** | Mood music and effects (horror, romantic, suspense...) | Mac `input/sounds/<mood>/` | `--mood <name>` in vs.py | Free (licence in SOURCES.md) | CLAUDE.md rule 7 |
| 13 | **simple-icons** | Real Instagram, YouTube, Facebook icons | Cloud (npm) | CLAUDE.md rule 5 | Free | CLAUDE.md |
| 14 | **ui-ux-pro-max** | Colours, fonts, layout for thumbnails, cards, posters | Cloud | `.claude/skills/ui-ux-pro-max/` | Free | its SKILL.md |
| 15 | **Jerry** | Kahani Factory stories, scripts, prompts, publish packs | Claude | `.claude/skills/jerry/` | Free | its SKILL.md |
| 16 | **Reel Reader** | Learning from other reels: caption, frames, speech | Built-in browser + Mac | account skill "skillforge" | Free | verma-ai-company |
| 18 | **Blender** (reopened by Mohit, 2 Jan 2027) | Big 3D scenes, buildings, detailed models | Mac (Blender app + Blender MCP) | `mcp__remote-devices__Blender__*` tools | Free | — |
| 17 | **Reel formats** | Step series, insight explainer | Templates | docs | Free | docs/reel-style-step-series.md, docs/template-ad-insight-explainer.md |

**Note (2 January 2027):** Mohit found the Raea graphics too cartoon-like for Kundli Rahasya reels. Use Gemini realistic clips and photos for those; keep Raea for titles, charts and simple motion graphics only when he asks.

## Machines
- **MacBook Air (M1, Apple Silicon)**: Raea, MoneyPrinterTurbo, Whisper, SadTalker, Docker. One heavy job at a time.
- **Cloud container**: vs.py, FFmpeg, procedural photos, Playwright renders. No GPU.
- **Colab T4 GPU**: heavy AI models. Promotional files only, never user data.

When a tool is added, add a row here and in `verma-ai-company/docs/WHICH-TOOL.md` in the same commit.

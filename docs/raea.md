# Raea: 3D and motion graphics for Verma Studio Editor

Raea (Render Anything Engine, `github.com/shinyobjectz/raea`) turns a scene written in TypeScript (Solid + Three.js) into a video on the Mac's own GPU. It joins Verma Studio Editor as a **graphics maker**: it draws new animated pieces (spinning objects, 3D scenes, animated titles, charts, simple games). Editing, logo overlay, captions, music and the brand bar still happen in `vs.py`.

## Status (1 January 2027)
- Installed on Mohit's MacBook Air (Apple Silicon, macOS 15.6): Raea 0.3.1 in `~/.raea`, command `~/.local/bin/raea`. The installer was read before it ran: it downloads from GitHub releases, checks a SHA-256, needs no sudo and sends nothing out.
- Free: no account, no key, no per-render fee. Claude writes the scene, so there is no extra AI cost.
- Licence FSL-1.1-ALv2: any use except building a product that competes with Raea; each version becomes Apache 2.0 after two years. Our reels are fine.
- First test: `tools/raea/easymeds_test.tsx`, a 10-second 1080x1920 EasyMeds clip (spinning capsule, animated lines, logo end card, Tone.js music). 300 frames rendered in 4.6 s on Metal. `raea check`: 0 broken, 1 note (keep words clear of the platform buttons).

## Where it sits in the 3 video levels
1. Editing: vs.py + FFmpeg + MoneyPrinterTurbo stock clips, **plus Raea for new animated graphics**.
2. AI clips and photos: Gemini (Veo, Nano Banana).
3. Voice: ElevenLabs (or a file Mohit gives).

## How to use
1. Write one scene file (`.tsx`), 1080x1920 for reels. Raea's own guides: `raea help scene`, `raea help 3d`, `raea help game`, `raea help cut` (the copy on the Mac is in `~/.raea/share/raea/sdk/help/`).
2. Look first: `raea render scene.tsx look.png --at 0:01,0:04,0:08`.
3. `raea check scene.tsx`, fix what it reports, then `raea render scene.tsx out.mp4`.
4. Take `out.mp4` into vs.py (`reel` or `build`) for the brand overlay, captions, music ducking and end card, following the standing rules in CLAUDE.md.

## Rules
- Words must stay inside the safe area: roughly 240 to 1259 px from the top and 54 px from the sides on a 1080x1920 frame (Raea warns when they do not).
- Brand logo from `brands/assets/` only; never draw a logo by hand.
- No medical claims for EasyMeds, no fear-based lines for KundliRahasya. Clean English (British spelling) for all on-screen text unless Mohit asks for Hindi.
- Render runs on the Mac only (Claude cannot run it in the cloud): Claude writes the scene and a script into `~/Desktop`, Mohit runs one line in Terminal.
- Do not render while another heavy job (Docker, Strix, SadTalker) is running on the MacBook Air.

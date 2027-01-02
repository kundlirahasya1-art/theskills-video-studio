# Reel style: "step series" + before/after (Mohit, 31 Dec 2026)

Learnt from 4 Instagram reels Mohit sent (samajhgaya.tech "Claude, rally game realistic karo" + "Part 7/8 production
ready", ai_with_kalyan "realistic jungle cabin"). These get high saves and shares (1.6k-3k saves) because each one
**teaches a list step by step** and shows progress. Use this style for every brand (KundliRahasya, EasyMeds,
TheSkills, Kahani Factory trailers), Instagram + YouTube Shorts + Facebook. Only the editing style is copied: never
their characters, handles, art or words.

## The 7 parts of the format
1. **Hook in 1 second:** a big 2-line title at the top (line 1 white, line 2 in the brand's accent colour, thick
   outline) + a **before/after split** with a sliding divider and two small labels "PEHLE | BAAD". The question is
   the viewer's own words, e.g. "Meri kundli mein videsh yog hai?"
2. **Promise line:** "12 sanket", "5 galtiyan", "11 step": the number is on screen and the voice says it.
3. **Every step = one card:**
   - top: small category kicker (e.g. "VIDESH YOG" / "DAWA SURAKSHA") + "3 of 10" counter + a segmented
     progress bar that fills step by step;
   - big bold step title (2-3 words);
   - one coloured pill under it naming the problem in 3-5 words ("parchi samajh nahi aati!");
   - one simple picture in the middle (chart house highlight, phone screen, icon): the centre stays clean;
   - bottom: a terminal-style box where the line **types itself** with a blinking cursor
     ("> 12vaan bhaav dekho"), and a second line in the accent colour explaining why
     ("taaki videsh ka sanket mile").
4. **Progressive before/after:** the same scene gets a little better each step (the slider moves), so the viewer
   stays to see the final result.
5. **Section signs:** between groups, a big sign card "AB DEKHO: SHAADI KE SANKET" (like "NOW MAKE IT RELIABLE").
6. **Finale recap:** "SAB 10 HO GAYE" + a checklist of all step names with ticks, then the CTA: "Save karo, baaki
   parts bhi dekho" + "Follow" and "Save" stickers. Series badge "PART N" on every card when it is a series.
7. **Optional brand mascot** in a corner of every card (seasonal hat on festivals). Only a mascot Mohit has
   approved: never invent one, never copy someone else's.

## Editing rules
- 2-4 sec per step, quick cuts, no slow-motion; light whoosh on every card change, a tick sound on each checkmark,
  soft riser on the finale (sounds from `input/sounds/sfx/`).
- Text animates in every time (typing, pop, slide); nothing static.
- Hinglish/Hindi, very short lines; captions sync with the voice.
- Our standing layout still wins: logo + name top-left, social bar at the bottom, so put the kicker/counter row
  just under the logo and the typing box just above the bottom bar. Centre stays clear.
- 3 levels stay the same: edit in Verma Studio Editor + FFmpeg, AI clips/photos from Gemini, voice from the app
  (ElevenLabs).
- Honesty: before/after must be real (same chart/app, really improved), no fake numbers, no fear, no medical claims.

## How to build it here
- Cards: headless Chromium → transparent PNG per card (title, pill, counter, progress bar, typing frames), then
  ffmpeg overlay with `fade`/`enable` per step; typing = 6-10 PNG frames with growing text + cursor.
- Before/after slider: two copies of the scene, `crop` the "after" copy to a width that grows with `t`, overlay
  it on the "before" copy, then draw a thin white line + "PEHLE/BAAD" labels at the edge.
- `vs.py build --scenes scenes.json` for the whole reel: one scene per step, with its caption line.

## Photos made only with code (no AI app, no cost) — 31 Dec 2026
For backgrounds (space, sky, planets, light), write a GLSL shader and render it in headless Chrome (WebGL2 works
on the CPU via SwiftShader). What makes it look real (learnt from the "realistic jungle cabin" reel):
physically based light (atmosphere scattering: Rayleigh + Mie), real sun direction and shadows/terminator,
procedural noise (fbm) at several scales so nothing looks flat, small sparse details (city lights, stars),
tone mapping + gamma, and a camera like a real one (orbit height, narrow lens). Flat 2D drawing with numpy
looked like clip-art, so use shaders.
- Example: `tools/procedural/earth_sunrise.html` (sunrise over Earth from orbit, for "videsh" topics).
- Render: `python3 tools/procedural/shot.py 1080 out.png tools/procedural/earth_sunrise.html` (needs Playwright + Chrome
  with `--use-angle=swiftshader`).
- Good for space, sky, abstract light. For people, temples or real places use Gemini (Nano Banana / Veo).

## Variant: character story + data cards (2 January 2027, reel DgRFBIRsiP4 by @saurabhsingh.swe)
One simple cartoon character (for example a customer ordering food) walks through the story; after each step the reel cuts to a clean dark card that explains that step (title, small diagram, one-line caption). Ends with a recap card ("Save karo" with the list) and a question card that asks viewers to comment. Length in the original: about 160 s, too long for us: aim for 45-60 s. Build the character scenes and cards in Raea (`docs/raea.md`), then brand, captions and music in vs.py. Good fit: TheSkills ("how a clinic booking works"), EasyMeds (The Reflex Arc step by step, no medical claims), KundliRahasya (how a kundli is made).

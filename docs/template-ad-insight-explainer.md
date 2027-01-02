# Template: "Insight Explainer" reel (27 Dec 2026)

We saw an Instagram reel format (@aurreonn, "How Top Marketers Spot Winning Global
Ad Trends") with a very good scroll-stopping pattern. Only its **structure/style** is
written here (in our own words) — no script or footage is copied; that has to be written
fresh for each brand/topic. It can be used for all three brands (kundlirahasya, easymeds,
theskills) wherever an "explain a topic" or "a short knowledge/insight reel" is needed.

## Structure of the format (beats)

1. **Sticky hook title** (2 lines, bold, 1 keyword highlighted) — stays pinned
   at the upper middle of the whole video, like a small banner. It says what the
   video is about and stays visible even while people scroll.
2. **Talking-head open** (person facing the camera, podcast set-up — mic + laptop)
   — states the core claim/thesis directly in one line. Caption in the bottom third,
   word-by-word highlight (the keyword being spoken in a different colour).
3. **Cutaway illustration cards** (2-4) — simple flat/line-art vector style (like
   stock illustration, not photo-realistic), each showing one sub-point through a
   metaphor (for example: rocket = a start, pen = writing/deciding, people in a
   meeting = a business conversation, a running crowd = competition/crowding). The
   caption continues in the same style (same accent colour).
4. **Back to the talking head** — says the next logical step/transition.
5. **"Big idea" authority card** — a black-and-white silhouette/statue/thinker
   style visual, with the single most important one-line insight. This is the
   video's "gravity moment" — everything else runs at normal pace; this holds a little longer.
6. **Talking-head close/wrap** — the takeaway or a light CTA push.
7. **Loop-friendly end** — keep the last frame's mood/layout like the first hook,
   so the autoplay loop feels seamless.

## Visual identity (consistent through the whole video)

- Background: dark/black.
- A single accent colour (cyan/blue-like) — only on highlighted keywords and the
  key elements of illustrations, nowhere else.
- Caption font: bold sans-serif, bottom third, short phrase-by-phrase chunks
  (not a whole sentence at once; 2-4 words per frame).
- Illustration cutaways in **flat/line-art** style — not photo-realistic stock
  (they look different from the talking head, which gives visual rhythm/pacing).
- The talking head always in the same set-up/angle — consistency gives a "series/show" feel.

## How our repo will make it

`vs.py` does not generate illustrations yet (it only edits existing clips/photos
— see the root `CLAUDE.md`). This format has 2 parts:

- **Talking-head clips**: Mohit's own shoot (spoken on the phone).
- **Illustration cutaways + statue/thinker card**: from stock (Pexels/Pixabay, free
  licence) or make a flat-style graphic in Canva as a PNG/short clip — do not
  "generate" it with AI (that is the job of the Gemini "suresh" skill, not this repo).

How to build it, with `vs.py reel` (clips = talking-head segments + cutaway
image clips in this order, as in the structure above):

```
python3 vs.py reel --clips th1.mp4 card1.mp4 card2.mp4 th2.mp4 bigidea.mp4 th3.mp4 \
  --captions script.txt --brand <kundlirahasya|easymeds|theskills> \
  --aspect 9:16 --hook "<2-line hook>" --cta site --grade cinema --fade
```

- `script.txt` → if you want to adjust the auto-timing by hand, first make an `.srt`
  with `python3 vs.py captions --script script.txt --seconds <duration>` (keep short
  phrase-by-phrase lines; do not write a whole sentence on one line — the caption's
  natural break comes from that).
- To turn a static illustration into a "clip" (with a small zoom/pan):
  make a short slideshow such as `python3 vs.py slideshow --images bigidea.png --sec 3`
  and add it to the `reel` clips list.
- Each brand's own accent colour/font comes from `brands/<name>.json` — keep the reel's
  accent colour the same (this format's "single accent colour" rule is followed with
  the brand's own colour; do not force a new cyan if the brand's own colour is different).
- The standing rules (logo, animated text, social icons, layout) from the root
  `CLAUDE.md` apply the same way — this template only adds *content/story structure*;
  it does not change the overlay/branding rules.

## When to use it

When Mohit says "is format mein ek reel banao" (make a reel in this format) or asks for
a reel on an "insight/knowledge/explainer" topic (for example: "an EasyMeds reminder fact
reel", "a KundliRahasya astrology myth-busting reel"), follow this 7-beat structure —
write a new topic and script, keep this format/pacing.

# AI photo maker (`vs.py image`): Cloudflare FLUX (29 Dec 2026)

Verma Studio Editor can now make new photos itself (Kahani Factory comics, KundliRahasya, EasyMeds, TheSkills).
Engine: **Cloudflare Workers AI** (FLUX models). On the free plan, **10,000 neurons** are free every day, resetting at 5:30 AM IST.
On the free plan, quota used up = the request fails, **no money is charged**.

| Model (`--model`) | One photo | Free per day (andaza) | When to use |
|---|---|---|---|
| `klein4b` (default) | ~210 neurons, 864x1536 (9:16) | ~45 photos | Everyday work, reels/shorts |
| `schnell` | ~60 neurons, 1024x1024 only | ~160 photos | Quick drafts, square posts |
| `klein9b` | ~1,500 neurons | ~6 photos | Thumbnail / the most important photo |

Rates: developers.cloudflare.com/workers-ai/platform/pricing (Dec 2026). They may change.

## One-time setup (Mohit does this himself, 5 minutes)
1. Open dash.cloudflare.com (the EasyMeds account will do). Left menu → **AI → Workers AI** → "Use REST API".
2. Copy the **Account ID**.
3. Press **Create a Workers AI API Token** → copy the token (it is shown only once).
4. In the Mac Terminal (with your own ID/token):
   ```bash
   nano ~/.verma-studio.env
   # write:
   # CLOUDFLARE_ACCOUNT_ID=your_account_id
   # CLOUDFLARE_API_TOKEN=your_token
   chmod 600 ~/.verma-studio.env
   ```
   **Never put the token in chat, on GitHub or in any file inside the repo.**
5. Test: `python3 vs.py image --prompt "a lonely old shop in a rainy Indian street at night" --name test`

## Everyday work
```bash
# one photo, comic style (default), 9:16
python3 vs.py image --prompt "old mysterious shop in a narrow Old Delhi lane at night" --name shop

# 12 photos for a whole part: one scene per line (English works best), the same characters in every photo
python3 vs.py image --prompts input/part1_prompts.txt --style horror-comic --name p1 \
  --characters "Viraj: 30-year-old lean Indian man, short black hair, stubble, grey kurta; Monika: 28-year-old Indian woman, long braid, red dupatta"

# to keep the face exactly the same: use the first good photo as a reference (1-4 photos)
python3 vs.py image --prompts input/part2_prompts.txt --ref input/ai/p1_01.jpg --name p2

# from scenes.json: "img": "prompt" in each scene, optional "photo": "file name"
python3 vs.py image --scenes input/scenes.json

# check without a call (how many neurons it will use)
python3 vs.py image --prompts input/part1_prompts.txt --dry-run
```
Photos land in `input/ai/`, together with `<name>_prompts.json` (prompt + seed, in case you want to make them again).
Then: `python3 vs.py slideshow --images input/ai/p1_*.jpg --voice input/voice.mp3 --captions input/script.txt --brand <brand>`

Styles (`--style`): `comic` (default), `horror-comic`, `cinematic`, `devotional`, `none`.

## Keep in mind
- Text inside the photo is **off** by default (AI writes Hindi wrongly). The editor adds captions/speech bubbles.
- The free model does not keep the face 100% the same in every photo: with `--characters` + `--ref` it stays fairly similar.
- Do not make any real person's face (celebrity, politician, neighbour). Do not make copyrighted characters (Marvel, Disney).
- EasyMeds: no medicine/treatment claim in the photo. KundliRahasya: no selling through frightening photos.
- Error "quota khatam" (quota used up): run it after 5:30 AM IST tomorrow, or try `--model schnell` (cheaper).

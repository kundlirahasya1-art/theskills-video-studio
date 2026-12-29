# AI photo maker (`vs.py image`): Cloudflare FLUX (29 Dec 2026)

Verma Studio Editor ab khud nayi photos bana sakta hai (Kahani Factory comic, KundliRahasya, EasyMeds, TheSkills).
Engine: **Cloudflare Workers AI** (FLUX models). Free plan par roz **10,000 neurons** free, 5:30 AM IST par reset.
Free plan par quota khatam = request fail, **koi paisa nahi katta**.

| Model (`--model`) | Ek photo | Roz free (andaza) | Kab use karo |
|---|---|---|---|
| `klein4b` (default) | ~210 neurons, 864x1536 (9:16) | ~45 photos | Roz ka kaam, reels/shorts |
| `schnell` | ~60 neurons, sirf 1024x1024 | ~160 photos | Jaldi draft, square post |
| `klein9b` | ~1,500 neurons | ~6 photos | Thumbnail / sabse zaroori photo |

Rates: developers.cloudflare.com/workers-ai/platform/pricing (Dec 2026). Badal sakte hain.

## Ek baar setup (Mohit khud karein, 5 minute)
1. dash.cloudflare.com kholo (EasyMeds wala account chalega). Left menu → **AI → Workers AI** → "Use REST API".
2. **Account ID** copy karo.
3. **Create a Workers AI API Token** dabao → token copy karo (ek hi baar dikhta hai).
4. Mac Terminal mein (apni ID/token daal kar):
   ```bash
   nano ~/.verma-studio.env
   # likho:
   # CLOUDFLARE_ACCOUNT_ID=aapki_account_id
   # CLOUDFLARE_API_TOKEN=aapka_token
   chmod 600 ~/.verma-studio.env
   ```
   **Token kabhi chat, GitHub ya kisi file mein repo ke andar mat daalna.**
5. Test: `python3 vs.py image --prompt "a lonely old shop in a rainy Indian street at night" --name test`

## Roz ka kaam
```bash
# ek photo, comic style (default), 9:16
python3 vs.py image --prompt "old mysterious shop in a narrow Old Delhi lane at night" --name shop

# poore part ki 12 photos: har line ek scene (English best), same kirdaar har photo mein
python3 vs.py image --prompts input/part1_prompts.txt --style horror-comic --name p1 \
  --characters "Viraj: 30-year-old lean Indian man, short black hair, stubble, grey kurta; Monika: 28-year-old Indian woman, long braid, red dupatta"

# chehra pakka same rakhna ho: pehli achhi photo ko reference banao (1-4 photos)
python3 vs.py image --prompts input/part2_prompts.txt --ref input/ai/p1_01.jpg --name p2

# scenes.json se: har scene mein "img": "prompt", optional "photo": "file naam"
python3 vs.py image --scenes input/scenes.json

# bina call ke check (kitne neurons lagenge)
python3 vs.py image --prompts input/part1_prompts.txt --dry-run
```
Photos `input/ai/` mein aati hain, saath mein `<name>_prompts.json` (prompt + seed, dobara banana ho to).
Phir: `python3 vs.py slideshow --images input/ai/p1_*.jpg --voice input/voice.mp3 --captions input/script.txt --brand <brand>`

Styles (`--style`): `comic` (default), `horror-comic`, `cinematic`, `devotional`, `none`.

## Dhyan rakho
- Photo ke andar text default **band** hai (AI Hindi galat likhta hai). Captions/speech bubbles editor lagata hai.
- Free model har photo mein 100% same chehra nahi rakhta: `--characters` + `--ref` se kaafi milta-julta rehta hai.
- Kisi asli insaan (celebrity, neta, padosi) ki shakal mat banao. Copyright wale characters (Marvel, Disney) mat banao.
- EasyMeds: dawai/ilaaj ka koi claim photo mein nahi. KundliRahasya: darr dikhane wali photo se bechna nahi.
- Error "quota khatam": kal 5:30 AM IST ke baad chalao, ya `--model schnell` (sasta) try karo.

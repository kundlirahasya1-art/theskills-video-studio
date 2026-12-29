"""`vs.py image`: AI photo maker (Cloudflare Workers AI, FLUX models). Mohit ne 29 Dec 2026 ko maanga.

Free: Cloudflare ka Workers Free plan roz 10,000 "neurons" deta hai (00:00 UTC = 5:30 AM IST par reset).
Free plan par quota khatam hone par request fail hoti hai, paisa nahi katta.
  klein4b (default): ~210 neurons ek 9:16 photo  -> roz lagbhag 45 photos free (andaza)
  schnell          : ~60 neurons ek 1:1 photo     -> roz lagbhag 160 photos free, par sirf square
  klein9b          : ~1,500 neurons ek photo     -> roz sirf ~6, behtar quality

Key/token (secret) kabhi repo mein mat rakho. Mac par ek baar ~/.verma-studio.env banao:
  CLOUDFLARE_ACCOUNT_ID=...
  CLOUDFLARE_API_TOKEN=...      (token permission: "Workers AI: Read" kaafi hai)
phir: chmod 600 ~/.verma-studio.env
Ya terminal mein export CLOUDFLARE_ACCOUNT_ID=... / CLOUDFLARE_API_TOKEN=... bhi chalta hai.

Sirf Python standard library (urllib), koi pip install nahi.
"""
import base64, json, math, os, random, subprocess, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path

MODELS = {
    "klein4b": "@cf/black-forest-labs/flux-2-klein-4b",
    "klein9b": "@cf/black-forest-labs/flux-2-klein-9b",
    "schnell": "@cf/black-forest-labs/flux-1-schnell",
}
# width/height 16 ke multiple; klein range 256-1920
SIZES = {"9:16": (864, 1536), "16:9": (1536, 864), "1:1": (1024, 1024)}
STYLES = {
    "comic": "Indian comic book illustration, bold black ink outlines, cel shading, subtle halftone texture, "
             "dramatic panel lighting, rich saturated colours, cinematic composition, expressive faces",
    "horror-comic": "dark Indian horror comic illustration, heavy ink shadows, eerie moonlight, muted teal and "
                    "crimson palette, cel shading, halftone texture, suspenseful cinematic framing",
    "cinematic": "cinematic film still, natural light, 35mm lens, shallow depth of field, realistic, filmic colour",
    "devotional": "warm Indian devotional art, soft golden light, diya glow, rich reds and golds, painterly detail",
    "none": "",
}
NO_TEXT = "No text, no letters, no captions, no speech bubbles, no watermark, no logo in the image."
API = os.environ.get("CF_API_BASE", "https://api.cloudflare.com/client/v4")


def _creds():
    env = {}
    f = Path.home() / ".verma-studio.env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    acc = os.environ.get("CLOUDFLARE_ACCOUNT_ID") or env.get("CLOUDFLARE_ACCOUNT_ID")
    tok = os.environ.get("CLOUDFLARE_API_TOKEN") or env.get("CLOUDFLARE_API_TOKEN")
    if not acc or not tok:
        sys.exit("Cloudflare ki ID/token nahi mili. ~/.verma-studio.env mein CLOUDFLARE_ACCOUNT_ID aur "
                 "CLOUDFLARE_API_TOKEN likho (docs/ai-images.md dekho). Token chat mein mat bhejna.")
    return acc, tok


def neurons(model, w, h, refs=0):
    """Roz ke free quota ka andaza (Cloudflare pricing page, Dec 2026)."""
    mp = math.ceil(w * h / 1048576)
    if model == "schnell":
        return 4.8 * math.ceil(w / 512) * math.ceil(h / 512) + 9.6 * 4
    if model == "klein9b":
        return 1363.64 + 181.82 * (mp - 1) + 181.82 * refs
    return 104.2 * mp + 21.48 * refs


def _multipart(fields, files):
    b = uuid.uuid4().hex
    out = bytearray()
    for k, v in fields.items():
        out += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    for k, p in files.items():
        data = Path(p).read_bytes()
        out += (f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{Path(p).name}\"\r\n"
                f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + b"\r\n"
    out += f"--{b}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={b}"


def _call(acc, tok, model, prompt, w, h, seed, refs):
    url = f"{API}/accounts/{acc}/ai/run/{MODELS[model]}"
    if model == "schnell":
        body, ctype = json.dumps({"prompt": prompt[:2048], "steps": 4, "seed": seed}).encode(), "application/json"
    else:
        files = {f"input_image_{i}": r for i, r in enumerate(refs[:4])}
        body, ctype = _multipart({"prompt": prompt[:2048], "width": w, "height": h, "seed": seed}, files)
    last = ""
    for attempt in range(4):  # retry with backoff (website-checklist: outside services)
        req = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": ctype})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                j = json.loads(r.read().decode())
            img = (j.get("result") or {}).get("image") or j.get("image")
            if not img:
                raise RuntimeError("jawab mein photo nahi aayi: " + json.dumps(j.get("errors") or j)[:300])
            return base64.b64decode(img)
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")[:400]
            if e.code in (401, 403):
                sys.exit("Cloudflare ne token mana kar diya (401/403). Token aur Account ID check karo; token mein "
                         "'Workers AI' permission honi chahiye.")
            if e.code == 429 or "neuron" in txt.lower() or "limit" in txt.lower():
                if attempt == 3 or "daily" in txt.lower() or "neuron" in txt.lower():
                    sys.exit("Aaj ka free quota (10,000 neurons) khatam lagta hai. Kal subah 5:30 AM IST ke baad "
                             "chalao. Cloudflare ka jawab: " + txt[:200])
            last = f"HTTP {e.code}: {txt}"
        except (urllib.error.URLError, TimeoutError, RuntimeError) as e:
            last = str(e)
        time.sleep(2 * (attempt + 1))
    sys.exit("Photo nahi bani (4 koshish ke baad): " + last[:400])


def _ext(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    sys.exit("Cloudflare se aayi file photo nahi lagti (anjaan format).")


def _save(data, out):
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    real = _ext(data)
    want = out.suffix.lower() or ".jpg"
    if want == ".jpeg":
        want = ".jpg"
    if real == want:
        out.with_suffix(want).write_bytes(data); return out.with_suffix(want)
    tmp = out.with_suffix(real + ".tmp" + real); tmp.write_bytes(data)
    dst = out.with_suffix(want)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-q:v", "2", str(dst)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        dst = out.with_suffix(real); tmp.replace(dst)
    else:
        tmp.unlink()
    return dst


def _jobs(a):
    """(naam, prompt) ki list: --prompt, --prompts file (har line ek), ya --scenes json ('img' field)."""
    jobs = []
    if a.prompt:
        for i in range(a.count):
            jobs.append((f"{a.name}{'' if a.count == 1 else f'_{i + 1:02d}'}", a.prompt))
    if a.prompts:
        lines = [l.strip() for l in Path(a.prompts).read_text(encoding="utf-8").splitlines()]
        for i, l in enumerate([l for l in lines if l and not l.startswith("#")]):
            jobs.append((f"{a.name}_{i + 1:02d}", l))
    if a.scenes:
        sc = json.loads(Path(a.scenes).read_text(encoding="utf-8"))
        for i, s in enumerate(sc.get("scenes", [])):
            if s.get("img"):
                jobs.append((Path(s.get("photo") or f"{a.name}_{i + 1:02d}").stem, s["img"]))
    if not jobs:
        sys.exit("Kuch prompt do: --prompt \"...\" ya --prompts file.txt ya --scenes scenes.json (har scene mein 'img').")
    return jobs


def cmd_image(a):
    model = a.model
    if model == "schnell" and a.aspect != "1:1":
        print("Note: schnell sirf square (1024x1024) banata hai; 9:16 ke liye klein4b (default) behtar hai.")
    w, h = SIZES["1:1"] if model == "schnell" else SIZES[a.aspect]
    refs = [r for r in (a.ref or []) if Path(r).exists()]
    if a.ref and len(refs) != len(a.ref):
        sys.exit("--ref wali koi photo nahi mili: " + ", ".join(r for r in a.ref if not Path(r).exists()))
    if refs and model == "schnell":
        sys.exit("--ref (same chehra) sirf klein4b/klein9b ke saath chalta hai.")
    style = STYLES[a.style]
    char = f" Characters: {a.characters}." if a.characters else ""
    jobs = _jobs(a)
    per = neurons(model, w, h, len(refs))
    print(f"{len(jobs)} photo(s), model {model}, {w}x{h}, andaza ~{per * len(jobs):.0f} neurons "
          f"(free roz 10,000).")
    if a.dry_run:
        for n, p in jobs:
            print(f"  {n}: {p[:90]}")
        return
    acc, tok = _creds()
    outdir = Path(a.outdir)
    seed0 = a.seed if a.seed is not None else random.randint(1, 2_000_000_000)
    made = []
    for i, (n, p) in enumerate(jobs):
        full = " ".join(x for x in [p.rstrip(".") + ".", char.strip(), style + "." if style else "",
                                    "" if a.allow_text else NO_TEXT] if x)
        print(f"[{i + 1}/{len(jobs)}] {n} ...", flush=True)
        data = _call(acc, tok, model, full, w, h, seed0 + i, refs)
        dst = _save(data, outdir / f"{n}.jpg")
        made.append(str(dst)); print(f"   ban gayi: {dst}")
    log = outdir / f"{a.name}_prompts.json"
    log.write_text(json.dumps({"model": model, "size": [w, h], "style": a.style, "seed_start": seed0,
                               "characters": a.characters, "refs": refs,
                               "photos": [{"file": m, "prompt": j[1]} for m, j in zip(made, jobs)]},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Ho gaya: {len(made)} photo(s) in {outdir}/  (prompts + seed: {log})")
    print("Agla step: python3 vs.py slideshow --images " + " ".join(made[:3]) + (" ..." if len(made) > 3 else "")
          + " --voice input/voice.mp3 --brand <brand>")


def add_parser(sp, aspects):
    s = sp.add_parser("image", help="AI se nayi photo banao (Cloudflare FLUX, roz free quota)")
    s.add_argument("--prompt", help="ek photo ka description (English best)")
    s.add_argument("--count", type=int, default=1, help="--prompt ki kitni alag photos (alag seed)")
    s.add_argument("--prompts", help=".txt file: har line ek photo")
    s.add_argument("--scenes", help="scenes.json: har scene mein 'img' (prompt) aur optional 'photo' (file naam)")
    s.add_argument("--style", default="comic", choices=list(STYLES), help="comic (default), horror-comic, cinematic, devotional, none")
    s.add_argument("--characters", help="har photo mein same rehne wale kirdaar, jaise: 'Viraj: 30 saal ka dubla aadmi, ...'")
    s.add_argument("--ref", nargs="+", help="1-4 reference photos: same chehra/kapde rakhne ke liye (klein models)")
    s.add_argument("--model", default="klein4b", choices=list(MODELS))
    s.add_argument("--aspect", default="9:16", choices=list(SIZES))
    s.add_argument("--seed", type=int, help="same seed = same jaisi photo dobara")
    s.add_argument("--allow-text", action="store_true", help="photo ke andar text likhne do (default: band)")
    s.add_argument("--outdir", default="input/ai")
    s.add_argument("--name", default="img", help="file naam ka shuru (img_01.jpg ...)")
    s.add_argument("--dry-run", action="store_true", help="bina Cloudflare call ke prompts aur neuron andaza dikhao")
    s.set_defaults(f=cmd_image)

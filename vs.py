#!/usr/bin/env python3
"""Verma Studio Editor (repo: theskills-video-studio): free video maker (FFmpeg + Python standard library only).

Subcommands:
  slideshow  images (+ voice/music/captions) -> video with slow zoom (Ken Burns)
  reel       video clips joined into one 9:16 (or 16:9) video (+ voice/music/captions)
  textcards  big-text cards on a colour background (+ voice/music)
  shorts     cut one long video into many short vertical clips
  build      scenes.json se poora branded video (animated captions, transitions, logo, end card)
  web        'Mera Video Banao' web page (drag-drop, localhost)
  image      AI se nayi photo (Cloudflare FLUX, roz free quota; ~/.verma-studio.env mein ID/token)
  captions   turn a plain-text script into an .srt (timed to a given duration or audio)

Run `python3 vs.py <subcommand> -h` for options. Needs: ffmpeg, ffprobe, python3.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASPECTS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
FPS = 30


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg error:\n" + " ".join(map(str, cmd)) + "\n" + r.stderr[-1500:])
    return r


def pick_mood(mood):
    """--mood horror  -> input/sounds/horror/ ki pehli file; --mood horror:2 -> doosri. Library: input/sounds/SOURCES.md"""
    name, _, num = mood.partition(":")
    folder = Path(__file__).resolve().parent / "input" / "sounds" / name
    files = sorted(f for f in folder.glob("*") if f.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg"))
    if not files:
        have = sorted(d.name for d in folder.parent.glob("*") if d.is_dir()) if folder.parent.exists() else []
        sys.exit(f"mood '{name}' ki koi awaaz nahi mili ({folder}). Maujood moods: {', '.join(have) or 'koi nahi'}")
    i = int(num) - 1 if num.isdigit() else 0
    return str(files[min(max(i, 0), len(files) - 1)])


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"'{tool}' nahi mila. Mac par: brew install ffmpeg")


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)])
    return float(r.stdout.strip())


def load_brand(name):
    if not name:
        return {"font": "Arial", "caption_size": 64, "bg": "#101828", "fg": "#FFFFFF", "outline": "#000000"}
    p = HERE / "brands" / f"{name}.json"
    if not p.exists():
        sys.exit(f"Brand '{name}' nahi mila. Available: " + ", ".join(x.stem for x in (HERE / "brands").glob("*.json")))
    return json.loads(p.read_text(encoding="utf-8"))


def ass_color(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}".upper()


def style(brand, w, h, big=False, align=None, mult=None, margin_frac=None):
    """ASS style. libass treats SRT as a 288-line-high canvas, so convert pixels -> that space.
    Alignment (SSA numbering): 2 bottom, 6 top, 10 middle."""
    k = 288 / h
    m = mult if mult else (1.45 if big else 1.0)
    px = brand.get("caption_size", 62) * m * (min(w, h) / 1080)
    mf = margin_frac if margin_frac is not None else (0 if big else 0.14)
    al = align if align else (10 if big else 2)
    return (f"FontName={brand.get('font','Arial')},FontSize={px * k:.1f},Bold=1,"
            f"PrimaryColour={ass_color(brand.get('fg','#FFFFFF'))},"
            f"OutlineColour={ass_color(brand.get('outline','#000000'))},"
            f"BorderStyle=1,Outline=1.4,Shadow=0.6,Alignment={al},"
            f"MarginV={h * mf * k:.0f},MarginL={int(w * 0.06 * k)},MarginR={int(w * 0.06 * k)}")


# ---------- captions ----------
def ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def ass_ts(sec):
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def script_to_srt(text, total, max_words=6):
    """Split script into short phrases, time them in proportion to their length."""
    parts = [p.strip() for p in re.split(r"(?<=[.!?।])\s+|\n+", text) if p.strip()]
    chunks = []
    for p in parts:
        words = p.split()
        for i in range(0, len(words), max_words):
            chunks.append(" ".join(words[i:i + max_words]))
    if not chunks:
        sys.exit("Script khali hai.")
    weights = [max(len(c), 4) for c in chunks]
    scale = total / sum(weights)
    t, out = 0.0, []
    for i, (c, wgt) in enumerate(zip(chunks, weights), 1):
        d = wgt * scale
        out.append(f"{i}\n{ts(t)} --> {ts(t + d)}\n{c}\n")
        t += d
    return "\n".join(out)


def karaoke_ass(text, total, brand, w, h, max_words=6):
    """Jaise reels mein dikhta hai: poora phrase screen par, bola jaane wala word highlight
    color mein chamak jaata hai, baaki fg rang mein. 29 Dec 2026 fix: plain .srt mein libass
    ke override tags ({\\c&H..&}) ignore ho jaate hain (SRT mein sirf <b>/<i>/<u> chalte hain) —
    isliye ab seedha ek poora .ass file banate hain (koi naya dependency nahi, bas text format),
    jahan ye color tags asli mein kaam karte hain. `ass=` filter isko render karta hai."""
    k = 288 / h
    px = brand.get("caption_size", 62) * (min(w, h) / 1080) * k
    fg = ass_color(brand.get("fg", "#FFFFFF"))
    hl = ass_color(brand.get("highlight", brand.get("fg", "#FFD54A")))
    outline = ass_color(brand.get("outline", "#000000"))
    margin_v = int(h * 0.14 * k)
    margin_lr = int(w * 0.06 * k)
    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: {resx}\nPlayResY: 288\nWrapStyle: 0\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,{font},{size:.1f},{fg},{fg},{outline},&H00000000,-1,0,0,0,100,100,0,0,1,1.4,0.6,2,"
        "{ml},{mr},{mv},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    ).format(resx=int(w * k), font=brand.get("font", "Arial"), size=px, fg=fg, outline=outline,
              ml=margin_lr, mr=margin_lr, mv=margin_v)
    esc = lambda s: s.replace("\\", "/").replace("{", "(").replace("}", ")")
    parts = [p.strip() for p in re.split(r"(?<=[.!?।])\s+|\n+", text) if p.strip()]
    phrases = []
    for p in parts:
        words = p.split()
        for i in range(0, len(words), max_words):
            phrases.append(words[i:i + max_words])
    if not phrases:
        sys.exit("Script khali hai.")
    weights = [max(sum(len(w) for w in ph), 4) for ph in phrases]
    scale = total / sum(weights)
    t, events = 0.0, []
    for ph, wgt in zip(phrases, weights):
        d = wgt * scale
        per_word = d / len(ph)
        wt = t
        for wi in range(len(ph)):
            line = " ".join(
                f"{{\\c{hl}&}}{esc(w)}{{\\c{fg}&}}" if j == wi else esc(w)
                for j, w in enumerate(ph)
            )
            events.append(f"Dialogue: 0,{ass_ts(wt)},{ass_ts(wt + per_word)},Default,,0,0,0,,{line}")
            wt += per_word
        t += d
    return header + "\n".join(events) + "\n"


def resolve_captions(arg, total, brand=None, karaoke=False, w=1080, h=1920):
    """arg is .srt (used as is) or .txt script (timed over `total` seconds). Returns srt/ass text or None."""
    if not arg:
        return None
    p = Path(arg)
    if not p.exists():
        sys.exit(f"Captions file nahi mila: {arg}")
    txt = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".srt":
        return txt
    if karaoke:
        return karaoke_ass(txt, total, brand or {}, w, h)
    return script_to_srt(txt, total)


# ---------- text-based editing (28 Dec 2026) ----------
# Idea: Premiere/Descript jaise tools mein transcript se line delete karo to clip khud kat jaati hai.
# Apna version: ek .srt (apna banaya hua ya kahin se transcribe kiya hua) lo, usme se Mohit jo lines
# hata de (galti, pause, filler), unhi lines ke time-range video se bhi hata do — bacha hua seamlessly
# jud jaata hai ("ripple cut"), aur ek retimed .srt bhi saath mein ban jaata hai.
_SRT_TIME_RE = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def parse_srt(path):
    """Simple, dependency-free .srt reader -> [{"start":sec,"end":sec,"text":str}, ...], time order."""
    txt = Path(path).read_text(encoding="utf-8")
    entries = []
    for block in re.split(r"\n\s*\n", txt.strip()):
        lines = [l for l in block.splitlines() if l.strip() != ""]
        tline = next((l for l in lines if "-->" in l), None)
        if not tline:
            continue
        m = _SRT_TIME_RE.search(tline)
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, m.groups())
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000
        end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000
        text = "\n".join(lines[lines.index(tline) + 1:]).strip()
        if end > start:
            entries.append({"start": start, "end": end, "text": text})
    entries.sort(key=lambda e: e["start"])
    return entries


def cmd_edit(a):
    """SRT mein jo lines bach gayi hain unhi ke time-range video se nikaal kar jod do."""
    need("ffmpeg"); ensure_out(a)
    entries = parse_srt(a.srt)
    if not entries:
        sys.exit("SRT mein koi caption nahi mila — pehle usme kuch lines rehne do.")
    src_dur = duration(a.video)
    segs, pad = [], a.pad
    for e in entries:
        s = max(0.0, e["start"] - pad)
        en = min(src_dur, e["end"] + pad)
        if segs and s < segs[-1][1]:
            s = segs[-1][1]  # pichle kept segment se overlap na ho
        if en > s:
            segs.append([s, en, e["text"]])
    if not segs:
        sys.exit("Koi valid segment nahi bacha (pad bahut zyada ho sakta hai).")
    has_audio = bool(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "csv=p=0", str(a.video)], capture_output=True, text=True).stdout.strip())
    fc, vlabels, alabels = [], [], []
    for i, (s, en, _) in enumerate(segs):
        fc.append(f"[0:v]trim=start={s:.3f}:end={en:.3f},setpts=PTS-STARTPTS[v{i}]")
        vlabels.append(f"[v{i}]")
        if has_audio:
            fc.append(f"[0:a]atrim=start={s:.3f}:end={en:.3f},asetpts=PTS-STARTPTS[a{i}]")
            alabels.append(f"[a{i}]")
    n = len(segs)
    if has_audio:
        fc.append("".join(v + a for v, a in zip(vlabels, alabels)) + f"concat=n={n}:v=1:a=1[outv][outa]")
        maps = ["-map", "[outv]", "-map", "[outa]"]
    else:
        fc.append("".join(vlabels) + f"concat=n={n}:v=1:a=0[outv]")
        maps = ["-map", "[outv]"]
    cmd = ["ffmpeg", "-y", "-i", str(a.video), "-filter_complex", ";".join(fc)] + maps + \
          ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
    if has_audio:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
    cmd += ["-movflags", "+faststart", str(Path(a.out).resolve())]
    run(cmd)
    out_srt = Path(a.out).with_suffix(".srt")
    t, lines = 0.0, []
    for i, (s, en, text) in enumerate(segs, 1):
        d = en - s
        lines.append(f"{i}\n{ts(t)} --> {ts(t + d)}\n{text}\n")
        t += d
    out_srt.write_text("\n".join(lines), encoding="utf-8")
    kept = sum(en - s for s, en, _ in segs)
    print(f"Ban gaya: {a.out}  ({kept:.1f} sec, {n} segments, {src_dur - kept:.1f} sec kaata gaya). "
          f"Retimed captions: {out_srt.name}")


# ---------- auto-reframe (28 Dec 2026) ----------
# Plain center-crop (jo pehle hamesha hota tha) subject ko bich me se kaat sakta hai agar wo frame ke
# ek side par ho. Ye ffmpeg ke built-in edgedetect+bbox filters se (koi naya pip package nahi — isi
# repo ke "FFmpeg + stdlib only" niyam ke mutaabiq) andaza lagata hai subject kahan hai, aur usi ke
# hisaab se crop ka x/y khiska deta hai. Subject saaf na mile to None return karke plain center-crop
# par wapas chala jaata hai — kabhi galat/ajeeb crop risk nahi leta.
_BBOX_RE = re.compile(r"x1:(\d+)\s+x2:(\d+)\s+y1:(\d+)\s+y2:(\d+)\s+w:(\d+)\s+h:(\d+)")


def probe_wh(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height", "-of", "csv=s=x:p=0", str(path)])
    w, h = r.stdout.strip().split("x")
    return int(w), int(h)


def _bbox_centroid(path, start=0.0, dur=None, samples=8, analysis_w=320):
    """Subject ka (x_frac, y_frac) andaaza, 0..1, poore frame ke andar. Signal saaf na ho to None.
    Top 6% aur bottom 20% (jahan captions/hook/CTA/watermark aam taur par rehte hain) analysis se
    pehle hi kaat dete hain — warna burned-in text apni jagah ko hi "subject" samajh kar reframe
    ko udhar khainch leta hai.
    Note: ffmpeg ke `bbox` filter ka apna print-line wala "w:"/"h:" box ka size hota hai (x2-x1/y2-y1
    jaisa hi), analysis FRAME ka size nahi — isliye frame ka width/height khud (scale se) tay karte
    hain, bbox ke print se nahi."""
    top_m, bot_m = 0.06, 0.20
    try:
        sw, sh = probe_wh(path)
    except Exception:
        return None, None
    if not sw or not sh:
        return None, None
    fw = analysis_w
    fh = max(2, int(round(analysis_w * (sh * (1 - top_m - bot_m) / sw) / 2)) * 2)
    d = dur if dur else max(duration(path) - start, 0.5)
    step = max(d / samples, 0.25)
    vf = (f"select='not(mod(n\\,{max(int(FPS * step), 1)}))',"
          f"crop=iw:ih*{1 - top_m - bot_m:.2f}:0:ih*{top_m:.2f},"
          f"scale={fw}:{fh},edgedetect=mode=colormix,bbox=min_val=24")
    cmd = ["ffmpeg", "-ss", f"{start:.2f}", "-t", f"{d:.2f}", "-i", str(path), "-vf", vf, "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    pts = []
    for m in _BBOX_RE.finditer(r.stderr):
        x1, x2, y1, y2 = map(int, m.groups()[:4])
        if (x2 - x1) < fw * 0.92 or (y2 - y1) < fh * 0.92:  # pura-frame box = koi saaf subject nahi
            pts.append(((x1 + x2) / 2 / fw, (y1 + y2) / 2 / fh))
    if not pts:
        return None, None
    xs = sorted(p[0] for p in pts); ys = sorted(p[1] for p in pts)
    cx = xs[len(xs) // 2]  # median = ek-aadh ajeeb frame se bach jaata hai
    cy_local = ys[len(ys) // 2]
    cy = top_m + cy_local * (1 - top_m - bot_m)  # wapas poore-frame fraction mein
    return cx, cy


def smart_crop_offset(path, w, h, start=0.0, dur=None):
    """`scale=w:h:force_original_aspect_ratio=increase,crop=w:h` ke liye content-aware (x, y).
    Dono None aaye to caller plain center-crop use kare (ffmpeg ka default)."""
    try:
        sw, sh = probe_wh(path)
    except Exception:
        return None, None
    if not sw or not sh:
        return None, None
    scale = max(w / sw, h / sh)
    scaled_w, scaled_h = sw * scale, sh * scale
    excess_x, excess_y = scaled_w - w, scaled_h - h
    if excess_x <= 1 and excess_y <= 1:
        return None, None  # aspect pehle se match karta hai, reframe karne ko kuch nahi
    cx_frac, cy_frac = _bbox_centroid(path, start=start, dur=dur)
    if cx_frac is None:
        return None, None
    if excess_x >= excess_y:
        x = int(round(cx_frac * scaled_w - w / 2))
        return max(0, min(x, int(scaled_w - w))), 0
    else:
        y = int(round(cy_frac * scaled_h - h / 2))
        return 0, max(0, min(y, int(scaled_h - h)))


# ---------- final mux ----------
# Har grade mein eq/colorbalance ke upar ek asli per-channel tone CURVE bhi hai (28 Dec 2026 upgrade) —
# sirf brightness/contrast slider nahi, balki shadows/midtones/highlights alag-alag curve se control hote
# hain (jaisa DaVinci/Premiere ke LUT-jaisa look karte hain). Point format: "x/y x/y ..." (0..1 range).
GRADES = {
    # 29 Dec 2026 (Mohit, voice): "rang/lighting natural karo" — ye koi stylized look nahi hai, bas halka sa
    # white-balance correction (phone camera ka thoda blue-ish cast hata ke) + bahut dheemi S-curve (jaisa
    # asli aankh/camera dekhti hai — kaali thoda utha do, safed thodi rok do, warna flat/flash-jaisa lagta hai).
    # Koi bhi strong tint/saturation push nahi — isiliye alag se rakha hai warm/cinema/bright/punch se.
    "natural": ("eq=contrast=1.03:saturation=1.05,colorbalance=rm=0.015:bm=-0.015:rh=0.01:bh=-0.01,"
                "curves=master='0/0.015 0.25/0.23 0.5/0.5 0.75/0.78 1/0.985'"),
    "warm":   ("eq=contrast=1.06:saturation=1.18,colorbalance=rs=0.06:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,"
               "curves=r='0/0.01 0.5/0.53 1/1':g='0/0 0.5/0.5 1/0.98':b='0/0 0.5/0.46 1/0.9'"),
    "cinema": ("eq=contrast=1.14:saturation=0.92:gamma=0.96,colorbalance=rs=-0.03:bs=0.05:rh=0.05:bh=-0.03,vignette=PI/5,"
               # teal shadows / orange highlights: shadows mein blue thoda upar, highlights mein blue neeche
               "curves=r='0/0 0.25/0.22 0.5/0.52 0.75/0.8 1/0.97':"
               "g='0/0 0.25/0.23 0.5/0.5 0.75/0.76 1/0.95':"
               "b='0/0.03 0.25/0.26 0.5/0.48 0.75/0.7 1/0.88'"),
    "bright": "eq=brightness=0.04:contrast=1.05:saturation=1.22,curves=master='0/0.02 0.25/0.22 0.75/0.8 1/0.99'",
    "punch":  "eq=contrast=1.12:saturation=1.3,unsharp=5:5:0.6,curves=master='0/0 0.2/0.11 0.5/0.5 0.8/0.89 1/1'",
}
LOGO_POS = {"br": "W-w-40:H-h-40", "bl": "40:H-h-40", "tr": "W-w-40:40", "tl": "40:40"}

# 29 Dec 2026 (Mohit, GitHub trending reel ke "Ghost Editor" jaisa idea): ek word bolo, pura
# look mil jaaye — alag-alag flags yaad rakhne ki jagah. Sirf un options ko chhuta hai jo already
# yahan maujood hain (grade/fade/normalize/karaoke) — koi naya effect/dependency nahi.
PRESETS = {
    "clean":     {"grade": "natural", "fade": True, "normalize": True, "karaoke": False},
    "pop":       {"grade": "punch", "fade": True, "normalize": True, "karaoke": True},
    "cinematic": {"grade": "cinema", "fade": True, "normalize": True, "karaoke": False},
    "kinetic":   {"grade": "bright", "fade": True, "normalize": True, "karaoke": True},
}


def apply_preset(a):
    """--preset se sensible defaults bhar do; jo flag user ne khud already diya hai wo nahi badalta
    (sirf --grade ke liye — fade/normalize/karaoke sirf 'on' karne wale flags hain, unmein conflict nahi)."""
    name = getattr(a, "preset", None)
    if not name:
        return
    if name not in PRESETS:
        sys.exit(f"Preset options: {', '.join(PRESETS)}")
    p = PRESETS[name]
    if not getattr(a, "grade", None):
        a.grade = p["grade"]
    a.fade = getattr(a, "fade", False) or p["fade"]
    a.normalize = getattr(a, "normalize", False) or p["normalize"]
    if hasattr(a, "karaoke"):
        a.karaoke = a.karaoke or p["karaoke"]


def fx_from(a, brand=None):
    """Collect the 'professional' options from CLI args."""
    cta = getattr(a, "cta", None)
    if cta == "site" and brand:
        cta = brand.get("site", "")
    return {"grade": getattr(a, "grade", None), "logo": getattr(a, "logo", None),
            "logo_pos": getattr(a, "logo_pos", "br"), "logo_size": getattr(a, "logo_size", 0.2),
            "hook": getattr(a, "hook", None), "cta": cta,
            "fade": getattr(a, "fade", False), "normalize": getattr(a, "normalize", False)}


def finish(video, out, total, w, h, brand, voice=None, music=None, srt=None, big_captions=False,
           music_vol=0.12, fx=None):
    need("ffmpeg")
    fx = fx or {}
    tmp = Path(tempfile.mkdtemp(prefix="vs_"))
    try:
        shutil.copy(video, tmp / "in.mp4")
        cmd = ["ffmpeg", "-y", "-i", "in.mp4"]
        idx = 1
        voice_i = music_i = logo_i = None
        if voice:
            shutil.copy(voice, tmp / "voice"); cmd += ["-i", "voice"]; voice_i = idx; idx += 1
        if music:
            shutil.copy(music, tmp / "music"); cmd += ["-stream_loop", "-1", "-i", "music"]; music_i = idx; idx += 1
        if fx.get("logo"):
            if not Path(fx["logo"]).exists():
                sys.exit(f"Logo file nahi mili: {fx['logo']}")
            shutil.copy(fx["logo"], tmp / "logo.png"); cmd += ["-loop", "1", "-i", "logo.png"]; logo_i = idx; idx += 1

        fc, cur = [], "0:v"
        # --- video chain: grade + fades, logo, then text on top ---
        pre = []
        if fx.get("grade"):
            if fx["grade"] not in GRADES:
                sys.exit(f"Grade options: {', '.join(GRADES)}")
            pre.append(GRADES[fx["grade"]])
        if fx.get("fade"):
            pre.append(f"fade=t=in:st=0:d=0.4,fade=t=out:st={max(total - 0.5, 0):.2f}:d=0.5")
        if pre:
            fc.append(f"[{cur}]{','.join(pre)}[v1]"); cur = "v1"
        if logo_i:
            fc.append(f"[{logo_i}:v]scale={int(w * fx.get('logo_size', 0.2))}:-1[lg]")
            fc.append(f"[{cur}][lg]overlay={LOGO_POS.get(fx.get('logo_pos', 'br'), LOGO_POS['br'])}[v2]"); cur = "v2"
        subs = []
        if srt:
            if srt.lstrip().startswith("[Script Info]"):  # karaoke .ass: style apni hi file mein hai
                (tmp / "subs.ass").write_text(srt, encoding="utf-8")
                subs.append("ass=subs.ass")
            else:
                (tmp / "subs.srt").write_text(srt, encoding="utf-8")
                subs.append(f"subtitles=subs.srt:force_style='{style(brand, w, h, big_captions)}'")
        if fx.get("hook"):
            end = min(2.8, max(total / 2, 0.8))
            (tmp / "hook.srt").write_text(f"1\n{ts(0.2)} --> {ts(end)}\n{fx['hook']}\n", encoding="utf-8")
            subs.append(f"subtitles=hook.srt:force_style='{style(brand, w, h, align=6, mult=1.5, margin_frac=0.12)}'")
        if fx.get("cta"):
            start = max(total - 3.2, total / 2)
            (tmp / "cta.srt").write_text(f"1\n{ts(start)} --> {ts(total)}\n{fx['cta']}\n", encoding="utf-8")
            subs.append(f"subtitles=cta.srt:force_style='{style(brand, w, h, align=2, mult=1.35, margin_frac=0.22)}'")
        if subs:
            fc.append(f"[{cur}]{','.join(subs)}[v3]"); cur = "v3"

        # --- audio chain ---
        alabel, a_filter = None, False
        if voice_i and music_i:
            fc.append(f"[{voice_i}:a]volume=1.0[va];[{music_i}:a]volume={music_vol}[ma];"
                      f"[va][ma]amix=inputs=2:duration=first:normalize=0[a]"); alabel, a_filter = "a", True
        elif voice_i:
            alabel = f"{voice_i}:a"
        elif music_i:
            fc.append(f"[{music_i}:a]volume={music_vol * 3}[a]"); alabel, a_filter = "a", True
        if alabel:
            post = []
            if fx.get("normalize"):
                post.append("loudnorm=I=-16:TP=-1.5:LRA=11")
            if fx.get("fade"):
                post.append(f"afade=t=in:st=0:d=0.4,afade=t=out:st={max(total - 0.5, 0):.2f}:d=0.5")
            if post:
                fc.append(f"[{alabel}]{','.join(post)}[af]"); alabel, a_filter = "af", True

        if fc:
            cmd += ["-filter_complex", ";".join(fc)]
        cmd += ["-map", f"[{cur}]" if cur != "0:v" else "0:v"]
        if alabel:
            cmd += ["-map", f"[{alabel}]" if a_filter else alabel, "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-t", f"{total:.3f}", "-movflags", "+faststart", str(Path(out).resolve())]
        run(cmd, cwd=tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Ban gaya: {out}  ({total:.1f} sec)")


def ensure_out(args):
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)


# ---------- subcommands ----------
def cmd_captions(a):
    total = a.seconds or (duration(a.audio) if a.audio else None)
    if not total:
        sys.exit("--seconds ya --audio do.")
    txt = Path(a.script).read_text(encoding="utf-8")
    if a.karaoke:
        w, h = ASPECTS[a.aspect]
        out = karaoke_ass(txt, total, load_brand(a.brand), w, h)
        default_out = "output/captions.ass"
    else:
        out = script_to_srt(txt, total, a.words)
        default_out = "output/captions.srt"
    out_path = a.out if a.out != "output/captions.srt" else default_out
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(out, encoding="utf-8")
    print(f"Bana: {out_path}")


def cmd_slideshow(a):
    # 29 Dec 2026 upgrade (Mohit, voice): plain center zoom se photo "photo hi" lagti thi.
    # Ab har photo ke liye: (1) subject-aware zoom centre (_bbox_centroid, wahi jo --auto-reframe
    # mein reel ke liye use hota hai — koi naya package nahi, wahi purana ffmpeg-only tareeka),
    # (2) smooth ease-in/out zoom curve (pehle jaisa seedha linear increment nahi), (3) halka
    # animated film-grain + saans leta hua vignette — CapCut-style sticker/filter nahi, bas asli
    # footage jaisa texture. `--plain` se purana (seedha center, bina grain) wapas mil jaata hai.
    need("ffmpeg"); ensure_out(a)
    apply_preset(a)
    w, h = ASPECTS[a.aspect]; brand = load_brand(a.brand)
    imgs = a.images
    total = duration(a.voice) if a.voice else a.sec * len(imgs)
    per = total / len(imgs)
    frames = max(int(per * FPS), 2)
    tmp = Path(tempfile.mkdtemp(prefix="vs_clips_"))
    try:
        listf = tmp / "list.txt"; lines = []
        for i, img in enumerate(imgs):
            o = tmp / f"c{i}.mp4"
            zoom_in = (i % 2 == 0)
            # 31 Dec 2026 (Mohit: "zoom beech-beech mein kaanpti hai"): zoompan har frame x/y ko poore pixel par
            # round karta tha + yuv420 crop sirf even offset leta tha -> photo hilti/jhatke khaati thi. Ab: rgb24,
            # 2x canvas par har frame naya scale (sirf even size) + crop, phir lanczos se w x h = half-pixel smooth.
            D = max(per, 0.1)
            W2, H2 = w * 2, h * 2
            if getattr(a, "plain", False):
                prog = f"(t/{D:.3f})"
                fx = fy = 0.5
                post_fx = ""
            else:
                # ease-in/out curve: sin^2 progress, seedha linear se zyada natural
                prog = f"pow(sin(PI/2*min(t/{D:.3f}\\,1)),2)"
                try:
                    cx, cy = _bbox_centroid(img)
                except Exception:
                    cx, cy = None, None
                # subject thoda off-center ho to zoom usi taraf thoda khincho (black edge kabhi nahi: 0..1 ke andar)
                bx = max(-0.15, min(0.15, (cx - 0.5))) if cx is not None else 0.0
                by = max(-0.15, min(0.15, (cy - 0.5))) if cy is not None else 0.0
                fx, fy = 0.5 * (1 + bx), 0.5 * (1 + by)
                # halka temporal grain + bahut dheere saans leta vignette (sticker nahi, texture hai)
                post_fx = ",noise=alls=7:allf=t+u,vignette=angle='PI/5+0.025*sin(2*PI*t/4)':eval=frame"
            Z = f"(1+0.18*{prog})" if zoom_in else f"(1.18-0.18*{prog})"
            vf = (f"format=rgb24,scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},"
                  f"scale=w='2*trunc({W2}*{Z}/2)':h='2*trunc({H2}*{Z}/2)':eval=frame:flags=bicubic,"
                  f"crop={W2}:{H2}:x='(iw-{W2})*{fx:.3f}':y='(ih-{H2})*{fy:.3f}',"
                  f"scale={w}:{h}:flags=lanczos,fps={FPS}{post_fx},format=yuv420p")
            run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-i", img, "-vf", vf, "-frames:v", str(frames),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(o)])
            lines.append(f"file '{o}'")
        listf.write_text("\n".join(lines))
        joined = tmp / "joined.mp4"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listf), "-c", "copy", str(joined)])
        finish(joined, a.out, total, w, h, brand, a.voice, a.music, resolve_captions(a.captions, total, brand, getattr(a, 'karaoke', False), w, h), fx=fx_from(a, brand))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def cmd_reel(a):
    need("ffmpeg"); ensure_out(a)
    apply_preset(a)
    w, h = ASPECTS[a.aspect]; brand = load_brand(a.brand)
    tmp = Path(tempfile.mkdtemp(prefix="vs_clips_"))
    try:
        lines = []
        for i, clip in enumerate(a.clips):
            o = tmp / f"c{i}.mp4"
            cx, cy = smart_crop_offset(clip, w, h) if getattr(a, "auto_reframe", False) else (None, None)
            crop = f"crop={w}:{h}:{cx}:{cy}" if cx is not None else f"crop={w}:{h}"
            if cx is not None:
                print(f"  auto-reframe {Path(clip).name}: crop x={cx} y={cy}")
            vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,{crop},fps={FPS},format=yuv420p"
            run(["ffmpeg", "-y", "-i", clip, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(o)])
            lines.append(f"file '{o}'")
        joined = tmp / "joined.mp4"
        paths = [tmp / f"c{i}.mp4" for i in range(len(a.clips))]
        if a.xfade > 0 and len(paths) > 1:
            durs = [duration(p) for p in paths]
            x = min(a.xfade, min(durs) / 2 - 0.05)
            if x < a.xfade:
                print(f"Note: clip chhoti hai, transition {x:.2f} sec rakha.")
            fcx, prev, acc = [], "0:v", 0.0
            for k in range(1, len(paths)):
                acc += durs[k - 1]
                lbl = f"x{k}"
                fcx.append(f"[{prev}][{k}:v]xfade=transition={a.transition}:duration={x:.3f}:offset={acc - k * x:.3f}[{lbl}]")
                prev = lbl
            cmdx = ["ffmpeg", "-y"]
            for p in paths:
                cmdx += ["-i", str(p)]
            run(cmdx + ["-filter_complex", ";".join(fcx), "-map", f"[{prev}]", "-c:v", "libx264",
                        "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(joined)])
        else:
            (tmp / "list.txt").write_text("\n".join(lines))
            run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-c", "copy", str(joined)])
        total = duration(a.voice) if a.voice else duration(joined)
        # if voice is longer than video, loop the video to cover it
        if duration(joined) < total:
            looped = tmp / "looped.mp4"
            run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(joined), "-t", f"{total:.3f}", "-c", "copy", str(looped)])
            joined = looped
        finish(joined, a.out, total, w, h, brand, a.voice, a.music, resolve_captions(a.captions, total, brand, getattr(a, 'karaoke', False), w, h), fx=fx_from(a, brand))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def cmd_textcards(a):
    need("ffmpeg"); ensure_out(a)
    apply_preset(a)
    w, h = ASPECTS[a.aspect]; brand = load_brand(a.brand)
    text = Path(a.script).read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    total = duration(a.voice) if a.voice else a.sec * len(lines)
    per = total / len(lines)
    srt = "\n".join(f"{i}\n{ts(i*per - per)} --> {ts(i*per)}\n{l}\n" for i, l in enumerate(lines, 1))
    tmp = Path(tempfile.mkdtemp(prefix="vs_bg_"))
    try:
        bg = tmp / "bg.mp4"
        col = brand.get("bg", "#101828").lstrip("#")
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x{col}:s={w}x{h}:r={FPS}:d={total:.3f}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(bg)])
        finish(bg, a.out, total, w, h, brand, a.voice, a.music, srt, big_captions=True, fx=fx_from(a, brand))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def cmd_shorts(a):
    need("ffmpeg"); Path(a.outdir).mkdir(parents=True, exist_ok=True)
    w, h = ASPECTS["9:16"]
    total = duration(a.input)
    n = int((total - a.start) // a.seg)
    if a.count:
        n = min(n, a.count)
    print(f"{total/60:.1f} min ki video se {n} short bana raha hoon ({a.seg} sec har ek).")
    for i in range(n):
        o = Path(a.outdir) / f"short_{i+1:03}.mp4"
        seg_start = a.start + i * a.seg
        cx = cy = None
        if getattr(a, "auto_reframe", False) and not a.blur:
            cx, cy = smart_crop_offset(a.input, w, h, start=seg_start, dur=a.seg)
            if cx is not None:
                print(f"  auto-reframe short {i+1}: crop x={cx} y={cy}")
        crop = f"crop={w}:{h}:{cx}:{cy}" if cx is not None else f"crop={w}:{h}"
        if a.blur:   # full frame on top of blurred copy (no cropping of people/text)
            fc = (f"[0:v]split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:5[bg];"
                  f"[b]scale={w}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS},format=yuv420p[v]")
        else:
            fc = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,{crop},fps={FPS},format=yuv420p[v]"
        run(["ffmpeg", "-y", "-ss", f"{a.start + i*a.seg:.2f}", "-t", str(a.seg), "-i", a.input,
             "-filter_complex", fc, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(o)])
        print(f"  {o.name}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    def common(s):
        s.add_argument("--voice", help="voice-over audio (mp3/wav/m4a)")
        s.add_argument("--music", help="background music (low volume)")
        s.add_argument("--mood", help="scene ka mood: input/sounds/<mood>/ se music khud lagao (horror, suspense, mystery, romantic, emotional, happy, calm, comedy, epic, motivational, devotional, songs; 'horror:2' = doosri file). --music diya ho to wahi chalega")
        s.add_argument("--captions", help=".txt script (auto-timed) ya .srt")
        s.add_argument("--karaoke", action="store_true",
                       help="reel-wala style: phrase dikhta hai, bola jaane wala word brand ke highlight rang mein chamakta hai (ek baar mein --captions ek .txt script hona chahiye, .srt nahi)")
        s.add_argument("--brand", help="brands/<naam>.json (kundlirahasya, easymeds, theskills)")
        s.add_argument("--aspect", default="9:16", choices=ASPECTS)
        s.add_argument("--out", default="output/video.mp4")
        s.add_argument("--grade", choices=list(GRADES), help="color look: natural (halka white-balance/contrast, koi tint nahi) / warm / cinema / bright / punch")
        s.add_argument("--logo", help="logo.png (transparent best) watermark")
        s.add_argument("--logo-pos", default="br", choices=list(LOGO_POS), help="br/bl/tr/tl")
        s.add_argument("--logo-size", type=float, default=0.2, help="logo width, frame ka fraction (0.2)")
        s.add_argument("--hook", help="shuru ke 2.5 sec me upar bada text")
        s.add_argument("--cta", help="aakhir ke 3 sec ka text; 'site' likho to brand ki website")
        s.add_argument("--fade", action="store_true", help="shuru/ant me fade in-out")
        s.add_argument("--normalize", action="store_true", help="awaaz ki loudness barabar (-16 LUFS)")
        s.add_argument("--preset", choices=list(PRESETS),
                       help="ek word mein pura look: clean/pop/cinematic/kinetic (grade+fade+normalize+karaoke bundle, jo khud --grade de wo usi ka rahega)")

    s = sp.add_parser("slideshow"); s.add_argument("--images", nargs="+", required=True)
    s.add_argument("--sec", type=float, default=4, help="har image kitne sec (voice ho to auto)")
    s.add_argument("--plain", action="store_true",
                   help="purana seedha center-zoom (bina subject-aware centre, bina grain/vignette)")
    common(s); s.set_defaults(f=cmd_slideshow)
    s = sp.add_parser("reel"); s.add_argument("--clips", nargs="+", required=True)
    s.add_argument("--xfade", type=float, default=0, help="clips ke beech transition (sec), jaise 0.5")
    s.add_argument("--transition", default="fade", help="fade, dissolve, wipeleft, slideleft, circleopen, ...")
    s.add_argument("--auto-reframe", action="store_true",
                   help="plain center-crop ki jagah subject dhoondh kar crop karo (16:9<->9:16/1:1 ke liye)")
    common(s); s.set_defaults(f=cmd_reel)
    s = sp.add_parser("textcards"); s.add_argument("--script", required=True, help="har line ek card")
    s.add_argument("--sec", type=float, default=3); common(s); s.set_defaults(f=cmd_textcards)
    s = sp.add_parser("shorts"); s.add_argument("--input", required=True); s.add_argument("--outdir", default="output/shorts")
    s.add_argument("--seg", type=int, default=45); s.add_argument("--start", type=float, default=0)
    s.add_argument("--count", type=int, help="max kitne shorts"); s.add_argument("--blur", action="store_true", help="blur background, poori frame dikhao")
    s.add_argument("--auto-reframe", action="store_true", help="har short ka crop subject dekh kar lagao, center se nahi")
    s.set_defaults(f=cmd_shorts)
    s = sp.add_parser("captions"); s.add_argument("--script", required=True); s.add_argument("--seconds", type=float)
    s.add_argument("--audio"); s.add_argument("--words", type=int, default=6); s.add_argument("--out", default="output/captions.srt")
    s.add_argument("--karaoke", action="store_true", help="reel-wala word-highlight style (.ass banta hai, --brand ka 'highlight' rang use hota hai)")
    s.add_argument("--brand", help="brands/<naam>.json — --karaoke ke liye highlight rang yahan se aata hai")
    s.add_argument("--aspect", default="9:16", choices=ASPECTS, help="--karaoke ke font/margin size isi se calculate hote hain")
    s.set_defaults(f=cmd_captions)
    s = sp.add_parser("edit", help="SRT se line delete karo -> wahi hissa video se bhi kat jayega (text-based editing)")
    s.add_argument("--video", required=True); s.add_argument("--srt", required=True,
                   help="caption .srt jisme se tumne unwanted lines delete kar di hain")
    s.add_argument("--pad", type=float, default=0.12, help="har kept segment ke start/end mein itna extra second")
    s.add_argument("--out", required=True)
    s.set_defaults(f=cmd_edit)
    import vs_build, vs_web, vs_image; vs_build.add_parser(sp, ASPECTS); vs_web.add_parser(sp); vs_image.add_parser(sp, ASPECTS)
    a = p.parse_args()
    if getattr(a, "mood", None) and not getattr(a, "music", None):
        a.music = pick_mood(a.mood); print("Mood music:", a.music)
    if a.f is not vs_image.cmd_image: need("ffprobe")
    a.f(a)


if __name__ == "__main__":
    main()

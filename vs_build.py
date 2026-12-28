"""vs_build: 'build' subcommand — ek command mein poora branded video (CapCut jaisa nateeja).

Input: scenes.json (har scene: clip, say (bolne wala text), text (screen par animated), sec (optional)).
Karta hai: clips normalize + transitions, animated on-screen text, karaoke captions (word highlight),
ek hi full-frame overlay PNG (vs_overlay.py: logo+naam+site, YT, bottom bar IG/site/FB), awaaz (highpass + loudnorm,
music par sidechain ducking), AI watermark delogo (optional), pre-render ffprobe checks (preflight),
honest-marketing lint, aur aakhir mein ek 4x2 QA contact-sheet PNG.
Sirf Python standard library + ffmpeg (+ rsvg-convert overlay ke liye).
"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vs_overlay

HERE = Path(__file__).resolve().parent
ASPECTS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
FPS = 30


def _run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg error:\n" + " ".join(map(str, cmd))[:600] + "\n" + r.stderr[-1500:])
    return r


def _dur(path):
    r = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
    return float(r.stdout.strip())


def _ass_col(hexcol, alpha=0):
    h = hexcol.lstrip("#")
    return f"&H{alpha:02X}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def _t(sec):
    cs = int(round(sec * 100)); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def _esc(txt):
    return txt.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def _karaoke(say, dur, hold=0.15):
    """Words ko bolne ke time par barabar baant kar \\kf tags (lambai ke hisaab se). Chhote chunks mein todta hai."""
    words = say.split()
    if not words:
        return []
    chunks = [words[i:i + 5] for i in range(0, len(words), 5)]
    wts = [sum(max(len(w), 2) for w in c) for c in chunks]
    scale = max(dur - hold, 0.5) / sum(wts)
    out, t = [], 0.0
    for c, wt in zip(chunks, wts):
        d = wt * scale
        ws = [max(len(w), 2) for w in c]
        tot = sum(ws)
        body = " ".join("{\\kf%d}%s" % (max(int(round(d * x / tot * 100)), 1), _esc(w)) for w, x in zip(c, ws))
        out.append((t, t + d, body))
        t += d
    return out


def _karaoke_words(words, st, du, hold=0.15):
    """Asli word timestamps (tools/whisper_srt.py) se karaoke. words = [{"w","s","e"}...] poori video ke time mein."""
    ws = [x for x in words if st - 0.05 <= x["s"] < st + du]
    if not ws:
        return None
    out = []
    for i in range(0, len(ws), 5):
        c = ws[i:i + 5]
        a = max(c[0]["s"] - st, 0.0)
        b = min(c[-1]["e"] - st, du)
        parts = []
        for j, x in enumerate(c):
            nxt = c[j + 1]["s"] if j + 1 < len(c) else x["e"]
            parts.append("{\\kf%d}%s" % (max(int(round((nxt - x["s"]) * 100)), 1), _esc(x["w"])))
        out.append((a, max(b, a + 0.2), " ".join(parts)))
    return out


# Honest-marketing lint (standing rule). Ye shabd video text/bolne wale text mein aaye to build ruk jata hai.
BANNED = [
    (r"\bfree\b|मुफ़?्त|मुफ्त|फ्री|निःशुल्क|नि:शुल्क", "'free/मुफ़्त' shabd mana hai"),
    (r"guarantee|गारंटी|पक्का\s+(रिज़ल्ट|नतीजा|फल)", "pakke result/guarantee ka vaada mana hai"),
    (r"आख़िरी\s+मौका|आखिरी\s+मौका|सिर्फ\s+आज|last\s+chance|hurry", "nakli urgency/deadline mana hai"),
    (r"बर्बाद|सर्वनाश|अशुभ\s+होगा|मौत|तबाह|कंगाल\s+हो", "darr dikha kar bechna mana hai"),
    (r"fake\s+review|\d+\s*\+?\s*(happy|खुश)\s*(customers|ग्राहक)", "nakli review/dawa mana hai"),
]


def lint_scenes(scenes, strict=True):
    errs, warns = [], []
    for i, sc in enumerate(scenes, 1):
        for key in ("text", "say"):
            for pat, why in BANNED:
                if sc.get(key) and re.search(pat, sc[key], re.I):
                    errs.append(f"scene {i} [{key}]: {why}: '{sc[key][:50]}'")
        if not (sc.get("text") or "").strip():
            (errs if strict else warns).append(f"scene {i}: screen par animated text nahi (standing rule 3). 'text' likho.")
    return errs, warns


def _probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,avg_frame_rate:format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    try:
        j = json.loads(r.stdout)
        st = j["streams"][0]
        n, d = st["avg_frame_rate"].split("/")
        fps = float(n) / float(d) if float(d) else 0.0
        return {"w": int(st["width"]), "h": int(st["height"]), "fps": fps, "dur": float(j["format"]["duration"])}
    except Exception:
        return None


def preflight(scenes, base, w, h, voice=None, strict=True):
    """Render se pehle ffprobe: missing clip, resolution, fps, duration. Errors par build ruk jata hai."""
    errs, warns = lint_scenes(scenes, strict)
    total = 0.0
    for i, sc in enumerate(scenes, 1):
        sec = float(sc["sec"]) if sc.get("sec") else None
        if sc.get("clip"):
            cp = base / sc["clip"]
            if not cp.exists():
                errs.append(f"scene {i}: clip nahi mili: {cp}"); total += sec or 4.0; continue
            pr = _probe(cp)
            if not pr:
                errs.append(f"scene {i}: clip padhi nahi ja rahi (ffprobe fail): {cp.name}"); total += sec or 4.0; continue
            if pr["w"] < w // 2 or pr["h"] < h // 2:
                errs.append(f"scene {i}: {cp.name} bahut chhoti hai ({pr['w']}x{pr['h']}), chahiye ~{w}x{h}")
            elif (pr["w"], pr["h"]) != (w, h):
                warns.append(f"scene {i}: {cp.name} {pr['w']}x{pr['h']} hai, {w}x{h} par scale+crop hogi")
            if pr["fps"] < 20 or pr["fps"] > 61:
                warns.append(f"scene {i}: {cp.name} fps {pr['fps']:.1f} ajeeb hai (output {FPS} fps)")
            if pr["dur"] < 0.5:
                errs.append(f"scene {i}: {cp.name} sirf {pr['dur']:.2f}s ki hai")
            if sec and pr["dur"] + 0.05 < sec:
                warns.append(f"scene {i}: {cp.name} {pr['dur']:.1f}s ki hai par sec={sec:g}; clip dohrayegi (slow-motion nahi)")
            if pr["w"] / pr["h"] > 1.2 and h > w:
                warns.append(f"scene {i}: {cp.name} landscape hai, 9:16 mein crop hogi (kinare kat sakte hain)")
            total += sec or pr["dur"]
        else:
            total += sec or 4.0
    if voice:
        vp = Path(voice)
        if not vp.exists():
            errs.append(f"voice file nahi mili: {vp}")
        else:
            vd = _dur(vp)
            if vd > total + 0.3:
                warns.append(f"voice ({vd:.1f}s) scenes ({total:.1f}s) se lambi hai; aakhir ki awaaz kat jayegi")
    if shutil.which("fc-list"):
        fl = subprocess.run(["fc-list", ":lang=hi", "family"], capture_output=True, text=True).stdout
        if not fl.strip():
            warns.append("Devanagari font nahi mila (Mac par Kohinoor Devanagari hota hai). Hindi text dabbe (tofu) dikh sakta hai")
    return errs, warns


def qa_sheet(video, w, h, out_png=None):
    """4x2 contact sheet: 8 frames ek PNG mein (logo/text/bar/center khaali? ek nazar mein)."""
    out_png = Path(out_png) if out_png else Path(video).with_suffix("").parent / (Path(video).stem + "_qa.png")
    tot = _dur(video)
    pts = [min(max(tot * f, 0.4), max(tot - 0.2, 0.4)) for f in (0.02, 0.15, 0.30, 0.45, 0.60, 0.75, 0.88, 0.99)]
    tw = 270 if h >= w else 480
    th = int(tw * h / w)
    cmd = ["ffmpeg", "-y"]
    for t in pts:
        cmd += ["-ss", f"{t:.2f}", "-i", video]
    fc = [f"[{i}:v]scale={tw}:{th},setsar=1[s{i}]" for i in range(8)]
    lay = "|".join(f"{(i % 4) * tw}_{(i // 4) * th}" for i in range(8))
    fc.append("".join(f"[s{i}]" for i in range(8)) + f"xstack=inputs=8:layout={lay}[o]")
    _run(cmd + ["-filter_complex", ";".join(fc), "-map", "[o]", "-frames:v", "1", out_png])
    return out_png


def build_ass(scenes, starts, durs, total, w, h, brand, opts):
    s = min(w, h) / 1080.0
    font = brand.get("font", "Arial")
    fg, hi = brand.get("fg", "#FFE9A8"), brand.get("highlight", "#FFD54A")
    cap = int(brand.get("caption_size", 62) * s * 1.05)
    txt = int(brand.get("scene_text_size", 74) * s)
    chip = int(46 * s)
    L = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        f"Style: Cap,{font},{cap},{_ass_col(hi)},{_ass_col('#FFFFFF')},{_ass_col('#000000')},{_ass_col('#000000',128)},1,0,0,0,100,100,0,0,1,{3*s:.1f},{1*s:.1f},2,{int(60*s)},{int(60*s)},{int(h*0.17)},1",
        f"Style: Txt,{font},{txt},{_ass_col(hi)},{_ass_col(hi)},{_ass_col('#1A0B3B')},{_ass_col('#000000',100)},1,0,0,0,100,100,0,0,1,{4*s:.1f},{2*s:.1f},8,{int(70*s)},{int(70*s)},0,1",
        f"Style: Chip,Arial,{chip},{_ass_col('#FFFFFF')},{_ass_col('#FFFFFF')},{_ass_col(brand.get('chip','#2B1055'),40)},{_ass_col('#000000',255)},1,0,0,0,100,100,1,0,3,{10*s:.0f},0,4,0,0,0,1",
        f"Style: Site,Arial,{int(50*s)},{_ass_col('#FFFFFF')},{_ass_col('#FFFFFF')},{_ass_col('#000000')},{_ass_col('#000000',255)},1,0,0,0,100,100,1,0,1,{2*s:.1f},0,2,0,0,{int(30*s)},1",
        f"Style: End,{font},{int(86*s)},{_ass_col(hi)},{_ass_col(hi)},{_ass_col('#1A0B3B')},{_ass_col('#000000',128)},1,0,0,0,100,100,0,0,1,{5*s:.1f},{2*s:.1f},2,{int(60*s)},{int(60*s)},{int(h*0.30)},1",
        "", "[Events]", "Format: Layer,Start,End,Name,Style,MarginL,MarginR,MarginV,Effect,Text",
    ]
    ev = lambda a, b, st, tx: L.append(f"Dialogue: 0,{_t(a)},{_t(b)},{st},{st},0,0,0,,{tx}")
    cx = w // 2
    for sc, st, du in zip(scenes, starts, durs):
        if sc.get("text"):
            y0 = int(h * 0.19) + int(40 * s); y1 = int(h * 0.19)
            a, b = st + 0.15, st + du - 0.1
            ev(a, b, "Txt", "{\\an8\\fad(350,300)\\move(%d,%d,%d,%d,0,450)}%s" % (cx, y0, cx, y1, _esc(sc["text"])))
        if sc.get("say") and not opts.get("no_captions"):
            ks = _karaoke_words(opts["words"], st, du) if opts.get("words") else None
            for a, b, body in (ks or _karaoke(sc["say"], du)):
                ev(st + a, st + b + 0.15, "Cap", "{\\an2\\fad(120,120)}" + body)
    # logo/naam/site/bottom bar ab vs_overlay ke ek PNG mein hain (yahan nahi)
    # end card: ek ke baad ek
    ec = opts.get("end_items") or []
    if ec:
        t0 = total - 1.2 * len(ec) - 1.0
        for i, item in enumerate(ec):
            a = max(t0 + i * 1.2, 0); b = total
            ev(a, b, "End", "{\\an2\\fad(300,0)\\move(%d,%d,%d,%d,0,350)}%s" % (cx, int(h * 0.62 - i * 0), cx, int(h * 0.58 - i * 0), _esc(item)) if False else
               "{\\an2\\pos(%d,%d)\\fad(300,0)\\t(0,350,\\fscx115\\fscy115)\\t(350,600,\\fscx100\\fscy100)}%s" % (cx, int(h * 0.66 - (len(ec) - 1 - i) * 100 * s), _esc(item)))
    return "\n".join(L) + "\n"


def cmd_build(a):
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            sys.exit(f"'{t}' nahi mila. Mac par: brew install ffmpeg")
    sj = json.loads(Path(a.scenes).read_text(encoding="utf-8"))
    scenes = sj["scenes"] if isinstance(sj, dict) else sj
    brand_p = HERE / "brands" / f"{a.brand}.json"
    if not brand_p.exists():
        sys.exit(f"Brand '{a.brand}' nahi mila.")
    brand = json.loads(brand_p.read_text(encoding="utf-8"))
    w, h = ASPECTS[a.aspect]
    base = Path(a.scenes).resolve().parent
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    errs, warns = preflight(scenes, base, w, h, a.voice, strict=not a.no_strict)
    for m in warns:
        print("  ! " + m)
    if errs:
        sys.exit("Preflight FAIL (render shuru nahi hua):\n" + "\n".join("  x " + m for m in errs))
    print(f"Preflight OK: {len(scenes)} scenes, {len(warns)} warning")
    words = None
    if a.words:
        wj = json.loads(Path(a.words).read_text(encoding="utf-8"))
        words = wj["words"] if isinstance(wj, dict) else wj
    tmp = Path(tempfile.mkdtemp(prefix="vsb_"))
    x = a.xfade
    try:
        # 1) durations
        durs = []
        for sc in scenes:
            cp = (base / sc["clip"]) if sc.get("clip") else None
            sc["_clip"] = cp if cp and cp.exists() else None
            if sc.get("clip") and not cp.exists():
                sys.exit(f"Clip nahi mili: {cp}")
            durs.append(float(sc["sec"]) if sc.get("sec") else (_dur(cp) if cp else 4.0))
        starts = [sum(durs[:i]) for i in range(len(durs))]
        total = sum(durs)
        # 2) normalize each clip to duration d (+x tail), silent
        paths = []
        for i, (sc, d) in enumerate(zip(scenes, durs)):
            L = d + (x if i < len(scenes) - 1 else 0)
            o = tmp / f"c{i}.mp4"
            vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS},setsar=1,format=yuv420p"
            if a.delogo:
                vf = f"delogo={a.delogo}," + vf if False else vf + f",delogo={a.delogo}"
            if sc["_clip"]:
                _run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", sc["_clip"], "-an", "-t", f"{L:.3f}", "-vf", vf,
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", o])
            else:
                col = brand.get("bg", "#2B1055").lstrip("#")
                _run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x{col}:s={w}x{h}:r={FPS}:d={L:.3f}", "-c:v", "libx264",
                      "-pix_fmt", "yuv420p", o])
            paths.append(o)
        # 3) join (xfade) -> video
        joined = tmp / "joined.mp4"
        if x > 0 and len(paths) > 1:
            cmd = ["ffmpeg", "-y"]
            for p in paths:
                cmd += ["-i", p]
            fcx, prev = [], "0:v"
            for k in range(1, len(paths)):
                lbl = f"x{k}"
                fcx.append(f"[{prev}][{k}:v]xfade=transition={a.transition}:duration={x:.3f}:offset={starts[k]:.3f}[{lbl}]")
                prev = lbl
            _run(cmd + ["-filter_complex", ";".join(fcx), "-map", f"[{prev}]", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "20", "-pix_fmt", "yuv420p", joined])
        else:
            (tmp / "l.txt").write_text("\n".join(f"file '{p}'" for p in paths))
            _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", tmp / "l.txt", "-c", "copy", joined])
        # 4) ass + overlay + audio
        end_items = []
        if a.platform == "youtube":
            end_items = ["सब्सक्राइब करें", "इंस्टाग्राम पर फ़ॉलो करें", "बेल आइकन दबाएँ"]
        # instagram/none: end card nahi (beech ka frame hamesha khaali)
        (tmp / "t.ass").write_text(build_ass(scenes, starts, durs, total, w, h, brand,
                                             {"end_items": end_items, "no_captions": a.no_captions, "words": words}), encoding="utf-8")
        logo = Path(a.logo) if a.logo else (HERE / brand["logo"] if brand.get("logo") else None)
        ov = vs_overlay.make_overlay(brand, w, h, tmp / "overlay.png", logo)
        cmd = ["ffmpeg", "-y", "-i", joined, "-loop", "1", "-i", ov]
        idx, vi, mi = 2, None, None
        if a.voice:
            cmd += ["-i", a.voice]; vi = idx; idx += 1
        if a.music:
            cmd += ["-stream_loop", "-1", "-i", a.music]; mi = idx; idx += 1
        # ek hi full-frame overlay (0:0): logo+naam+site, YT, bottom bar. Beech khaali.
        fc = ["[0:v][1:v]overlay=0:0:shortest=1[lo]", "[lo]ass=t.ass[v]"]
        amap = None
        VOICE = "highpass=f=80,loudnorm=I=-12:TP=-1.0:LRA=7,apad"  # apad: loudnorm kabhi tail kaat deta hai; -t se video ke barabar katega
        if vi and mi:
            # music voice ke saath ghatta hai (sidechain ducking), voice ke baad wapas aata hai
            fc.append(f"[{vi}:a]{VOICE},asplit=2[v1][v2];[{mi}:a]volume=0.35[m];"
                      "[m][v2]sidechaincompress=threshold=0.04:ratio=8:attack=20:release=500[md];"
                      "[v1][md]amix=inputs=2:duration=first:normalize=0[a]"); amap = "[a]"
        elif vi:
            fc.append(f"[{vi}:a]{VOICE}[a]"); amap = "[a]"
        elif mi:
            fc.append(f"[{mi}:a]volume=0.3[a]"); amap = "[a]"
        cmd += ["-filter_complex", ";".join(fc), "-map", "[v]"]
        if amap:
            cmd += ["-map", amap, "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-t", f"{total:.3f}",
                "-movflags", "+faststart", out.resolve()]
        _run(cmd, cwd=tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Ban gaya: {out}  ({total:.1f} sec, {len(scenes)} scenes)")
    if not a.no_check:
        print("QA contact sheet: " + str(qa_sheet(out, w, h)))


def add_parser(sp, ASPECTS_, defaults=None):
    s = sp.add_parser("build", help="scenes.json se poora branded video (captions, transitions, logo, end card)")
    s.add_argument("--scenes", required=True, help="scenes.json (templates/example-scenes.json dekho)")
    s.add_argument("--brand", default="kundlirahasya")
    s.add_argument("--voice"); s.add_argument("--music")
    s.add_argument("--logo", help="logo overlay png (default: brand ka)")
    s.add_argument("--aspect", default="9:16", choices=list(ASPECTS))
    s.add_argument("--platform", default="none", choices=["youtube", "instagram", "none"], help="end card: default none (Instagram Reels mein beech mein end card kabhi nahi). youtube = subscribe/bell card")
    s.add_argument("--xfade", type=float, default=0.4)
    s.add_argument("--transition", default="fade")
    s.add_argument("--delogo", help="AI watermark hatao: x=568:y=1126:w=64:h=64")
    s.add_argument("--no-captions", action="store_true"); s.add_argument("--no-check", "--no-qa", dest="no_check", action="store_true", help="QA contact sheet mat banao")
    s.add_argument("--words", help="words.json (tools/whisper_srt.py): asli word timing se captions")
    s.add_argument("--no-strict", action="store_true", help="text-less scene sirf warning (default: error)")
    s.add_argument("--out", default="output/build.mp4")
    s.set_defaults(f=cmd_build)

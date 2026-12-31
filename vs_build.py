"""vs_build: 'build' subcommand — ek command mein poora branded video (CapCut jaisa nateeja).

Input: scenes.json (har scene: clip, say (bolne wala text), text (screen par animated), sec (optional)).
Karta hai: clips normalize + transitions, animated on-screen text, karaoke captions (word highlight),
logo top-left + English naam chip, bottom bar (site), end card (subscribe/follow/bell), awaaz loudnorm,
AI watermark delogo (optional), aur aakhir mein frame check (frames + top-left crop).
Sirf Python standard library + ffmpeg.
"""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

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
            for a, b, body in _karaoke(sc["say"], du):
                ev(st + a, st + b + 0.15, "Cap", "{\\an2\\fad(120,120)}" + body)
    # brand: naam chip (logo ke bagal, x >= 230 @1080), website neeche beech mein
    name = opts.get("chip_text") or brand.get("name_en", "Kundli Rahasya")
    ev(0, total, "Chip", "{\\an4\\pos(%d,%d)\\fad(500,0)}%s" % (int(232 * s), int(120 * s), name))
    ev(0, total, "Site", "{\\an2\\pos(%d,%d)}%s" % (cx, h - int(30 * s), brand.get("site", "")))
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
        elif a.platform == "instagram":
            end_items = ["फ़ॉलो करें"]
        (tmp / "t.ass").write_text(build_ass(scenes, starts, durs, total, w, h, brand,
                                             {"end_items": end_items, "no_captions": a.no_captions}), encoding="utf-8")
        logo = Path(a.logo) if a.logo else (HERE / brand["logo"] if brand.get("logo") else None)
        cmd = ["ffmpeg", "-y", "-i", joined]
        idx, vi, mi, li = 1, None, None, None
        if a.voice:
            cmd += ["-i", a.voice]; vi = idx; idx += 1
        if a.music:
            cmd += ["-stream_loop", "-1", "-i", a.music]; mi = idx; idx += 1
        if logo and logo.exists():
            cmd += ["-loop", "1", "-i", logo]; li = idx; idx += 1
        s = min(w, h) / 1080.0
        fc, cur = [], "0:v"
        fc.append(f"[{cur}]drawbox=x=0:y=ih-{int(110*s)}:w=iw:h={int(110*s)}:color=black@0.55:t=fill[bar]"); cur = "bar"
        if li:
            fc.append(f"[{li}:v]crop=220:220:0:0,scale={int(220*s)}:-1,format=rgba[lg]")
            fc.append(f"[{cur}][lg]overlay=0:0:shortest=1[lo]"); cur = "lo"
        fc.append(f"[{cur}]ass=t.ass[v]")
        amap = None
        if vi and mi:
            fc.append(f"[{vi}:a]loudnorm=I=-12:TP=-1.0:LRA=7[va];[{mi}:a]volume=0.15[ma];[va][ma]amix=inputs=2:duration=first:normalize=0[a]"); amap = "[a]"
        elif vi:
            fc.append(f"[{vi}:a]loudnorm=I=-12:TP=-1.0:LRA=7[a]"); amap = "[a]"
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
        frame_check(out, w, h)


def frame_check(video, w, h):
    """6-7 frames + top-left crop nikaalta hai (logo/naam/bottom bar/text kata to nahi)."""
    d = Path(video).with_suffix("").as_posix() + "_check"
    Path(d).mkdir(parents=True, exist_ok=True)
    tot = _dur(video)
    pts = [0.5, tot * 0.2, tot * 0.4, tot * 0.6, tot * 0.8, max(tot - 2.5, 0.5), max(tot - 0.4, 0.5)]
    for i, t in enumerate(pts, 1):
        _run(["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", f"scale={w//2}:-1", f"{d}/f{i}.png"])
    _run(["ffmpeg", "-y", "-ss", "1.0", "-i", video, "-frames:v", "1", "-vf", f"crop={w//2}:{int(260*min(w,h)/1080)}:0:0", f"{d}/topleft.png"])
    print(f"Frame check: {d}/ (f1..f7.png + topleft.png)")


def add_parser(sp, ASPECTS_, defaults=None):
    s = sp.add_parser("build", help="scenes.json se poora branded video (captions, transitions, logo, end card)")
    s.add_argument("--scenes", required=True, help="scenes.json (templates/example-scenes.json dekho)")
    s.add_argument("--brand", default="kundlirahasya")
    s.add_argument("--voice"); s.add_argument("--music")
    s.add_argument("--mood", help="input/sounds/<mood>/ se music (horror, romantic, ...); --music diya ho to wahi")
    s.add_argument("--logo", help="logo overlay png (default: brand ka)")
    s.add_argument("--aspect", default="9:16", choices=list(ASPECTS))
    s.add_argument("--platform", default="youtube", choices=["youtube", "instagram", "none"], help="end card ke shabd")
    s.add_argument("--xfade", type=float, default=0.4)
    s.add_argument("--transition", default="fade")
    s.add_argument("--delogo", help="AI watermark hatao: x=568:y=1126:w=64:h=64")
    s.add_argument("--no-captions", action="store_true"); s.add_argument("--no-check", action="store_true")
    s.add_argument("--out", default="output/build.mp4")
    s.set_defaults(f=cmd_build)

import cv2, numpy as np, subprocess, math, random, sys, os
from PIL import Image, ImageDraw, ImageFont, features

W, H, FPS = 1080, 1920, 30
D = "/mnt/user-data/uploads/Downloads/"
FB = "/tmp/fnt/node_modules/@expo-google-fonts/noto-sans-devanagari/700Bold/NotoSansDevanagari_700Bold.ttf"
FX = "/tmp/fnt/node_modules/@expo-google-fonts/noto-sans-devanagari/800ExtraBold/NotoSansDevanagari_800ExtraBold.ttf"
def font(sz, bold=True):
    return ImageFont.truetype(FX if bold else FB, sz, layout_engine=ImageFont.Layout.RAQM)

B = [0, 8.3, 11.2, 18.2, 24.7, 31.2, 38.77]
TOTAL = 38.77
TH = 0.25  # transition half width

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def clamp01(x): return max(0.0, min(1.0, x))

# ---------- helpers ----------
def pil2bgra(im):
    a = np.array(im.convert("RGBA"))
    return cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)

def blend_rgba(dst, src_bgra, x, y, alpha=1.0):
    """alpha-composite BGRA src onto BGR dst at (x,y) (clipped)."""
    h, w = src_bgra.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, dst.shape[1]), min(y + h, dst.shape[0])
    if x0 >= x1 or y0 >= y1 or alpha <= 0: return
    s = src_bgra[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    d = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (d * (1 - a) + s[:, :, :3].astype(np.float32) * a).astype(np.uint8)

def text_img(txt, size, fill, stroke=0, stroke_fill=(0, 0, 0), maxw=940, shadow=True, line_gap=1.25):
    f = font(size)
    words = txt.split(" "); lines = []; cur = ""
    dm = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for w_ in words:
        t = (cur + " " + w_).strip()
        if dm.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur)
    lh = int(size * line_gap)
    wmax = int(max(dm.textlength(l, font=f) for l in lines)) + 2 * (stroke + 16)
    im = Image.new("RGBA", (wmax, lh * len(lines) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw = dm.textlength(l, font=f); x = (wmax - tw) / 2; y = 8 + i * lh
        if shadow: d.text((x + 3, y + 5), l, font=f, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170))
        d.text((x, y), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

# ---------- assets ----------
def load_photo(name, inpaint_box=None):
    im = cv2.imread(D + name)
    if inpaint_box:
        m = np.zeros(im.shape[:2], np.uint8); x0, y0, x1, y1 = inpaint_box
        m[y0:y1, x0:x1] = 255
        im = cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA)
    return im

SPARK = (598, 1185, 662, 1250)  # sparkle in 756x1344 photos
PHOTO = {
    "rose": load_photo("Pink_rose_on_stone_path_c508f307.png", SPARK),
    "chairs": load_photo("Two_empty_chairs_on_rooftop_f8ac730a.png", SPARK),
    "phone": load_photo("Smartphone_and_rose_petal_on_2b4e5364.png", SPARK),
    "chai": load_photo("Steaming_chai_on_window_sill_3b3f2ceb.png", SPARK),
}
BASEZ = 1.18
BASE = {k: cv2.resize(v, (int(W * BASEZ), int(H * BASEZ)), interpolation=cv2.INTER_CUBIC) for k, v in PHOTO.items()}

class Clip:
    def __init__(self, name):
        cap = cv2.VideoCapture(D + name); self.f = []
        while True:
            ok, fr = cap.read()
            if not ok: break
            # sparkle roi inpaint (720x1280)
            roi = fr[1120:1196, 560:640].copy()
            m = np.zeros(roi.shape[:2], np.uint8); m[6:70, 8:72] = 255
            fr[1120:1196, 560:640] = cv2.inpaint(roi, m, 5, cv2.INPAINT_TELEA)
            self.f.append(cv2.resize(fr, (int(W * 1.06), int(H * 1.06)), interpolation=cv2.INTER_CUBIC))
        self.fps = 24.0
    def get(self, t, zoom=1.0):
        i = min(int(t * self.fps), len(self.f) - 1); fr = self.f[i]
        return crop_zoom(fr, zoom, 0.0, 0.0)

def crop_zoom(base, z, px, py):
    """base larger than WxH; crop window (base_w/ z...)"""
    bh, bw = base.shape[:2]
    cw, ch = bw / z, bh / z
    cx = bw / 2 + px * (bw - cw) / 2; cy = bh / 2 + py * (bh - ch) / 2
    x0 = int(max(0, min(bw - cw, cx - cw / 2))); y0 = int(max(0, min(bh - ch, cy - ch / 2)))
    crop = base[y0:y0 + int(ch), x0:x0 + int(cw)]
    return cv2.resize(crop, (W, H), interpolation=cv2.INTER_LINEAR)

CLIPS = {"steam": Clip("Steam_rising_from_chai_cup_83b75072.mp4"), "rosec": Clip("Rose_on_stone_path_19bbe95a.mp4")}

# ---------- text layers ----------
HEAD = {
    0: "किसी को चाहा, पर प्यार नहीं मिला?",
    1: "शुक्र = प्रेम का कारक",
    2: "शुक्र पर पाप ग्रहों का असर",
    3: "सातवाँ घर = जीवनसाथी",
    4: "कमज़ोर चंद्र = भावुक मन",
    5: "ये संकेत हैं, फ़ैसला नहीं",
}
HIMG = {k: pil2bgra(text_img(v, 78, (255, 255, 255, 255), stroke=0, maxw=900)) for k, v in HEAD.items()}

def draw_headline(frame, i, tl, dur):
    img = HIMG[i]; h, w = img.shape[:2]
    a_in = ease(tl / 0.5); a_out = 1.0
    x = (W - w) // 2; y = 215 - int((1 - a_in) * 50)
    # soft dark band behind headline
    blend_rgba(frame, img, x, y, a_in * a_out)
    # gold underline growing
    uw = int(min(w * 0.7, 520) * ease((tl - 0.15) / 0.6));
    if uw > 2:
        yy = y + h + 6
        cv2.rectangle(frame, (W // 2 - uw // 2, yy), (W // 2 + uw // 2, yy + 6), (60, 190, 255), -1, cv2.LINE_AA)

CHIPS = {}
def chip(txt):
    if txt in CHIPS: return CHIPS[txt]
    f = font(46); dm = ImageDraw.Draw(Image.new("RGBA", (5, 5))); tw = int(dm.textlength(txt, font=f))
    im = Image.new("RGBA", (tw + 70, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, tw + 69, 95), 48, fill=(25, 10, 45, 215), outline=(255, 200, 90, 255), width=3)
    d.text((35, 12), txt, font=f, fill=(255, 235, 170, 255))
    CHIPS[txt] = pil2bgra(im); return CHIPS[txt]

# ---------- graphics ----------
def glow_add(frame, layer, k=21, gain=0.9):
    g = cv2.GaussianBlur(layer, (0, 0), k / 3.0)
    cv2.add(frame, cv2.convertScaleAbs(g, alpha=gain), frame)
    cv2.add(frame, layer, frame)

def venus_layer(cx, cy, r, tl, dark=0.0, rings=True):
    L = np.zeros((H, W, 3), np.uint8)
    col = (int(120 + 80 * (1 - dark)), int(120 - 60 * dark + 40), int(255 - 120 * dark))  # pinkish -> dim
    col = (190, 110, 255) if dark < 0.5 else (110, 70, 150)
    cv2.circle(L, (cx, cy), r, col, 10, cv2.LINE_AA)
    cv2.line(L, (cx, cy + r), (cx, cy + r + int(r * 1.45)), col, 10, cv2.LINE_AA)
    cv2.line(L, (cx - int(r * .55), cy + r + int(r * .85)), (cx + int(r * .55), cy + r + int(r * .85)), col, 10, cv2.LINE_AA)
    if rings:
        for k in range(3):
            ph = ((tl * 0.7 + k / 3) % 1.0); rr = int(r * (1.2 + ph * 1.6)); a = (1 - ph) * 0.6
            ring = np.zeros_like(L); cv2.circle(ring, (cx, cy), rr, (210, 140, 255), 4, cv2.LINE_AA)
            cv2.add(L, cv2.convertScaleAbs(ring, alpha=a), L)
    return L

def moon_layer(cx, cy, r, tl):
    L = np.zeros((H, W, 3), np.uint8)
    cv2.circle(L, (cx, cy), r, (170, 225, 255), -1, cv2.LINE_AA)
    cv2.circle(L, (cx + int(r * .45), cy - int(r * .1)), int(r * .88), (0, 0, 0), -1, cv2.LINE_AA)
    pulse = 0.75 + 0.25 * math.sin(tl * 3)
    return cv2.convertScaleAbs(L, alpha=pulse)

def chart_layer(tl, cx=540, cy=800, s=300):
    L = np.zeros((H, W, 3), np.uint8)
    P = lambda dx, dy: (cx + int(dx * s), cy + int(dy * s))
    segs = [(P(-1, -1), P(1, -1)), (P(1, -1), P(1, 1)), (P(1, 1), P(-1, 1)), (P(-1, 1), P(-1, -1)),
            (P(0, -1), P(1, 0)), (P(1, 0), P(0, 1)), (P(0, 1), P(-1, 0)), (P(-1, 0), P(0, -1)),
            (P(-1, -1), P(1, 1)), (P(1, -1), P(-1, 1))]
    gold = (80, 200, 255)
    for i, (a, b) in enumerate(segs):
        p = ease((tl - 0.25 - i * 0.08) / 0.5)
        if p > 0:
            e = (int(a[0] + (b[0] - a[0]) * p), int(a[1] + (b[1] - a[1]) * p))
            cv2.line(L, a, e, gold, 6, cv2.LINE_AA)
    # house 7 highlight
    if tl > 1.3:
        poly = np.array([P(0, 1), P(.5, .5), P(0, 0), P(-.5, .5)], np.int32)
        k = ease((tl - 1.3) / 0.6) * (0.65 + 0.35 * math.sin(tl * 4))
        fill = np.zeros_like(L); cv2.fillPoly(fill, [poly], (170, 80, 255)); cv2.add(L, cv2.convertScaleAbs(fill, alpha=k * 0.75), L)
    return L

def chart_labels(frame, tl, cx=540, cy=800, s=300):
    if tl > 0.9:
        a = ease((tl - 0.9) / 0.4)
        blend_rgba(frame, chip_small("1"), cx - 36, cy - int(s * .52) - 30, a)
    if tl > 1.3:
        blend_rgba(frame, chip_small("7"), cx - 36, cy + int(s * .5) - 30, ease((tl - 1.3) / 0.4))
    # malefics drift into 7th house
    for j, (nm, dx0) in enumerate([("रा", -330), ("शनि", 330), ("के", 0)]):
        t0 = 3.0 + j * 0.5
        if tl > t0:
            p = ease((tl - t0) / 0.8)
            tx = cx + [-60, 55, 0][j]; ty = cy + int(s * .5) + [-5, 10, 70][j]
            sx = cx + dx0; sy = cy + int(s * 1.35)
            x = int(sx + (tx - sx) * p); y = int(sy + (ty - sy) * p)
            blend_rgba(frame, dot(nm), x - 45, y - 45, p)

SM = {}
def chip_small(t):
    if t in SM: return SM[t]
    im = Image.new("RGBA", (72, 72), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(44)
    d.ellipse((2, 2, 70, 70), fill=(30, 10, 55, 230), outline=(255, 210, 100, 255), width=3)
    tw = d.textlength(t, font=f); d.text(((72 - tw) / 2, 6), t, font=f, fill=(255, 240, 190, 255))
    SM[t] = pil2bgra(im); return SM[t]
DT = {}
def dot(t):
    if t in DT: return DT[t]
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(30 if len(t) > 1 else 36)
    d.ellipse((2, 2, 88, 88), fill=(15, 5, 30, 245), outline=(180, 120, 255, 255), width=4)
    tw = d.textlength(t, font=f); d.text(((90 - tw) / 2, 20), t, font=f, fill=(235, 220, 255, 255))
    DT[t] = pil2bgra(im); return DT[t]

# phone chat
PQ = np.float32([[335, 418], [607, 472], [432, 922], [117, 833]]) * (W * BASEZ / 756.0)
CHAT_W, CHAT_H = 400, 860
MSGS = [("सुनो… एक बात कहनी थी", 1.0), ("क्या तुम ठीक हो?", 2.2), ("बस एक जवाब दे दो…", 3.4)]
def chat_flat(tl):
    im = Image.new("RGB", (CHAT_W, CHAT_H), (236, 232, 228)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, CHAT_W, 110), fill=(250, 248, 246))
    d.ellipse((24, 52, 76, 104), fill=(190, 185, 180))
    d.text((92, 56), "वो", font=font(34), fill=(40, 35, 35))
    d.rounded_rectangle((120, 8, 280, 44), 18, fill=(12, 12, 14))
    f = font(31); y = 150
    for txt, t0 in MSGS:
        if tl < t0: continue
        p = ease((tl - t0) / 0.35); tw = d.textlength(txt, font=f)
        x1 = CHAT_W - 24; x0 = x1 - tw - 36; yy = y + int((1 - p) * 30)
        lay = Image.new("RGBA", (CHAT_W, CHAT_H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x0, yy, x1, yy + 72), 30, fill=(120, 205, 110, int(255 * p)))
        ld.text((x0 + 18, yy + 4), txt, font=f, fill=(15, 30, 15, int(255 * p)))
        im.paste(lay, (0, 0), lay); y += 98
    if tl > 4.2:
        p = ease((tl - 4.2) / 0.4); lay = Image.new("RGBA", (CHAT_W, CHAT_H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((CHAT_W - 24 - ld.textlength("देखा गया  ✓✓  2:14", font=font(22)), y - 8), "देखा गया  ✓✓  2:14", font=font(22), fill=(110, 105, 100, int(255 * p)))
        im.paste(lay, (0, 0), lay)
    d.rounded_rectangle((20, 780, 380, 836), 28, fill=(222, 218, 214))
    return np.array(im)[:, :, ::-1]

glare = None
def phone_frame(tl):
    base = BASE["phone"].copy()
    flat = chat_flat(tl)
    src = np.float32([[0, 0], [CHAT_W, 0], [CHAT_W, CHAT_H], [0, CHAT_H]])
    M = cv2.getPerspectiveTransform(src, PQ)
    warped = cv2.warpPerspective(flat, M, (base.shape[1], base.shape[0]), flags=cv2.INTER_LINEAR)
    mask = np.zeros(base.shape[:2], np.uint8); cv2.fillConvexPoly(mask, PQ.astype(np.int32), 255)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.5)
    warped = cv2.convertScaleAbs(warped, alpha=0.80, beta=-14)
    m3 = (mask[:, :, None].astype(np.float32) / 255)
    base = (base * (1 - m3) + warped * m3).astype(np.uint8)
    # screen glow spilling onto the table
    gl = cv2.GaussianBlur(cv2.convertScaleAbs(warped * (mask[:, :, None] > 0), alpha=0.22), (0, 0), 45)
    gl = (gl * (1 - m3)).astype(np.uint8)
    base = cv2.add(base, gl)
    z = 1.0 + 0.10 * clamp01(tl / 5.6)
    return crop_zoom(base, z, 0.1 * (tl / 5.6), 0.15 * (tl / 5.6))

# ---------- vignette / grade ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)
VIG = np.clip(1.0 - 0.55 * np.clip(r - 0.35, 0, 1) ** 1.6, 0.35, 1.0)
topdim = np.ones(H, np.float32); topdim[:520] = np.linspace(0.55, 1.0, 520)
botdim = np.ones(H, np.float32); botdim[1450:] = np.linspace(1.0, 0.55, H - 1450)
VIG = (VIG * topdim[:, None] * botdim[:, None])
VIG3 = np.repeat(VIG[:, :, None], 3, 2).astype(np.float32)
LUT = np.arange(256, dtype=np.float32)
lutb = np.clip((LUT / 255) ** 1.04 * 255 * 0.97, 0, 255).astype(np.uint8)
lutg = np.clip((LUT / 255) ** 1.0 * 255 * 1.00, 0, 255).astype(np.uint8)
lutr = np.clip((LUT / 255) ** 0.96 * 255 * 1.04, 0, 255).astype(np.uint8)

def grade(fr):
    b, g, rr_ = cv2.split(fr)
    fr = cv2.merge([cv2.LUT(b, lutb), cv2.LUT(g, lutg), cv2.LUT(rr_, lutr)])
    sm = cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA)
    br = cv2.subtract(sm, np.full_like(sm, 140)); br = cv2.convertScaleAbs(br, alpha=2.2)
    br = cv2.GaussianBlur(br, (0, 0), 9); br = cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR)
    fr = cv2.add(fr, cv2.convertScaleAbs(br, alpha=0.55))
    fr = (fr.astype(np.float32) * VIG3).astype(np.uint8)
    return fr

rng = np.random.default_rng(7)
random.seed(3)
PART = [[random.uniform(0, W), random.uniform(0, H), random.uniform(1.5, 4.5), random.uniform(20, 70), random.uniform(0, 6.28)] for _ in range(55)]
def dust(frame, T):
    L = np.zeros((H, W, 3), np.uint8)
    for x, y, s, v, ph in PART:
        yy_ = (y - v * T * 1.0) % H; xx_ = (x + 18 * math.sin(T * 0.8 + ph)) % W
        a = 0.45 + 0.55 * math.sin(T * 2 + ph)
        c = int(210 * max(a, 0.1))
        cv2.circle(L, (int(xx_), int(yy_)), int(s), (c * 0.55, c * 0.8, c), -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 1.6)
    cv2.add(frame, L, frame)

def grain(frame):
    n = rng.integers(-9, 10, (H // 2, W // 2), dtype=np.int16)
    n = cv2.resize(n.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    return cv2.add(frame, np.zeros_like(frame), dtype=cv2.CV_8U) if False else np.clip(frame.astype(np.int16) + n[:, :, None].astype(np.int16), 0, 255).astype(np.uint8)

# ---------- scene renderer ----------
def scene_frame(i, T):
    tl = max(0.0, T - B[i]); dur = B[i + 1] - B[i]
    if i == 0:
        t_src = tl * 8.0 / (dur + 0.4); fr = CLIPS["steam"].get(t_src, 1.0)
        fr = crop_zoom(CLIPS["steam"].f[min(int(t_src * 24), 191 if len(CLIPS['steam'].f) > 191 else len(CLIPS['steam'].f) - 1)], 1.0 + 0.04 * tl / dur, 0, 0)
    elif i == 1:
        fr = crop_zoom(BASE["rose"], 1.0 + 0.16 * tl / dur, -0.3 * tl / dur, 0.2 * tl / dur)
    elif i == 2:
        fr = CLIPS["rosec"].get(tl, 1.0)
    elif i == 3:
        fr = crop_zoom(BASE["chairs"], 1.0 + 0.14 * tl / dur, 0.3 * (tl / dur - 0.5), 0.0)
    elif i == 4:
        fr = phone_frame(tl)
    else:
        fr = crop_zoom(BASE["chai"], 1.0 + 0.15 * tl / dur, 0.2 * (tl / dur - 0.5), -0.1 * tl / dur)
    fr = grade(fr)
    # scene graphics
    if i == 1:
        p = ease(tl / 0.6); L = venus_layer(540, 800, 95, tl); L = cv2.convertScaleAbs(L, alpha=p)
        glow_add(fr, L, 41, 1.0)
    if i == 2:
        k = ease((tl - 1.5) / 1.8)
        L = venus_layer(540, 700, 80, tl, dark=1.0 if tl > 2.2 else 0.0, rings=False)
        glow_add(fr, cv2.convertScaleAbs(L, alpha=ease(tl / 0.4)), 35, 0.9)
        # dark shadow veil growing over venus
        if k > 0:
            sh = np.zeros((H, W, 3), np.uint8); cv2.circle(sh, (540, 760), int(260 * k), (45, 15, 70), -1, cv2.LINE_AA)
            sh = cv2.GaussianBlur(sh, (0, 0), 30); fr = cv2.subtract(fr, cv2.convertScaleAbs(sh, alpha=0.0)) ; fr = cv2.addWeighted(fr, 1.0, sh, 0.35 * k, 0)
        for j, nm in enumerate(["राहु", "केतु", "शनि"]):
            t0 = 1.2 + j * 0.9
            if tl > t0:
                p = ease((tl - t0) / 0.5); c = chip(nm); h_, w_ = c.shape[:2]
                xs = [250, 540, 830][j]
                blend_rgba(fr, c, xs - w_ // 2, 1020 + int((1 - p) * 60), p)
    if i == 3:
        L = chart_layer(tl); glow_add(fr, L, 25, 0.8)
        chart_labels(fr, tl)
    if i == 4:
        pass
    if i == 5:
        pass
    if i == 4:
        L = moon_layer(880, 560, 60, tl) ; glow_add(fr, L, 31, 0.9)
    if i == 5:
        a = ease((tl - 1.3) / 0.6)
        if a > 0:
            card = card_img("अपनी कुंडली समझिए")
            blend_rgba(fr, card, (W - card.shape[1]) // 2, 1080 + int((1 - a) * 50), a)
            pulse = 0.85 + 0.15 * math.sin(tl * 4)
            site = site_pill(); blend_rgba(fr, site, (W - site.shape[1]) // 2, 1250 + int((1 - a) * 50), a * pulse)
    draw_headline(fr, i, tl, dur)
    return fr

CARD = {}
def card_img(txt):
    if txt in CARD: return CARD[txt]
    CARD[txt] = pil2bgra(text_img(txt, 64, (255, 235, 170, 255), maxw=900)); return CARD[txt]
SP = []
def site_pill():
    if SP: return SP[0]
    f = font(44); im = Image.new("RGBA", (560, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 559, 95), 48, fill=(150, 60, 220, 235), outline=(255, 220, 140, 255), width=3)
    t = "फ़ॉलो करें · kundlirahasya.com"; tw = d.textlength(t, font=font(36)); d.text(((560 - tw) / 2, 20), t, font=font(36), fill=(255, 255, 255, 255))
    SP.append(pil2bgra(im)); return SP[0]

# ---------- transitions ----------
def shift(img, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]]); return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)

def transition(k, A, Bf, p):
    p = ease(p) if k != 4 else p
    if k == 1:  # flash + zoom-through
        a = crop_zoom(cv2.resize(A, (int(W * 1.3), int(H * 1.3))), 1.0 + 0.0, 0, 0) if False else A
        z = 1 + 0.35 * p; a = crop_zoom(cv2.resize(A, (int(W * 1.0), int(H * 1.0))), z, 0, 0) if False else cv2.resize(A[int(H*(1-1/z)/2):int(H*(1+1/z)/2), int(W*(1-1/z)/2):int(W*(1+1/z)/2)], (W, H))
        out = cv2.addWeighted(a, 1 - p, Bf, p, 0); fl = math.sin(p * math.pi)
        return cv2.add(out, np.full_like(out, int(150 * fl)))
    if k == 2:  # horizontal push with motion blur
        dx = int(W * p); a = shift(A, -dx, 0); b = shift(Bf, W - dx, 0)
        out = np.zeros_like(A); out[:, :W - dx] = a[:, :W - dx] if dx < W else 0; out[:, W - dx:] = b[:, W - dx:]
        ks = max(1, int(70 * math.sin(p * math.pi))) | 1
        return cv2.blur(out, (ks, 1))
    if k == 3:  # vertical whip up
        dy = int(H * p); out = np.zeros_like(A)
        out[:H - dy] = A[dy:]; out[H - dy:] = Bf[:dy]
        ks = max(1, int(90 * math.sin(p * math.pi))) | 1
        return cv2.blur(out, (1, ks))
    if k == 4:  # RGB-split glitch dissolve
        out = cv2.addWeighted(A, 1 - p, Bf, p, 0); amp = int(40 * math.sin(p * math.pi))
        b, g, r_ = cv2.split(out)
        b = shift(b, amp, 0); r_ = shift(r_, -amp, 0)
        out = cv2.merge([b, g, r_])
        for _ in range(4):
            y0 = random.randint(0, H - 80); hh = random.randint(10, 70); sh = random.randint(-60, 60)
            if amp > 3: out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], sh, axis=1)
        return out
    if k == 5:  # iris reveal
        m = np.zeros((H, W), np.uint8); rad = int(math.hypot(W, H) / 2 * ease(p))
        cv2.circle(m, (W // 2, H // 2), rad, 255, -1, cv2.LINE_AA)
        m3 = (cv2.GaussianBlur(m, (0, 0), 6)[:, :, None].astype(np.float32) / 255)
        out = (A * (1 - m3) + Bf * m3).astype(np.uint8)
        ring = np.zeros_like(out); cv2.circle(ring, (W // 2, H // 2), rad, (190, 110, 255), 10, cv2.LINE_AA)
        ring = cv2.GaussianBlur(ring, (0, 0), 8); return cv2.add(out, ring)
    return Bf

# ---------- captions ----------
CAPS = [
 (0.00, 1.95, "कोई किसी को दिल से"), (2.39, 4.15, "चाहता है, पर बदले में"), (2.39, 4.15, None),
]
CAP_LIST = [
 (0.0, 2.2, "कोई किसी को दिल से"),
 (2.3, 4.35, "चाहता है, पर बदले में वैसा प्यार"),
 (4.5, 5.9, "ऐसा क्यों होता है?"),
 (6.0, 8.4, "कुंडली में इसके संकेत दिख सकते हैं"),
 (8.45, 9.75, "पहले शुक्र देखिए,"),
 (9.78, 11.3, "जो प्रेम का कारक है"),
 (11.35, 13.3, "अगर शुक्र नीच का हो,"),
 (13.3, 15.55, "या राहु, केतु और शनि से घिरा हो,"),
 (15.6, 18.3, "तो प्रेम में देरी या उलझन रह सकती है"),
 (18.35, 19.5, "फिर सातवाँ घर,"),
 (19.55, 21.2, "जो जीवनसाथी का घर है"),
 (21.25, 22.9, "उस पर पाप ग्रहों का असर"),
 (22.9, 24.8, "रिश्ते को देर से बना सकता है"),
 (24.85, 26.25, "और कमज़ोर चंद्रमा"),
 (26.3, 28.5, "मन को बहुत भावुक बना देता है,"),
 (28.55, 31.3, "इसलिए एकतरफ़ा लगाव गहरा लगता है"),
 (31.4, 32.25, "याद रखिए,"),
 (32.3, 33.75, "ये सिर्फ़ संकेत हैं,"),
 (33.8, 35.25, "तक़दीर का फ़ैसला नहीं"),
 (35.3, 36.8, "अपनी कुंडली समझिए,"),
 (36.85, 38.77, "कुंडली रहस्य डॉट कॉम पर"),
]
CAPIMG = [pil2bgra(text_img(t, 58, (255, 214, 0, 255), stroke=7, maxw=980, shadow=False, line_gap=1.2)) for _, _, t in CAP_LIST]
def draw_caption(frame, T):
    for (a, b, t), im in zip(CAP_LIST, CAPIMG):
        if a <= T < b:
            p = ease((T - a) / 0.15); s = 0.85 + 0.15 * p
            h, w = im.shape[:2]
            im2 = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR)
            h2, w2 = im2.shape[:2]
            blend_rgba(frame, im2, (W - w2) // 2, 1790 - h2, p)

OV = cv2.imread("/mnt/user-data/outputs/KR_overlay_logo_1080x1920.png", cv2.IMREAD_UNCHANGED)
assert OV.shape[:2] == (H, W)

def render_frame(T):
    k = None
    for j in range(1, 6):
        if B[j] - TH <= T < B[j] + TH: k = j
    if k is None:
        i = max(j for j in range(6) if T >= B[j]) if T < TOTAL else 5
        fr = scene_frame(i, T)
    else:
        A = scene_frame(k - 1, T); Bf = scene_frame(k, T)
        fr = transition(k, A, Bf, (T - (B[k] - TH)) / (2 * TH))
    dust(fr, T)
    fr = grain(fr)
    draw_caption(fr, T)
    blend_rgba(fr, OV, 0, 0, 1.0)
    return fr

if __name__ == "__main__":
    out = sys.argv[1]; start = float(sys.argv[2]) if len(sys.argv) > 2 else 0; end = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    if out.endswith(".png"):
        cv2.imwrite(out, render_frame(start)); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = int((end - start) * FPS)
    for f in range(n):
        T = start + f / FPS
        p.stdin.write(render_frame(T).tobytes())
        if f % 90 == 0: print("frame", f, "/", n, flush=True)
    p.stdin.close(); p.wait()

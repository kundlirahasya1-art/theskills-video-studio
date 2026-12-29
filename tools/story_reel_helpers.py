import cv2, numpy as np, subprocess, math, random, sys, os, json
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
FB = "/tmp/fnt/node_modules/@expo-google-fonts/noto-sans-devanagari/700Bold/NotoSansDevanagari_700Bold.ttf"
FX = "/tmp/fnt/node_modules/@expo-google-fonts/noto-sans-devanagari/800ExtraBold/NotoSansDevanagari_800ExtraBold.ttf"
def font(sz, bold=True):
    return ImageFont.truetype(FX if bold else FB, sz, layout_engine=ImageFont.Layout.RAQM)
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


"""vs_overlay: ek hi full-frame transparent PNG overlay (Mohit ka approved layout, 16 Dec 2026).

Layout (frame ka beech hamesha khaali):
  top-left   : brand ka asli logo + naam (+ site chhota)
  top-right  : YouTube ka asli icon + channel naam
  bottom bar : left Instagram icon + handle | center website (bada) | right Facebook icon + handle

SVG banakar `rsvg-convert` se PNG (koi pip package nahi). Icons: brands/assets/icons/*.png
(npm `simple-icons`, CC0, tools/make_icons.sh se). Logo: brand ka apna PNG, khud banaya nahi.
"""
import base64, shutil, subprocess, sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ICONS = HERE / "brands" / "assets" / "icons"
FONT = "Helvetica Neue, Arial, Liberation Sans, DejaVu Sans, sans-serif"


def _uri(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def overlay_svg(brand, w, h, logo_path=None):
    s = min(w, h) / 1080.0
    bar_h = 110 * s
    pad = 36 * s
    site = escape(brand.get("site", ""))
    name = escape(brand.get("name_en", brand.get("name", "")))
    ig = escape(brand.get("instagram_handle") or name)
    fb = escape(brand.get("facebook_handle") or name)
    yt = escape(brand.get("youtube_name") or name)
    p = []
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">')
    # bottom bar
    p.append(f'<rect x="0" y="{h - bar_h:.1f}" width="{w}" height="{bar_h:.1f}" fill="#000" fill-opacity="0.55"/>')
    cy = h - bar_h / 2
    isz = 58 * s
    fs_small, fs_site = 27 * s, 42 * s
    # left: Instagram
    p.append(f'<image x="{pad:.1f}" y="{cy - isz/2:.1f}" width="{isz:.1f}" height="{isz:.1f}" xlink:href="{_uri(ICONS/"instagram.png")}"/>')
    p.append(f'<text x="{pad + isz + 14*s:.1f}" y="{cy + fs_small*0.35:.1f}" font-family="{FONT}" font-size="{fs_small:.1f}" fill="#fff">{ig}</text>')
    # right: Facebook (text-anchor end)
    p.append(f'<image x="{w - pad - isz:.1f}" y="{cy - isz/2:.1f}" width="{isz:.1f}" height="{isz:.1f}" xlink:href="{_uri(ICONS/"facebook.png")}"/>')
    p.append(f'<text x="{w - pad - isz - 14*s:.1f}" y="{cy + fs_small*0.35:.1f}" text-anchor="end" font-family="{FONT}" font-size="{fs_small:.1f}" fill="#fff">{fb}</text>')
    # center: website
    p.append(f'<text x="{w/2:.1f}" y="{cy + fs_site*0.35:.1f}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="{fs_site:.1f}" fill="#fff">{site}</text>')
    # top-left: logo + naam + site
    x0, y0 = 28 * s, 40 * s
    lsz = 150 * s
    if logo_path and Path(logo_path).exists():
        cx, cy2, cw, ch = brand.get("logo_crop", [0, 0, 240, 240])
        # nested svg = logo PNG ka sirf wahi hissa (crop) dikhata hai
        p.append(f'<svg x="{x0:.1f}" y="{y0:.1f}" width="{lsz:.1f}" height="{lsz:.1f}" viewBox="{cx} {cy2} {cw} {ch}">'
                 f'<image x="0" y="0" width="1080" height="1920" xlink:href="{_uri(logo_path)}"/></svg>')
    tx = x0 + lsz + 18 * s
    p.append(f'<text x="{tx:.1f}" y="{y0 + lsz*0.50:.1f}" font-family="{FONT}" font-weight="bold" font-size="{44*s:.1f}" fill="#fff" stroke="#000" stroke-width="{1.2*s:.1f}" paint-order="stroke">{name}</text>')
    p.append(f'<text x="{tx:.1f}" y="{y0 + lsz*0.50 + 40*s:.1f}" font-family="{FONT}" font-size="{30*s:.1f}" fill="#FFE9A8" stroke="#000" stroke-width="{1*s:.1f}" paint-order="stroke">{site}</text>')
    # top-right: YouTube + channel naam
    ysz = 74 * s
    xr = w - 28 * s
    p.append(f'<image x="{xr - ysz:.1f}" y="{y0:.1f}" width="{ysz:.1f}" height="{ysz:.1f}" xlink:href="{_uri(ICONS/"youtube.png")}"/>')
    p.append(f'<text x="{xr:.1f}" y="{y0 + ysz + 38*s:.1f}" text-anchor="end" font-family="{FONT}" font-weight="bold" font-size="{30*s:.1f}" fill="#fff" stroke="#000" stroke-width="{1*s:.1f}" paint-order="stroke">{yt}</text>')
    p.append("</svg>")
    return "\n".join(p)


def make_overlay(brand, w, h, out_png, logo_path=None):
    if not shutil.which("rsvg-convert"):
        sys.exit("'rsvg-convert' nahi mila. Mac: brew install librsvg  (Linux: apt install librsvg2-bin)")
    for n in ("instagram", "facebook", "youtube"):
        if not (ICONS / f"{n}.png").exists():
            sys.exit(f"Icon nahi mila: {ICONS/(n+'.png')}. Chalao: bash tools/make_icons.sh")
    svg = Path(out_png).with_suffix(".svg")
    svg.write_text(overlay_svg(brand, w, h, logo_path), encoding="utf-8")
    r = subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), str(svg), "-o", str(out_png)], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("rsvg-convert error: " + r.stderr[-800:])
    return out_png

"""Draws the profile README's images: ShlokOS booting, one window per project,
and the link pills. Every image is an animated SVG that GitHub shows as <img>.

GitHub's <img> SVGs can't fetch anything, so each file carries what it draws:
the wallpaper and headshot as JPEGs, and the two faces as WOFF2 subsets cut
down to the characters that file uses. Both faces are SIL OFL 1.1 (see
JetBrainsMono-OFL.txt and fonts-OFL-PlusJakartaSans.txt): Plus Jakarta Sans stands in for the site's Satoshi and Clash
Display, whose licence forbids subsetting or redistributing them.

    pip install fonttools brotli pillow
    python assets/build.py PORTFOLIO_DIR PLUS_JAKARTA_SANS.woff2

PORTFOLIO_DIR is a checkout of shlok-p07/Portfolio-Website's portfolio-website
folder: the wallpaper, headshot, logos and JetBrains Mono come from there.
Edit the copy below and run it again; it rewrites the SVGs next to this file.

Every animation keeps its finished frame as the element's own style, so with
reduced motion (or animation off) each image shows its final state at once.
"""

import base64
import io
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

HERE = Path(__file__).parent

# ShlokOS's tokens (os/style.css)
WIN, RAISE, RAISE2 = "#1c1c1e", "#2c2c2e", "#3a3a3c"
INK, MUTED, OUT = "#f5f5f7", "#a1a1a6", "#c7c7cc"
HAIR, HOT, OK, NO = "rgba(255,255,255,0.1)", "#ff5b1f", "#30d158", "#ff6961"
TERM = "#0d0d0e"
EASE = "cubic-bezier(0.25, 0.1, 0.25, 1)"

SANS = "J"  # font-family names inside the SVGs
MONO = "M"


# ---------- fonts and measuring ----------

class Face:
    def __init__(self, path: Path):
        self.path = path
        self.inst = {}

    def width(self, text: str, size: float, weight: int = 400, track: float = 0) -> float:
        if weight not in self.inst:
            f = TTFont(self.path)
            self.inst[weight] = instancer.instantiateVariableFont(f, {"wght": weight})
        f = self.inst[weight]
        cmap, hmtx = f.getBestCmap(), f["hmtx"]
        upm = f["head"].unitsPerEm
        adv = sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in text)
        return adv * size / upm + track * size * len(text)

    def embed(self, text: str) -> str:
        f = TTFont(self.path)
        o = subset.Options()
        o.flavor = "woff2"
        o.layout_features = ["kern", "liga", "calt"]
        o.name_IDs = ["*"]  # keep the copyright and licence records
        s = subset.Subsetter(o)
        s.populate(text=text + " ?")
        s.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        return base64.b64encode(buf.getvalue()).decode()


def jpeg(src: Path, size, quality=62, crop=None) -> str:
    """Re-encodes an image as a JPEG data URI. Pillow writes no EXIF unless asked, so no metadata survives."""
    im = Image.open(src).convert("RGB")
    if crop:
        im = im.crop(crop)
    w, h = size
    r = max(w / im.width, h / im.height)  # cover, then centre-crop
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def png(src: Path, size) -> str:
    im = Image.open(src).convert("RGBA")
    im.thumbnail(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


# ---------- svg helpers ----------

TEXTS: list[str] = []  # every string drawn in the current file, for its font subset


def t(x, y, s, cls, anchor=None, extra=""):
    TEXTS.append(s)
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}"{a}{extra}>{escape(s)}</text>'


def doc(w, h, body, css, fonts, label):
    faces = "".join(
        f'@font-face{{font-family:"{name}";font-weight:{wr};src:url(data:font/woff2;base64,{face.embed("".join(TEXTS))}) format("woff2");}}'
        for name, face, wr in fonts
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n<style>\n{faces}\n'
        f'text{{font-family:"{SANS}",-apple-system,"Segoe UI",system-ui,sans-serif;}}\n'
        f'.m{{white-space:pre;font-family:"{MONO}",ui-monospace,"SF Mono",Menlo,Consolas,monospace;}}\n'
        f"{css}\n"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important;}}\n"
        f"</style>\n{body}\n</svg>\n"
    )


def controls(right, y, scale=1.0):
    """The window's minimise, maximise and close glyphs, as ShlokOS draws them."""
    g = 12 * scale
    xs = [right - 22 - 34 * scale * i for i in (2, 1, 0)]
    out = [f'<g fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-linecap="round">']
    out.append(f'<path d="M{xs[0] - g / 2:.1f} {y:.1f}h{g:.1f}"/>')
    out.append(f'<rect x="{xs[1] - g / 2:.1f}" y="{y - g / 2:.1f}" width="{g:.1f}" height="{g:.1f}" rx="1.5"/>')
    out.append(f'<path d="M{xs[2] - g / 2:.1f} {y - g / 2:.1f}l{g:.1f} {g:.1f}M{xs[2] + g / 2:.1f} {y - g / 2:.1f}l{-g:.1f} {g:.1f}"/>')
    out.append("</g>")
    return "".join(out)


def window(x, y, w, h, title, icon="", title_h=38, body_fill=WIN, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (
        f'<g{c}><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{body_fill}" stroke="{HAIR}" filter="url(#sh)"/>'
        f'<path d="M{x} {y + 14}a14 14 0 0 1 14 -14h{w - 28}a14 14 0 0 1 14 14v{title_h - 14}h{-w}z" fill="{WIN}"/>'
        f'<line x1="{x}" y1="{y + title_h}" x2="{x + w}" y2="{y + title_h}" stroke="{HAIR}"/>'
        f"{icon}{t(x + (40 if icon else 16), y + title_h / 2 + 4.5, title, 'tt')}"
        f"{controls(x + w, y + title_h / 2)}"
    )


SHADOW = (
    '<filter id="sh" x="-20%" y="-20%" width="140%" height="160%">'
    '<feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#000" flood-opacity="0.45"/></filter>'
)
GLYPH = {  # ShlokOS's stroke glyphs (os/apps.jsx), 24-unit grid
    "files": "M3 6.5h6l2 2h10V19H3z",
    "terminal": "M3 4h18v16H3zM7 9l3 3-3 3M12.5 15H17",
    "resume": "M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6",
}


def glyph(name, x, y, size, color=INK, sw=1.6):
    s = size / 24
    return (f'<path d="{GLYPH[name]}" transform="translate({x:.1f} {y:.1f}) scale({s:.3f})" fill="none" '
            f'stroke="{color}" stroke-width="{sw / s:.2f}" stroke-linejoin="round" stroke-linecap="round"/>')


# ---------- the hero: ShlokOS booting ----------

def hero(site: Path, sans: Face, mono: Face) -> str:
    TEXTS.clear()
    W, H = 960, 520
    wall = jpeg(site / "public/wall/forest.webp", (W, H), quality=58)
    face = jpeg(site / "public/os/headshot.webp", (240, 300), quality=72)
    face_sq = jpeg(site / "public/os/headshot.webp", (88, 88), quality=72)
    photos = jpeg(site / "public/wall/icon/forest.webp", (88, 88), quality=72)
    dining, (dw, dh) = png(site / "src/assets/logos/nudining.webp", (64, 64))
    le = (site / "src/assets/logos/leveledge.svg").read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    pa = (site / "src/assets/logos/phishaware.svg").read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    le = le.split("-->", 1)[-1]

    css = f"""
.tt{{font-size:13.5px;font-weight:600;fill:{INK};}}
.bar{{font-size:13px;font-weight:600;fill:{INK};}}
.barb{{font-size:13px;font-weight:700;fill:{INK};}}
.lab{{font-size:11.5px;font-weight:600;fill:{INK};}}
.name{{font-size:32px;font-weight:700;letter-spacing:-0.01em;word-spacing:0.06em;fill:{INK};}}
.dt{{font-size:12.5px;fill:{MUTED};}}
.dd{{font-size:13px;fill:{INK};}}
.boot{{font-size:34px;font-weight:700;letter-spacing:-0.02em;fill:{INK};}}
.ps{{font-size:13px;fill:{HOT};}}
.in{{font-size:13px;fill:{INK};}}
.out{{font-size:13px;fill:{OUT};}}
.fb{{transform-box:fill-box;}}
#boot{{opacity:0;animation:bootfade 0.45s {EASE} 1.55s both;}}
@keyframes bootfade{{from{{opacity:1;}}}}
#fill{{transform-box:fill-box;transform-origin:0 50%;animation:load 1.2s {EASE} 0.25s both;}}
@keyframes load{{from{{transform:scaleX(0);}}}}
.win{{transform-box:fill-box;transform-origin:50% 50%;animation:winin 0.32s {EASE} both;}}
@keyframes winin{{from{{opacity:0;transform:scale(0.96) translateY(8px);}}}}
.line{{animation:show 0.01s linear both;}}
@keyframes show{{from{{opacity:0;}}}}
.cover{{transform-box:fill-box;transform-origin:100% 50%;transform:scaleX(0);animation-name:type;animation-fill-mode:both;}}
@keyframes type{{from{{transform:scaleX(1);}}to{{transform:scaleX(0);}}}}
#caret{{animation:show 0.01s linear 6.25s both,blink 1.06s steps(1) 6.25s infinite;}}
@keyframes blink{{50%{{opacity:0;}}}}
"""
    b = [f'<defs>{SHADOW}<clipPath id="screen"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
         f'<clipPath id="barclip"><rect width="{W}" height="30"/></clipPath>'
         f'<clipPath id="dockclip"><rect x="{(W - 388) / 2}" y="442" width="388" height="64" rx="20"/></clipPath>'
         f'<clipPath id="face"><rect x="122" y="122" width="120" height="150" rx="10"/></clipPath>'
         f'<filter id="blur" x="0" y="0" width="100%" height="100%"><feGaussianBlur stdDeviation="14"/></filter>'
         f'<filter id="ts"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-opacity="0.7"/></filter>'
         f'<image id="wall" width="{W}" height="{H}" href="{wall}"/></defs>',
         '<g clip-path="url(#screen)">',
         '<use href="#wall"/>',
         f'<rect width="{W}" height="{H}" fill="#000" opacity="0.28"/>']

    # menu bar: frosted wallpaper under ShlokOS's glass
    b.append(f'<g clip-path="url(#barclip)"><use href="#wall" filter="url(#blur)"/></g>')
    b.append(f'<rect width="{W}" height="30" fill="rgba(22,22,24,0.72)"/><line x1="0" y1="30.5" x2="{W}" y2="30.5" stroke="{HAIR}"/>')
    b.append(t(18, 20, "ShlokOS", "barb") + t(94, 20, "Terminal", "bar"))
    pill = "shlokpatel.tech"
    pw = sans.width(pill, 13, 600) + 22
    px = W - 18 - sans.width("Boston", 13, 600) - 46 - pw
    b.append(f'<rect x="{px:.1f}" y="4.5" width="{pw:.1f}" height="21" rx="10.5" fill="none" stroke="rgba(255,255,255,0.28)"/>')
    b.append(t(px + pw / 2, 20, pill, "bar", "middle"))
    sx = W - 18 - sans.width("Boston", 13, 600) - 26
    b.append(f'<g fill="none" stroke="{INK}" stroke-width="1.5"><circle cx="{sx:.1f}" cy="14" r="4.6"/><path d="M{sx + 3.4:.1f} 17.4l3.6 3.6"/></g>')
    b.append(t(W - 18, 20, "Boston", "bar", "end"))

    # desktop folders, as on the site
    for i, name in enumerate(["Projects", "Experience", "Research", "Code"]):
        y = 50 + i * 86
        b.append(f'<rect x="22" y="{y}" width="48" height="48" rx="12" fill="rgba(28,28,30,0.82)" stroke="{HAIR}"/>')
        b.append(glyph("files", 33, y + 11, 26))
        b.append(t(46, y + 66, name, "lab", "middle", ' filter="url(#ts)"'))

    # About window
    b.append(f'<g class="win" style="animation-delay:1.85s">')
    b.append(window(96, 66, 500, 262, "About Shlok",
                    icon=f'<clipPath id="fi"><rect x="110" y="77" width="18" height="18" rx="4"/></clipPath>'
                         f'<image x="110" y="77" width="18" height="18" href="{face_sq}" clip-path="url(#fi)"/>'))
    b.append(f'<image x="122" y="122" width="120" height="150" href="{face}" clip-path="url(#face)"/>')
    b.append(t(264, 154, "Shlok Patel", "name"))
    rows = [("Degree", "CS + FinTech, Northeastern ’29"), ("Next", "SWE co-op, Travelers, Jan 2027"),
            ("Builds", "Backend, cloud and applied ML"), ("Open to", "Summer 2027 internships")]
    for i, (k, v) in enumerate(rows):
        y = 172 + i * 34
        b.append(f'<line x1="264" y1="{y}" x2="572" y2="{y}" stroke="{HAIR}"/>')
        b.append(t(264, y + 22, k, "dt") + t(338, y + 22, v, "dd"))
        assert 338 + sans.width(v, 13) < 548 - 8, v  # clear of the terminal
    b.append("</g></g>")

    # Terminal window
    tx, ty, tw, th = 548, 234, 394, 188
    b.append(f'<g class="win" style="animation-delay:2.3s">')
    b.append(window(tx, ty, tw, th, "Terminal", body_fill=TERM,
                    icon=glyph("terminal", tx + 14, ty + 10, 18, MUTED, 1.5)))
    adv = 13 * 0.6  # JetBrains Mono advances 0.6 em
    prompt = "shlok@os ~ %"
    cx = tx + 16 + (len(prompt) + 1) * adv
    script = [("in", "whoami", 2.95), ("out", "shlok: software engineer, backend + cloud + ML", 3.45),
              ("in", "ls ~/projects", 3.85), ("out", "LevelEdge  PhishAware  NUHire", 4.6),
              ("out", "SGA-CMS  NURateOn  RL-Hedging", 4.7), ("in", "open shlokpatel.tech", 5.15)]
    y = ty + 38 + 24
    for kind, s, at in script:
        b.append(f'<g class="line" style="animation-delay:{at:.2f}s">')
        if kind == "in":
            b.append(t(tx + 16, y, prompt, "m ps") + t(cx, y, s, "m in"))
            dur = len(s) * 0.045
            b.append(f'<rect class="cover" x="{cx - 1:.1f}" y="{y - 13:.1f}" width="{len(s) * adv + 2:.1f}" height="18" fill="{TERM}" '
                     f'style="animation-duration:{dur:.2f}s;animation-delay:{at + 0.15:.2f}s;animation-timing-function:steps({len(s)},end)"/>')
            end = cx + len(s) * adv
        else:
            b.append(t(tx + 16, y, s, "m out"))
        b.append("</g>")
        y += 21
    b.append(f'<rect id="caret" x="{end + 2:.1f}" y="{y - 21 - 12:.1f}" width="8" height="16" fill="{HOT}"/>')
    b.append("</g></g>")

    # dock: 48 px tiles, 6 px apart, 8 px in, as on the site
    S, G, PAD, DY = 48, 6, 8, 442
    DW = 7 * S + 6 * G + 2 * PAD
    DX = (W - DW) / 2
    b.append(f'<g clip-path="url(#dockclip)"><use href="#wall" filter="url(#blur)"/></g>')
    b.append(f'<rect x="{DX}" y="{DY}" width="{DW}" height="{S + 2 * PAD}" rx="20" fill="rgba(22,22,24,0.72)" stroke="{HAIR}"/>')
    ds = S * 0.6 / max(dw, dh)
    for i in range(7):
        x, y = DX + PAD + i * (S + G), DY + PAD
        tile = f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="11"'
        clip = f'<clipPath id="d{i}"><rect x="{x}" y="{y}" width="{S}" height="{S}" rx="11"/></clipPath>'
        ic = [
            clip + f'<image x="{x}" y="{y}" width="{S}" height="{S}" href="{face_sq}" clip-path="url(#d{i})"/>',
            f'<g transform="translate({x} {y}) scale({S / 32})">{le}</g>',
            f'<g transform="translate({x} {y}) scale({S / 32})">{pa}</g>',
            tile + f' fill="#fff"/><image x="{x + (S - dw * ds) / 2:.1f}" y="{y + (S - dh * ds) / 2:.1f}" width="{dw * ds:.1f}" height="{dh * ds:.1f}" href="{dining}"/>',
            tile + f' fill="{RAISE}" stroke="{HAIR}"/>' + glyph("files", x + 12, y + 12, 24),
            tile + f' fill="{RAISE}" stroke="{HAIR}"/>' + glyph("terminal", x + 12, y + 12, 24),
            clip + f'<image x="{x}" y="{y}" width="{S}" height="{S}" href="{photos}" clip-path="url(#d{i})"/>',
        ][i]
        b.append(ic)
        if i in (0, 5):  # About and Terminal are open
            b.append(f'<circle cx="{x + S / 2}" cy="{DY + S + PAD + 4.5}" r="2" fill="{INK}"/>')
    b.append("</g>")

    # boot screen on top, fading out
    b.append(f'<g id="boot"><rect width="{W}" height="{H}" rx="16" fill="#000"/>')
    b.append(t(W / 2, H / 2 - 8, "ShlokOS", "boot", "middle"))
    b.append(f'<rect x="{W / 2 - 90}" y="{H / 2 + 22}" width="180" height="4" rx="2" fill="{RAISE}"/>')
    b.append(f'<rect id="fill" x="{W / 2 - 90}" y="{H / 2 + 22}" width="180" height="4" rx="2" fill="{INK}"/></g>')

    label = ("ShlokOS, my portfolio, booting: an About window with my photo, Shlok Patel, CS and FinTech at Northeastern, "
             "class of 2029, software engineering co-op at Travelers from January 2027, builds backend, cloud and applied ML, "
             "open to Summer 2027 internships; and a terminal that lists my projects and opens shlokpatel.tech.")
    return doc(W, H, "\n".join(b), css, [(SANS, sans, "400 800"), (MONO, mono, "400 800")], label)


# ---------- project windows ----------

CW, CH = 480, 384  # each card; the window sits inside with room for its shadow

CARD_CSS = f"""
.tt{{font-size:14px;font-weight:600;fill:{INK};}}
.h{{font-size:24px;font-weight:800;fill:{INK};letter-spacing:-0.015em;}}
.p{{font-size:14px;fill:{OUT};}}
.f{{font-size:11px;fill:{MUTED};}}
.go{{font-size:12.5px;font-weight:700;fill:#000;}}
.s{{font-size:11px;fill:{MUTED};}}
.tiny{{font-size:10px;}}
.sb{{font-size:12px;font-weight:600;fill:{INK};}}
.c{{font-size:11px;font-weight:600;}}
.k{{font-size:11px;fill:{INK};}}
.fb{{transform-box:fill-box;transform-origin:50% 50%;}}
"""


def loop(name, a, b, period, frm="opacity:0", to="opacity:1"):
    """An element that appears at a seconds and leaves at b, every period seconds."""
    pa, pb = a / period * 100, b / period * 100
    d = 0.35 / period * 100
    return (f"@keyframes {name}{{0%,{pa:.2f}%{{{frm};}}{pa + d:.2f}%,{pb:.2f}%{{{to};}}{pb + d:.2f}%,100%{{{frm};}}}}"
            f".{name}{{animation:{name} {period}s {EASE} infinite;}}")


CARD_SHADOW = (  # small enough to end inside the image, so no edge shows on GitHub's light theme
    '<filter id="sh" x="-10%" y="-10%" width="120%" height="125%">'
    '<feDropShadow dx="0" dy="4" stdDeviation="3.5" flood-color="#000" flood-opacity="0.28"/></filter>'
)


def card(title, icon, visual, css, name, hook, foot, label, sans, mono, go):
    """A project window: the animation on top, then the project's name, a hook in plain words, and a button."""
    x, y, w, h = 12, 8, CW - 24, CH - 28
    out = [f"<defs>{CARD_SHADOW}</defs>", window(x, y, w, h, title, icon=icon), visual]
    out.append(t(x + 20, 240, name, "h"))
    for i, line in enumerate(hook):
        out.append(t(x + 20, 264 + i * 20, line, "p"))
    bw = sans.width(go, 12.5, 700) + 30
    by = y + h - 42
    out.append(f'<rect x="{x + w - 20 - bw:.1f}" y="{by}" width="{bw:.1f}" height="28" rx="14" fill="{HOT}"/>')
    out.append(t(x + w - 20 - bw / 2, by + 18.5, go, "go", "middle"))
    out.append(t(x + 20, by + 18.5, foot, "m f"))
    out.append("</g>")
    assert sans.width(name, 24, 800) < w - 40, name
    for line in hook:
        assert sans.width(line, 14) < w - 40, (line, sans.width(line, 14))
    assert len(hook) <= 3 and 264 + (len(hook) - 1) * 20 + 6 < by, name
    assert mono.width(foot, 11) + bw + 12 < w - 40, foot
    return doc(CW, CH, "\n".join(out), CARD_CSS + css, [(SANS, sans, "400 800"), (MONO, mono, "400 800")],
               f"{name}: {' '.join(hook)} {label}")


def logo_icon(site, name, x=26, y=19, size=18):
    inner = (site / f"src/assets/logos/{name}.svg").read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<g transform="translate({x} {y}) scale({size / 32})">{inner.split("-->", 1)[-1]}</g>'


def logo_img(site, name, x=26, y=19, size=18):
    uri, (w, h) = png(site / f"src/assets/logos/{name}.webp", (72, 72))
    k = size / max(w, h)
    return (f'<rect x="{x - 1}" y="{y - 1}" width="{size + 2}" height="{size + 2}" rx="5" fill="#fff"/>'
            f'<image x="{x + (size - w * k) / 2:.1f}" y="{y + (size - h * k) / 2:.1f}" width="{w * k:.1f}" height="{h * k:.1f}" href="{uri}"/>')


# ---------- system diagrams ----------
# Each card's top half is the project's architecture, drawn like a design doc:
# neutral nodes, thin arrows, dashed boundaries, and one orange packet that
# walks the main path. Packets are SMIL, so .pkt is hidden for reduced motion.

EDGE = "#636366"
OVER = []  # labels wider than their node; the build fails if any


class Diagram:
    def __init__(self, sans, mono, period):
        self.sans, self.mono, self.P = sans, mono, period
        self.out, self.hops, self.n = [], [], 0

    def group(self, x, y, w, h, label):
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="rgba(255,255,255,0.02)" '
                        f'stroke="rgba(255,255,255,0.22)" stroke-dasharray="4 3"/>')
        self.out.append(t(x + 10, y + 14, label, "m gl"))

    def node(self, x, y, w, h, title, sub=None, tag=None):
        if self.sans.width(title, 11.5, 600) + 18 > w: OVER.append((title, round(self.sans.width(title, 11.5, 600) + 18), w))
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{RAISE}" stroke="rgba(255,255,255,0.14)"/>')
        if sub:
            if self.mono.width(sub, 9.5) + 18 > w: OVER.append((sub, round(self.mono.width(sub, 9.5) + 18), w))
            self.out.append(t(x + 9, y + h / 2 - 2, title, "nt") + t(x + 9, y + h / 2 + 11, sub, "m ns"))
        else:
            self.out.append(t(x + 9, y + h / 2 + 4, title, "nt"))
        if tag:  # a small marker on the node's top edge, e.g. "in review"
            tw = self.mono.width(tag, 9) + 12
            self.out.append(f'<rect x="{x + w - tw - 6:.1f}" y="{y - 7}" width="{tw:.1f}" height="14" rx="7" fill="{WIN}" stroke="{HOT}"/>'
                            + t(x + w - 6 - tw / 2, y + 3, tag, "m tg", "middle"))

    def edge(self, d, label=None, at=None, hop=False, dashed=False):
        self.n += 1
        pid = f"e{self.n}"
        dash = ' stroke-dasharray="3 3"' if dashed else ""
        self.out.append(f'<path id="{pid}" d="{d}" fill="none" stroke="{EDGE}" stroke-width="1.3"{dash} marker-end="url(#ar)"/>')
        if label:
            lx, ly = at
            lw = self.mono.width(label, 9.5) + 8
            self.out.append(f'<rect x="{lx - lw / 2:.1f}" y="{ly - 8}" width="{lw:.1f}" height="13" rx="3" fill="{WIN}"/>'
                            + t(lx, ly + 2, label, "m el", "middle"))
        if hop:
            self.hops.append(pid)

    def note(self, x, y, s):
        self.out.append(t(x, y, s, "m ns"))

    def render(self):
        """One packet per hop, each moving in its slot of the period, so the packet walks the path in order."""
        k = len(self.hops)
        slot = 0.8 / max(k, 1)
        for i, pid in enumerate(self.hops):
            a, b = 0.05 + i * slot, 0.05 + (i + 1) * slot - 0.01
            e = 0.012
            self.out.append(
                f'<circle class="pkt" r="3.2" fill="{HOT}" opacity="0">'
                f'<animateMotion dur="{self.P}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;{a:.3f};{b:.3f};1">'
                f'<mpath href="#{pid}"/></animateMotion>'
                f'<animate attributeName="opacity" dur="{self.P}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
                f'keyTimes="0;{a:.3f};{a + e:.3f};{b - e:.3f};{b:.3f};1"/></circle>')
        defs = (f'<defs><marker id="ar" viewBox="0 0 8 8" refX="7.5" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
                f'<path d="M0 0.5L8 4L0 7.5z" fill="{EDGE}"/></marker></defs>')
        return defs + "\n".join(self.out)


DIAGRAM_CSS = f"""
.nt{{font-size:11.5px;font-weight:600;fill:{INK};}}
.ns{{font-size:9.5px;fill:{MUTED};}}
.gl{{font-size:9.5px;fill:{MUTED};letter-spacing:0.02em;}}
.el{{font-size:9.5px;fill:{OUT};}}
.tg{{font-size:9px;fill:{HOT};}}
@media (prefers-reduced-motion: reduce){{.pkt{{display:none;}}}}
"""


def d_leveledge(site, sans, mono):
    TEXTS.clear()
    d = Diagram(sans, mono, 6)
    d.group(28, 54, 424, 68, "AWS · market scan after every weekday close")
    d.node(40, 76, 96, 36, "EventBridge", "scheduler")
    d.node(160, 76, 64, 36, "SQS", "queue")
    d.node(248, 76, 82, 36, "Lambda", "5 workers")
    d.node(354, 76, 88, 36, "DynamoDB", "forecasts")
    d.edge("M136 94H157", hop=True)
    d.edge("M224 94H245", hop=True)
    d.edge("M330 94H351", hop=True)
    d.group(28, 130, 424, 66, "public forecast ledger")
    d.node(40, 152, 88, 36, "Forecast", "before close")
    d.node(146, 152, 90, 36, "Hash chain", "links prev")
    d.node(254, 152, 90, 36, "RFC 3161", "timestamp")
    d.node(362, 152, 80, 36, "Ledger", "public")
    d.edge("M128 170H143", hop=True)
    d.edge("M236 170H251", hop=True)
    d.edge("M344 170H359", hop=True)
    return d.render()


def d_phishaware(site, sans, mono):
    TEXTS.clear()
    d = Diagram(sans, mono, 6)
    d.node(30, 104, 76, 36, "Learner", "browser")
    d.group(122, 54, 330, 142, "EC2 Graviton · one CDK stack · ingress 80/443")
    d.node(136, 104, 70, 36, "Caddy", "TLS")
    d.node(228, 74, 92, 36, "Next.js", "web app")
    d.node(228, 132, 92, 36, "FastAPI", "ML service")
    d.node(344, 74, 96, 36, "MongoDB", "data")
    d.node(344, 132, 96, 36, "S3", "model file")
    d.edge("M106 122H133", hop=True)
    d.edge("M206 116C216 116 216 92 225 92", hop=True)
    d.edge("M274 110V129", hop=True)
    d.edge("M320 92H341")
    d.edge("M344 150H323", dashed=True)
    d.note(136, 186, "no SSH: access through SSM Session Manager")
    return d.render()


def d_nuhire(site, sans, mono):
    TEXTS.clear()
    d = Diagram(sans, mono, 7)
    d.node(30, 66, 76, 38, "Resume", "PDF upload")
    d.node(124, 66, 96, 38, "Extract text", "on upload")
    d.node(238, 66, 108, 38, "Keyword match", "score 0–100")
    d.node(362, 66, 80, 38, "Results", "table")
    d.node(124, 144, 116, 38, "stripContactInfo", "redactor")
    d.node(338, 144, 104, 38, "Gemini", "explains score")
    d.edge("M106 85H121", hop=True)
    d.edge("M172 104V141", hop=True)
    d.edge("M240 163H335", label="StrippedText", at=(288, 163), hop=True)
    d.edge("M390 144V107", hop=True)
    d.edge("M220 85H235")
    d.edge("M346 85H359")
    d.note(124, 200, "raw text can't reach Gemini: tsc fails (TS2345)")
    return d.render()


def d_sga(site, sans, mono):
    TEXTS.clear()
    d = Diagram(sans, mono, 7)
    d.node(30, 70, 64, 38, "Staff", "no code")
    d.node(112, 70, 96, 38, "Puck editor", "drag and drop")
    d.node(226, 70, 102, 38, "Checks", "before publish", tag="in review")
    d.node(346, 70, 96, 38, "Next.js", "renders pages")
    d.node(226, 150, 102, 38, "PostgreSQL", "via Prisma")
    d.node(346, 150, 96, 38, "Students", "read the site")
    d.edge("M94 89H109", hop=True)
    d.edge("M208 89H223", hop=True)
    d.edge("M328 89H343", hop=True)
    d.edge("M394 108V147", hop=True)
    d.edge("M160 108V169H223", label="save", at=(184, 169))
    d.edge("M300 150V128H362V111", label="read", at=(331, 128))
    return d.render()


def d_nurateon(site, sans, mono):
    TEXTS.clear()
    d = Diagram(sans, mono, 7)
    srcs = [("DineOnCampus", "1 · live"), ("Scraper cache", "2 · fallback"), ("Device copy", "3 · fallback"), ("Schedule", "4 · bundled")]
    for i, (a, b) in enumerate(srcs):
        y = 58 + i * 37
        d.node(30, y, 116, 31, a, b)
    d.node(170, 108, 110, 38, "menu.js", "first that loads")
    d.node(306, 66, 136, 38, "React app", "labels the source")
    d.node(306, 150, 136, 38, "Firestore", "1 vote per dish")
    for i in range(4):
        y = 58 + i * 37 + 15.5
        d.edge(f"M146 {y}C156 {y} 156 127 167 127", hop=(i == 0), dashed=(i > 0))
    d.edge("M280 120Q292 92 303 87", hop=True)
    d.edge("M374 104V147", label="votes", at=(374, 126), hop=True)
    d.note(170, 200, "sign-in: verified @northeastern.edu only")
    return d.render()


def d_hedging(site, sans, mono):
    TEXTS.clear()
    d = Diagram(sans, mono, 7)
    d.node(26, 110, 94, 38, "SPY data", "1,205 windows")
    d.node(132, 110, 76, 38, "Gym env", "short call")
    strats = [("PPO", "SB3"), ("SAC", "SB3"), ("Delta hedge", "Black-Scholes"), ("Whalley-Wilmott", "band")]
    for i, (a, b) in enumerate(strats):
        d.node(222, 58 + i * 37, 114, 31, a, b)
    d.node(348, 84, 94, 38, "Bootstrap", "10,000 paired")
    d.node(348, 150, 94, 38, "Verdict", "no RL edge")
    d.edge("M120 129H129", hop=True)
    for i in range(4):
        y = 58 + i * 37 + 15.5
        d.edge(f"M208 129C214 129 214 {y} 219 {y}", hop=(i == 0))
        d.edge(f"M336 {y}C341 {y} 341 103 345 103", hop=(i == 0))
    d.edge("M395 122V147", hop=True)
    return d.render()



def leveledge(site, sans, mono):
    return card('LevelEdge', logo_icon(site, "leveledge"), d_leveledge(site, sans, mono), DIAGRAM_CSS, 'LevelEdge',
                ['Tells you how likely a stock is to close above a price,', 'and posts every forecast before the market answers, so', 'its track record is one you can check for yourself.'],
                'co-maintainer · Python · AWS', "The diagram shows its architecture.", sans, mono, go='Open the live site ↗')


def phishaware(site, sans, mono):
    return card('PhishAware', logo_icon(site, "phishaware"), d_phishaware(site, sans, mono), DIAGRAM_CSS, 'PhishAware',
                ['Phishing training that writes attacks aimed at your job,', 'then shows which warning signs you missed. Start free', 'and find out which emails would have fooled you.'],
                'team lead · AWS + ML', "The diagram shows its architecture.", sans, mono, go='Try it live ↗')


def nuhire(site, sans, mono):
    return card('NU Hire', logo_img(site, "nuhire"), d_nuhire(site, sans, mono), DIAGRAM_CSS, 'NU Hire',
                ['A hiring simulation for Northeastern classes: teams', 'screen resumes, interview and negotiate an offer, while', 'an AI screener scores resumes without seeing who sent them.'],
                'AI screener lead · TypeScript', "The diagram shows its architecture.", sans, mono, go='Read the code ↗')


def sga(site, sans, mono):
    return card('SGA website', logo_img(site, "sga"), d_sga(site, sans, mono), DIAGRAM_CSS, 'SGA Website',
                ["The site Northeastern's Student Government will run on.", 'Its editor lets staff publish and update pages without', 'touching code, and updates reach the entire student body.'],
                'lead SWE · Next.js · Puck', "The diagram shows its architecture.", sans, mono, go='See the PR ↗')


def nurateon(site, sans, mono):
    return card('NURateOn', logo_img(site, "nudining"), d_nurateon(site, sans, mono), DIAGRAM_CSS, 'NURateOn',
                ['Lets Northeastern students see what every dining hall', "is serving and when it's open, rate dishes, vote on meals", 'and track nutrition, all before they walk over.'],
                'lead author · React · Firebase', "The diagram shows its architecture.", sans, mono, go="See today's menus ↗")


def hedging(site, sans, mono):
    return card('RL option hedging', f'<path d="M26 37l5-6 4 3 4-7 5 4M26 40h18" transform="translate(0 -2)" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-linejoin="round"/>', d_hedging(site, sans, mono), DIAGRAM_CSS, 'RL Hedging',
                ['Can reinforcement learning hedge options better than', 'a formula from 1997? I ran 10,800 episodes to find out.', "It can't, and the study lays out the evidence."],
                'independent study · PyTorch', "The diagram shows its architecture.", sans, mono, go='Read the study ↗')


# ---------- link pills ----------

def pill(text, sans, solid=False, ext=False):
    TEXTS.clear()
    label = text + (" ↗" if ext else "")
    w = sans.width(label, 14, 700) + 36
    H = 38
    fill, ink, stroke = (HOT, "#000", HOT) if solid else (WIN, INK, "rgba(255,255,255,0.16)")
    body = (f'<rect x="0.75" y="0.75" width="{w - 1.5:.1f}" height="{H - 1.5}" rx="{(H - 1.5) / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            + t(w / 2, 24.5, label, "pl", "middle"))
    css = f".pl{{font-size:14px;font-weight:700;fill:{ink};}}"
    return doc(round(w), H, body, css, [(SANS, sans, "400 800")], label), round(w)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    site, sans = Path(sys.argv[1]), Face(Path(sys.argv[2]))
    mono = Face(site / "public/fonts/jetbrains-mono.woff2")
    files = {
        "shlokos.svg": hero(site, sans, mono),
        "card-leveledge.svg": leveledge(site, sans, mono),
        "card-phishaware.svg": phishaware(site, sans, mono),
        "card-nuhire.svg": nuhire(site, sans, mono),
        "card-hedging.svg": hedging(site, sans, mono),
        "card-sga.svg": sga(site, sans, mono),
        "card-nurateon.svg": nurateon(site, sans, mono),
    }
    for name, (text, solid, ext) in {"pill-site.svg": ("Open ShlokOS", True, True), "pill-resume.svg": ("Resume", False, False),
                                     "pill-linkedin.svg": ("LinkedIn", False, True), "pill-email.svg": ("Email", False, False)}.items():
        files[name] = pill(text, sans, solid, ext)[0]
    assert not OVER, OVER
    for name, svg in files.items():
        (HERE / name).write_text(svg)
        print(f"{name:22} {len(svg.encode()) // 1024:4} KB")

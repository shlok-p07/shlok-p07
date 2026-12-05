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

CW, CH = 480, 352  # each card; the window sits inside with room for its shadow

CARD_CSS = f"""
.tt{{font-size:14px;font-weight:600;fill:{INK};}}
.h{{font-size:16.5px;font-weight:700;fill:{INK};letter-spacing:-0.005em;}}
.p{{font-size:13px;fill:{MUTED};}}
.f{{font-size:11px;fill:{MUTED};}}
.go{{font-size:12.5px;font-weight:700;fill:{HOT};}}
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


def card(title, icon, visual, css, head, body, foot, label, sans, mono, go="repo ↗"):
    x, y, w, h = 12, 8, CW - 24, CH - 28
    out = [f"<defs>{CARD_SHADOW}</defs>", window(x, y, w, h, title, icon=icon), visual]
    ty = 228
    out.append(t(x + 20, ty, head, "h"))
    for i, line in enumerate(body):
        out.append(t(x + 20, ty + 22 + i * 18, line, "p"))
    out.append(f'<line x1="{x + 20}" y1="{y + h - 32}" x2="{x + w - 20}" y2="{y + h - 32}" stroke="{HAIR}"/>')
    out.append(t(x + 20, y + h - 13, foot, "m f"))
    out.append(t(x + w - 20, y + h - 13, go, "go", "end"))
    out.append("</g>")
    for s in [head, *body]:
        width = sans.width(s, 16.5 if s == head else 13, 700 if s == head else 400)
        assert width < w - 40, (s, width)
    assert mono.width(foot, 11) + sans.width(go, 12.5, 700) < w - 56, foot
    return doc(CW, CH, "\n".join(out), CARD_CSS + css, [(SANS, sans, "400 800"), (MONO, mono, "400 800")], label)


def logo_icon(site, name, x=26, y=19, size=18):
    inner = (site / f"src/assets/logos/{name}.svg").read_text().split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<g transform="translate({x} {y}) scale({size / 32})">{inner.split("-->", 1)[-1]}</g>'


def logo_img(site, name, x=26, y=19, size=18):
    uri, (w, h) = png(site / f"src/assets/logos/{name}.webp", (72, 72))
    k = size / max(w, h)
    return (f'<rect x="{x - 1}" y="{y - 1}" width="{size + 2}" height="{size + 2}" rx="5" fill="#fff"/>'
            f'<image x="{x + (size - w * k) / 2:.1f}" y="{y + (size - h * k) / 2:.1f}" width="{w * k:.1f}" height="{h * k:.1f}" href="{uri}"/>')


def leveledge(site, sans, mono):
    TEXTS.clear()
    P = 9
    css = [loop(f"b{i}", 0.3 + i * 0.45, P - 1, P) for i in range(4)]
    css += [loop(f"l{i}", 0.6 + i * 0.45, P - 1, P) for i in range(3)]
    css.append(loop("stamp", 2.4, P - 1, P, "opacity:0;transform:scale(1.25) rotate(-8deg)", "opacity:1;transform:scale(1) rotate(-8deg)"))
    css.append(loop("close", 3.3, P - 1, P, "opacity:0;transform:translateX(18px)", "opacity:1;transform:translateX(0)"))
    v = []
    bx, by, bw, bh, gap = 34, 70, 76, 66, 18
    for i in range(4):
        x = bx + i * (bw + gap)
        v.append(f'<g class="b{i}"><rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="9" fill="{RAISE}" stroke="{HAIR}"/>')
        v.append(t(x + 10, by + 20, f"#{i + 1}", "m c", extra=f' fill="{HOT}"'))
        v.append(t(x + 10, by + 38, "forecast", "sb"))
        v.append(t(x + 10, by + 55, "prev " + (f"h{i}" if i else "0"), "m s") + "</g>")
        if i < 3:
            lx = x + bw
            v.append(f'<g class="l{i}" stroke="{MUTED}" stroke-width="1.5" fill="none"><path d="M{lx + 3} {by + bh / 2}h{gap - 7}"/>'
                     f'<path d="M{lx + gap - 8} {by + bh / 2 - 4}l4 4-4 4"/></g>')
    # the outside timestamp over the batch, then the close it predicts
    v.append(f'<g class="stamp fb"><rect x="134" y="150" width="132" height="26" rx="6" fill="{WIN}" stroke="{HOT}" stroke-width="1.5"/>'
             + t(200, 167.5, "RFC 3161 timestamp", "m c", "middle", f' fill="{HOT}"') + "</g>")
    cx = 432
    v.append(f'<g class="close"><path d="M{cx} 62v112" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 4"/>'
             + t(cx - 8, 160, "market", "sb", "end") + t(cx - 8, 176, "close", "sb", "end") + "</g>")
    return card(
        "LevelEdge", logo_icon(site, "leveledge"), "\n".join(v), "".join(css),
        "On record before the close it predicts",
        ["Each forecast is hash-chained to the one before, and an",
         "outside authority timestamps every batch, so no forecast",
         "can be added or changed once its outcome exists."],
        "co-maintainer · ledger · forecaster v2 · AWS",
        "LevelEdge: every forecast is hash-chained to the one before and timestamped by an outside authority (RFC 3161) "
        "before the market close it predicts, so the track record can't be edited. Co-maintainer: ledger, forecaster v2, AWS scan.",
        sans, mono)


def phishaware(site, sans, mono):
    TEXTS.clear()
    P = 8
    cues = [("Mismatched sender domain", 0.6), ("Urgency or pressure", 1.6), ("Suspicious link", 2.6)]
    css = [loop(f"q{i}", at, P - 0.9, P) for i, (_, at) in enumerate(cues)]
    css.append(loop("score", 3.6, P - 0.9, P, "opacity:0;transform:translateY(6px)", "opacity:1;transform:translateY(0)"))
    v = [f'<rect x="32" y="62" width="244" height="120" rx="10" fill="#fff"/>']
    v.append(t(46, 84, "IT Security", "c", extra=' fill="#1d1d1f"'))
    v.append(t(46, 100, "it-support@accounts-verify-portal.com", "m tiny", extra=' fill="#6e6e73"'))
    v.append(t(46, 124, "Action required: verify your", "c", extra=' fill="#1d1d1f"'))
    v.append(t(46, 140, "account in 24 hours", "c", extra=' fill="#1d1d1f"'))
    v.append(f'<rect x="46" y="152" width="122" height="20" rx="5" fill="#1f4fbf"/>' + t(107, 166, "Verify My Account →", "c", "middle", ' fill="#fff"'))
    m = mono.width("x", 10)
    pre = sans.width("account in ", 11, 600)
    boxes = [(46 + 11 * m + 1, 90, 26 * m + 3, 14), (46 + pre, 129, sans.width("24 hours", 11, 600) + 4, 15), (43, 149, 128, 26)]
    chip_y = [70, 104, 138]
    for i, ((name, _), (bx, by, bw, bh)) in enumerate(zip(cues, boxes)):
        v.append(f'<g class="q{i}"><rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" rx="4" fill="none" stroke="{HOT}" stroke-width="1.6"/>')
        cw = sans.width(name, 11, 600) + 28
        assert 284 + cw < 462, name
        v.append(f'<rect x="284" y="{chip_y[i]}" width="{cw:.1f}" height="24" rx="12" fill="rgba(255,91,31,0.14)" stroke="{HOT}"/>'
                 f'<circle cx="295" cy="{chip_y[i] + 12}" r="3" fill="{HOT}"/>' + t(303, chip_y[i] + 16, name, "c", extra=f' fill="{INK}"') + "</g>")
    v.append(f'<g class="score">' + t(284, 186, "3 of 3 cues caught", "sb") + "</g>")
    return card(
        "PhishAware", logo_icon(site, "phishaware"), "\n".join(v), "".join(css),
        "Grades the cues each learner misses",
        ["Writes role-specific phishing across six channels. It runs",
         "on one AWS CDK stack, and CI fails if the template opens",
         "any port but 80 and 443, so the server has no SSH."],
        "team lead · AWS infra + ML · CDK · FastAPI",
        "PhishAware: phishing training that writes role-specific attacks across six channels and grades the cues each learner "
        "misses. One AWS CDK stack; CI fails if the template opens any port but 80 and 443, so the server has no SSH. Team lead, AWS and ML.",
        sans, mono)


def nuhire(site, sans, mono):
    TEXTS.clear()
    P = 9
    css = [loop(f"r{i}", 0.6 + i * 0.35, P - 1, P, "transform:scaleX(0)", "transform:scaleX(1)") for i in range(3)]
    css.append(loop("arrow", 1.9, P - 1, P))
    css.append(loop("err", 3.4, P - 1, P, "opacity:0;transform:translateY(6px)", "opacity:1;transform:translateY(0)"))
    css.append(".r0,.r1,.r2{transform-box:fill-box;transform-origin:0 50%;}")
    v = [f'<rect x="32" y="62" width="150" height="104" rx="9" fill="{RAISE}" stroke="{HAIR}"/>']
    lines = [("Sample Candidate", "sb", 82), ("sample@example.edu", "m s", 99), ("(555) 010-0199", "m s", 115)]
    for (s, cls, yy) in lines:
        v.append(t(44, yy, s, cls))
    for i, (s, cls, yy) in enumerate(lines):
        w_ = (sans.width(s, 12, 600) if cls == "sb" else mono.width(s, 11)) + 6
        v.append(f'<rect class="r{i}" x="41" y="{yy - 11}" width="{w_:.1f}" height="14" rx="3" fill="#000"/>')
    for i, ww in enumerate([118, 96, 108]):
        v.append(f'<rect x="44" y="{128 + i * 11}" width="{ww}" height="5" rx="2.5" fill="{RAISE2}"/>')
    v.append(f'<g class="arrow"><path d="M190 114h26" stroke="{MUTED}" stroke-width="1.5"/><path d="M212 110l4 4-4 4" stroke="{MUTED}" stroke-width="1.5" fill="none"/>'
             f'<rect x="224" y="100" width="104" height="28" rx="14" fill="rgba(48,209,88,0.14)" stroke="{OK}"/>' + t(276, 118.5, "StrippedText", "m c", "middle", f' fill="{INK}"')
             + f'<path d="M334 114h22" stroke="{MUTED}" stroke-width="1.5"/><path d="M352 110l4 4-4 4" stroke="{MUTED}" stroke-width="1.5" fill="none"/>'
             f'<rect x="364" y="100" width="76" height="28" rx="14" fill="{RAISE}" stroke="{HAIR}"/>' + t(402, 118.5, "Gemini", "sb", "middle") + "</g>")
    v.append(f'<g class="err"><rect x="32" y="174" width="408" height="22" rx="6" fill="rgba(255,105,97,0.12)"/>'
             + t(42, 189, "generate(prompt, rawText)", "m k") + t(430, 189, "TS2345: string ≠ StrippedText", "m c", "end", f' fill="{NO}"') + "</g>")
    return card(
        "NU Hire", logo_img(site, "nuhire"),
        "\n".join(v), "".join(css),
        "A raw resume can't reach the model",
        ["The Gemini client only takes StrippedText, a branded type",
         "that only the redactor makes, so sending contact details",
         "is a compile error, not a code-review catch."],
        "lead, AI resume screener · TypeScript · CI",
        "NU Hire: the Gemini client only accepts StrippedText, a branded TypeScript type that only the contact-info redactor creates, "
        "so passing a raw resume fails to compile (TS2345). Lead of the AI resume screener; owns CI and releases.",
        sans, mono)


def hedging(site, sans, mono):
    TEXTS.clear()
    P = 9
    rows = [("PPO", "vs delta hedging", "no significant edge"), ("SAC", "vs delta hedging", "no significant edge"),
            ("Whalley-Wilmott", "vs delta hedging", "as cheap, fewer trades")]
    css = [loop(f"v{i}", 1.0 + i * 0.6, P - 1, P, "opacity:0;transform:translateX(-8px)", "opacity:1;transform:translateX(0)") for i in range(3)]
    css.append(loop("no", 0.3, P - 1, P, "opacity:0;transform:scale(0.9)", "opacity:1;transform:scale(1)"))
    css.append(".no{transform-box:fill-box;transform-origin:0 100%;}")
    css.append(f".big{{font-size:64px;font-weight:800;letter-spacing:-0.04em;fill:{HOT};}}")
    v = [t(32, 80, "Can RL out-hedge delta hedging?", "sb")]
    v.append(f'<g class="no">' + t(28, 156, "No.", "m big") + "</g>")
    for i, (a, b_, c) in enumerate(rows):
        y = 94 + i * 34
        v.append(f'<g class="v{i}"><rect x="152" y="{y}" width="292" height="28" rx="7" fill="{RAISE}" stroke="{HAIR}"/>')
        assert sans.width(a, 12, 600) + mono.width(c, 11) + 36 < 292, a
        v.append(t(164, y + 18.5, a, "sb") + t(432, y + 18.5, c, "m c", "end", f' fill="{OK if i == 2 else MUTED}"') + "</g>")
    v.append(t(152, 206, "10,000-resample paired bootstrap", "m s"))
    return card(
        "RL option hedging", f'<path d="M26 37l5-6 4 3 4-7 5 4M26 40h18" transform="translate(0 -2)" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-linejoin="round"/>',
        "\n".join(v), "".join(css),
        "A null result, shipped as the headline",
        ["PPO and SAC agents hedged a short call on SPY across",
         "10,800 episodes, and a 1997 closed-form hedge tied or",
         "beat both. The repo leads with that null result."],
        "independent study · PyTorch · SB3 · Streamlit",
        "RL option hedging: can reinforcement learning out-hedge delta hedging? No. PPO and SAC showed no significant edge across "
        "10,800 episodes under a 10,000-resample paired bootstrap; the Whalley-Wilmott band was as cheap with far fewer trades.",
        sans, mono)


def sga(site, sans, mono):
    TEXTS.clear()
    P = 9
    checks = [("Image has no alt text", (44, 96, 92, 50)), ("Contrast 2.5:1, needs 4.5:1", (146, 104, 104, 9)),
              ('Link text says "click here"', (146, 136, 56, 12))]
    css = [loop(f"k{i}", 0.7 + i * 0.7, P - 1, P, "opacity:0;transform:translateX(6px)", "opacity:1;transform:translateX(0)") for i in range(3)]
    css.append(loop("ask", 3.1, P - 1, P, "opacity:0;transform:scale(0.96)", "opacity:1;transform:scale(1)"))
    css.append(".ask{transform-box:fill-box;transform-origin:50% 50%;}")
    # the page being edited
    v = [f'<rect x="32" y="62" width="230" height="134" rx="9" fill="#fff"/>',
         f'<rect x="44" y="74" width="120" height="10" rx="3" fill="#1d1d1f"/>',
         f'<rect x="44" y="96" width="92" height="50" rx="5" fill="#d2d2d7"/>',
         '<path d="M56 136l14-16 10 10 8-7 12 13z" fill="#aeaeb2"/>',
         f'<rect x="146" y="98" width="104" height="5" rx="2.5" fill="#86868b"/>',
         f'<rect x="146" y="106" width="96" height="5" rx="2.5" fill="#d2d2d7"/>',
         f'<rect x="146" y="114" width="100" height="5" rx="2.5" fill="#86868b"/>',
         f'<rect x="146" y="122" width="70" height="5" rx="2.5" fill="#86868b"/>',
         t(146, 145, "click here", "c", extra=' fill="#0066cc" text-decoration="underline"'),
         f'<rect x="44" y="158" width="206" height="5" rx="2.5" fill="#86868b"/>',
         f'<rect x="44" y="168" width="180" height="5" rx="2.5" fill="#86868b"/>']
    # the Checks panel
    v.append(f'<rect x="272" y="62" width="184" height="134" rx="9" fill="{RAISE}" stroke="{HAIR}"/>')
    v.append(t(284, 82, "Checks", "sb"))
    for i, (name, (bx, by, bw, bh)) in enumerate(checks):
        y = 92 + i * 30
        assert 296 + sans.width(name, 11, 600) < 452, name
        v.append(f'<g class="k{i}"><rect x="{bx - 3}" y="{by - 3}" width="{bw + 6}" height="{bh + 6}" rx="4" fill="none" stroke="{NO}" stroke-width="1.6"/>'
                 f'<rect x="280" y="{y}" width="168" height="24" rx="6" fill="rgba(255,105,97,0.12)"/>'
                 f'<circle cx="290" cy="{y + 12}" r="3" fill="{NO}"/>' + t(298, y + 16, name, "c", extra=f' fill="{INK}"') + "</g>")
    # publishing with errors asks first
    v.append(f'<g class="ask"><rect x="58" y="150" width="186" height="40" rx="9" fill="{WIN}" stroke="{HAIR}" filter="url(#sh)"/>'
             + t(151, 174, "3 errors. Publish anyway?", "sb", "middle")
             + "</g>")
    return card(
        "SGA website", logo_img(site, "sga"), "\n".join(v), "".join(css),
        "Problems flagged before a page goes live",
        ["Lead engineer on the CMS replacing Student Government's",
         "Squarespace site. My accessibility layer adds keyboard-only",
         "editing and checks alt text, contrast, headings and links."],
        "lead SWE · a11y · Next.js · Puck · in review",
        "SGA website: lead software engineer on the Next.js and Puck CMS replacing Student Government's Squarespace site. "
        "My accessibility layer, in review as PR 165, adds keyboard-only editing and a Checks panel that flags missing alt text, "
        "low contrast, skipped headings and vague links, and asks before a page with errors is published.",
        sans, mono, go="PR #165 ↗")


def nurateon(site, sans, mono):
    TEXTS.clear()
    P = 9
    srcs = ["DineOnCampus, live", "Scraper cache", "Saved on this device", "Bundled schedule"]
    css = [loop("x0", 0.6, P - 1, P), loop("x1", 1.3, P - 1, P), loop("x2", 2.0, P - 1, P)]
    css.append(loop("menu", 2.5, P - 1, P, "opacity:0;transform:translateY(6px)", "opacity:1;transform:translateY(0)"))
    v = []
    for i, name in enumerate(srcs):
        y = 62 + i * 34
        v.append(f'<rect x="32" y="{y}" width="200" height="28" rx="7" fill="{RAISE}" stroke="{HAIR}"/>')
        v.append(t(44, y + 18.5, name, "sb", extra=' opacity="0.55"' if i == 3 else ""))
        if i < 2:  # unreachable: struck through
            v.append(f'<g class="x{i}"><rect x="32" y="{y}" width="200" height="28" rx="7" fill="rgba(255,105,97,0.1)" stroke="{NO}"/>'
                     f'<path d="M212 {y + 9}l10 10M222 {y + 9}l-10 10" stroke="{NO}" stroke-width="1.8" stroke-linecap="round"/></g>')
        elif i == 2:
            v.append(f'<g class="x2"><rect x="32" y="{y}" width="200" height="28" rx="7" fill="rgba(48,209,88,0.12)" stroke="{OK}"/>'
                     f'<path d="M211 {y + 14}l4 4 8-9" stroke="{OK}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    # the menu it shows, labelled with where it came from
    v.append(f'<g class="menu"><rect x="244" y="62" width="212" height="130" rx="9" fill="{RAISE}" stroke="{HAIR}"/>')
    v.append(t(256, 84, "Stetson East", "sb") + t(444, 84, "Dinner", "m s", "end"))
    label = "Saved copy, not live"
    lw = sans.width(label, 11, 600) + 24
    v.append(f'<rect x="256" y="94" width="{lw:.1f}" height="22" rx="11" fill="rgba(255,91,31,0.14)" stroke="{HOT}"/>'
             f'<circle cx="267" cy="105" r="3" fill="{HOT}"/>' + t(275, 109, label, "c", extra=f' fill="{INK}"'))
    for i, ww in enumerate([150, 124, 138]):
        v.append(f'<rect x="256" y="{128 + i * 18}" width="{ww}" height="8" rx="4" fill="{RAISE2}"/>')
    v.append("</g>")
    return card(
        "NURateOn", logo_img(site, "nudining"), "\n".join(v), "".join(css),
        "Menus still load when the dining API is down",
        ["Reads Northeastern's dining menus live, then falls back to",
         "a scraper cache, the copy on the device and a bundled",
         "schedule, and labels each page with which one it shows."],
        "lead author · sole maintainer · React · Firebase",
        "NURateOn: live menus for Northeastern's dining halls. When the live source is down it falls back to a scraper cache, "
        "the copy saved on the device and a bundled schedule, and labels every page with which source it shows. Lead author and sole maintainer.",
        sans, mono)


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
    for name, svg in files.items():
        (HERE / name).write_text(svg)
        print(f"{name:22} {len(svg.encode()) // 1024:4} KB")

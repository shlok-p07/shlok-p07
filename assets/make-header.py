"""Draws the README's header, a drafting title block, as one SVG per GitHub theme.

GitHub shows README images as <img>, which can't fetch fonts, so the face is
embedded: JetBrains Mono (SIL OFL 1.1, see JetBrainsMono-OFL.txt), cut down to
the characters the header uses.

    pip install fonttools brotli
    python assets/make-header.py path/to/jetbrains-mono.woff2

Edit FIELDS or NAME, then run it again; it rewrites header-dark.svg and
header-light.svg next to this file.
"""

import base64
import io
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

NAME = "SHLOK PATEL"
ROLE = "software engineer · backend, cloud, applied ML"
FIELDS = [
    ("SCHOOL", "Northeastern · CS + FinTech · 2029"),
    ("NEXT", "Travelers · SWE co-op · Jan 2027"),
    ("OPEN TO", "Summer 2027 internships"),
    ("SITE", "shlokpatel.tech"),
]
THEMES = {
    # GitHub's own canvas, text and muted-text colours, plus ShlokOS's orange for the marks
    "dark": {"bg": "#0d1117", "ink": "#e6edf3", "muted": "#9198a1", "rule": "#3d444d", "hot": "#ff5b1f"},
    "light": {"bg": "#ffffff", "ink": "#1f2328", "muted": "#59636e", "rule": "#d1d9e0", "hot": "#e5480f"},
}

W, H = 840, 132
SPLIT = 470  # where the name cell ends and the field grid starts
ADV = 0.6  # JetBrains Mono's advance width, in em


def font_data(src: Path) -> str:
    text = NAME + ROLE + "".join(k + v for k, v in FIELDS)
    font = TTFont(src)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt"]
    opts.name_IDs = ["*"]  # keep the copyright and licence records
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def svg(t: dict, font: str) -> str:
    row = (H - 2) / len(FIELDS)
    label_w = max(len(k) for k, _ in FIELDS) * (ADV + 0.08) * 10.5 + 30  # labels are tracked 0.08em
    fields = []
    for i, (k, v) in enumerate(FIELDS):
        y = 1 + row * i
        if i:
            fields.append(f'<line x1="{SPLIT}" y1="{y:.1f}" x2="{W - 1}" y2="{y:.1f}" stroke="{t["rule"]}"/>')
        mid = y + row / 2 + 4
        fields.append(f'<text x="{SPLIT + 14}" y="{mid:.1f}" class="k">{escape(k)}</text>')
        fields.append(f'<text x="{SPLIT + label_w:.1f}" y="{mid:.1f}" class="v">{escape(v)}</text>')
    label_x = SPLIT + label_w - 8
    mark = (  # a registration mark in the name cell's corner
        f'<g stroke="{t["hot"]}" stroke-width="1.5"><circle cx="30" cy="30" r="7" fill="none"/>'
        '<line x1="18" y1="30" x2="42" y2="30"/><line x1="30" y1="18" x2="30" y2="42"/></g>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">
<style>
@font-face {{ font-family: "JBM"; font-weight: 100 800; src: url(data:font/woff2;base64,{font}) format("woff2"); }}
text {{ font-family: "JBM", ui-monospace, "SF Mono", Menlo, Consolas, monospace; }}
.n {{ font-size: 40px; font-weight: 800; letter-spacing: 0.02em; fill: {t["ink"]}; }}
.r {{ font-size: 14px; fill: {t["muted"]}; }}
.k {{ font-size: 10.5px; font-weight: 700; letter-spacing: 0.08em; fill: {t["muted"]}; }}
.v {{ font-size: 13px; font-weight: 500; fill: {t["ink"]}; }}
</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="6" fill="{t["bg"]}" stroke="{t["rule"]}"/>
<line x1="{SPLIT}" y1="1" x2="{SPLIT}" y2="{H - 1}" stroke="{t["rule"]}"/>
<line x1="{label_x:.1f}" y1="1" x2="{label_x:.1f}" y2="{H - 1}" stroke="{t["rule"]}"/>
{mark}
<text x="28" y="88" class="n">{escape(NAME)}</text>
<text x="29" y="112" class="r">{escape(ROLE)}</text>
{chr(10).join(fields)}
</svg>
"""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    font = font_data(Path(sys.argv[1]))
    here = Path(__file__).parent
    for name, theme in THEMES.items():
        (here / f"header-{name}.svg").write_text(svg(theme, font))
    print(f"wrote header-dark.svg and header-light.svg, font {len(font) * 3 // 4 // 1024} KB")

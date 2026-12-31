"""Build assets/banner.svg.

GitHub shows SVGs as images, which cannot load web fonts, so text is drawn as outlines.

Usage:
  pip install fonttools
  Download Familjen Grotesk (variable TTF) from Google Fonts, then:
  python scripts/build_banner.py path/to/FamiljenGrotesk[wght].ttf
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

# --- Edit these ---------------------------------------------------------
NAME = ["Saad", "Mehmood"]
ROLE = "Full-stack and mobile developer"
# Rows as shown once the wheel stops. The middle row is the selected one.
ROWS = [
    ("Web apps", "Next.js"),
    ("APIs", "NestJS"),
    ("Mobile apps", "React Native"),
    ("Web apps", "React"),
    ("APIs", "Node.js"),
]
PANEL, BAND, CAT, EYE = "#4331db", "#e8005a", "#120b3d", "#ffd23f"
SOFT = "#d3cdff"
# ------------------------------------------------------------------------

W, H = 840, 300
ROW_H, SIZE = 48, 25
COL_1, COL_2 = 488, 652
BAND_X, BAND_W = 466, 344
MID = H / 2

# Sits on the "oo" of the surname, eyes on the wheel, tail hanging over the letters.
CAT_ART = f'''<g fill="{CAT}">
<path class="t" d="M345 141c12 0 16 4 15 12s-3 10 2 14" fill="none" stroke="{CAT}" stroke-width="8" stroke-linecap="round"/>
<path d="M290 150c-5-26 8-48 30-48s35 22 30 48z"/>
<path d="M294 84c0-10 0-22 2-32 0-3 3-4 5-2l12 11c5-1 9-1 14 0l12-11c2-2 5-1 5 2 2 10 2 22 2 32 0 15-11 24-26 24s-26-9-26-24z"/>
</g>
<g class="b"><ellipse cx="309" cy="83" rx="7" ry="7.5" fill="{EYE}"/><ellipse cx="331" cy="83" rx="7" ry="7.5" fill="{EYE}"/>
<g class="p" fill="{CAT}"><ellipse cx="311.500" cy="83" rx="2.600" ry="5"/><ellipse cx="333.500" cy="83" rx="2.600" ry="5"/></g></g>
<path d="M317.500 93h5l-2.500 3z" fill="{BAND}"/>'''


def load(path, weight):
    font = instantiateVariableFont(TTFont(path), {"wght": weight})
    return font, font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def kerning(font):
    """Pair kerning from GPOS (pair-adjustment lookups used by the kern feature)."""
    gpos = font["GPOS"].table
    ids = {i for f in gpos.FeatureList.FeatureRecord if f.FeatureTag == "kern"
           for i in f.Feature.LookupListIndex}
    subtables = []
    for i in sorted(ids):
        for st in gpos.LookupList.Lookup[i].SubTable:
            st = getattr(st, "ExtSubTable", st)
            if st.LookupType == 2:
                subtables.append(st)

    def value(left, right):
        for st in subtables:
            if left not in st.Coverage.glyphs:
                continue
            if st.Format == 1:
                pairs = st.PairSet[st.Coverage.glyphs.index(left)].PairValueRecord
                for p in pairs:
                    if p.SecondGlyph == right:
                        return getattr(p.Value1, "XAdvance", 0) or 0
            else:
                c1 = st.ClassDef1.classDefs.get(left, 0)
                c2 = st.ClassDef2.classDefs.get(right, 0)
                v = st.Class1Record[c1].Class2Record[c2].Value1
                return getattr(v, "XAdvance", 0) or 0
        return 0
    return value


def outline(face, kern, text, x, y, size, tracking=0.0):
    _, glyphs, cmap, upm = face
    scale = size / upm
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
    names = [cmap[ord(c)] for c in text]
    for i, name in enumerate(names):
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += (glyphs[name].width + (kern(name, names[i + 1]) if i + 1 < len(names) else 0)) * scale
        x += tracking * size
    return pen.getCommands()


def main(font_path):
    bold, medium = load(font_path, 700), load(font_path, 500)
    kb, km = kerning(bold[0]), kerning(medium[0])
    name = "".join(outline(bold, kb, t, 37, 120 + i * 77, 84, -0.035) for i, t in enumerate(NAME))
    role = outline(medium, km, ROLE, 41, 246, 23)

    # Rows above the resting position are what scrolls past while the wheel spins.
    def strip(col, x, turns):
        n = len(ROWS)
        out = []
        for i in range(-turns * 3, n):
            # Column values repeat every 3 rows, so the spin lands seamlessly.
            text = ROWS[i][col] if i >= 0 else ROWS[i % 3][col]
            y = MID + (i - n // 2) * ROW_H + SIZE * 0.34
            out.append(outline(medium, km, text, x, y, SIZE))
        return "".join(out)

    turns = (3, 5)
    left, right = strip(0, COL_1, turns[0]), strip(1, COL_2, turns[1])
    d1, d2 = turns[0] * 3 * ROW_H, turns[1] * 3 * ROW_H
    label = f'{" ".join(NAME)}, {ROLE[0].lower() + ROLE[1:]}'
    top = MID - ROW_H / 2
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">
<style>
.l{{animation:l 1.9s cubic-bezier(.12,.72,.18,1) .3s backwards}}
.r{{animation:r 2.8s cubic-bezier(.12,.72,.18,1) .3s backwards}}
.p{{animation:p .28s ease-in-out .3s 8 alternate}}
.b{{animation:b .3s ease-in-out 3.3s 2;transform-origin:320px 83px}}
.t{{animation:t 1.1s ease-in-out .3s 4 alternate;transform-origin:345px 141px}}
@keyframes l{{from{{transform:translateY({d1}px)}}}}
@keyframes r{{from{{transform:translateY({d2}px)}}}}
@keyframes p{{from{{transform:translateY(-2.500px)}}to{{transform:translateY(2.500px)}}}}
@keyframes b{{50%{{transform:scaleY(.08)}}}}
@keyframes t{{to{{transform:rotate(-14deg)}}}}
@media (prefers-reduced-motion:reduce){{.l,.r,.p,.b,.t{{animation:none}}}}
</style>
<defs>
<path id="l" d="{left}"/>
<path id="r" d="{right}"/>
<linearGradient id="f" x2="0" y2="1"><stop offset=".08" stop-color="#fff" stop-opacity="0"/><stop offset=".36" stop-color="#fff" stop-opacity=".9"/><stop offset=".64" stop-color="#fff" stop-opacity=".9"/><stop offset=".92" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="{BAND_X}" y="0" width="{BAND_W}" height="{H}"><rect x="{BAND_X}" width="{BAND_W}" height="{H}" fill="url(#f)"/></mask>
<clipPath id="band"><rect x="{BAND_X}" y="{top}" width="{BAND_W}" height="{ROW_H}"/></clipPath>
<clipPath id="out"><path d="M{BAND_X} 0h{BAND_W}v{top}h-{BAND_W}zM{BAND_X} {top + ROW_H}h{BAND_W}V{H}h-{BAND_W}z"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="{PANEL}"/>
<path fill="#fff" d="{name}"/>
<path fill="{SOFT}" d="{role}"/>
{CAT_ART}
<rect x="{BAND_X}" y="{top}" width="{BAND_W}" height="{ROW_H}" rx="12" fill="{BAND}"/>
<g mask="url(#m)"><g clip-path="url(#out)" fill="{SOFT}"><use class="l" href="#l"/><use class="r" href="#r"/></g></g>
<g clip-path="url(#band)" fill="#fff"><use class="l" href="#l"/><use class="r" href="#r"/></g>
</svg>
'''
    path = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
    path.write_text(svg)
    print(path.name, len(svg) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])

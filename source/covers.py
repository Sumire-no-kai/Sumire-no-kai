"""Draws the six project covers in assets/: python source/covers.py

Each cover uses its project's own colours, mark and lettering. Text is outlined, so every reader sees the same letters.
"""
import csv
import io
import sys
import urllib.request
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "assets"
FONTS = HERE / "node_modules"
# Validation loss of the published GPT-2 run, pinned to the commit the cover was drawn from.
METRICS = "https://raw.githubusercontent.com/Sumire-no-kai/GPT2-from-scratch/b7146478002ca5dddc36647b4c17df0d350e0d23/reports/stage6-baseline/data/metrics.csv"


class Face:
    def __init__(s, f, w=None):
        s.f = TTFont(f); s.f = instantiateVariableFont(s.f, {"wght": w}) if w else s.f
        s.g, s.c, s.u = s.f.getGlyphSet(), s.f.getBestCmap(), s.f["head"].unitsPerEm
    def path(s, t, x, y, z, a="start", tr=0):
        k = z / s.u; adv = [s.g[s.c[ord(c)]].width * k + tr * z for c in t]
        x -= {"start": 0, "middle": .5, "end": 1}[a] * (sum(adv) - tr * z); out = ""
        for c, d in zip(t, adv):
            p = SVGPathPen(s.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")); s.g[s.c[ord(c)]].draw(TransformPen(p, (k, 0, 0, -k, x, y))); out += p.getCommands(); x += d
        return out


GEIST = FONTS / "@fontsource-variable/geist/files/geist-latin-wght-normal.woff2"
G6, G4 = Face(GEIST, 600), Face(GEIST, 450)
SILK = Face(FONTS / "@fontsource/silkscreen/files/silkscreen-latin-400-normal.woff2")
SERIF = Face(FONTS / "@fontsource/instrument-serif/files/instrument-serif-latin-400-normal.woff2")
MAN = Face(FONTS / "@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2", 700)


def label(name, sub, ink, face=G6, size=40, tr=-.03, dim=.72):
    return f'<path fill="{ink}" d="{face.path(name, 28, 328, size, tr=tr)}"/><path fill="{ink}" fill-opacity="{dim}" d="{G4.path(sub, 28, 356, 18.5)}"/>'


def wippen():
    u = 23.4; k = "".join(f'<rect{" class=k" if x == 7 else ""} x="{28 + (x - 1) * u:.1f}" y="{-24 if x == 7 else -10}" width="{2 * u:.1f}" height="{h * u + (14 if x == 7 else 0):.1f}" fill="{"#E0A93B" if x == 7 else "#F3EEE2"}"/>' for x, h in ((1, 5), (4, 11.4), (7, 8), (10, 11.4), (13, 5)))
    return "#121110", k.replace("class=k", 'class="k"') + label("WIPPEN", "Terminal coding agent", "#F3EEE2", SILK, 38, 0), ".k{animation:k 3.6s cubic-bezier(.3,0,.2,1) infinite}@keyframes k{0%,55%,100%{transform:none}66%,78%{transform:translateY(14px)}}"


def gpt2():
    raw = urllib.request.urlopen(METRICS, timeout=30).read().decode()
    p = [(int(r["tokens_seen"]) / 1e9, float(r["val_loss"])) for r in csv.DictReader(io.StringIO(raw)) if r["val_loss"]]
    X = lambda v: 384 * v / p[-1][0]; Y = lambda v: 250 - (v - 3) * 172
    d = "L".join(f"{X(a):.1f} {Y(v):.1f}" for a, v in p if v < 4.6); bx, by = next((X(a), Y(v)) for a, v in p if round(a * 1e9) == 17000 * 524288)
    x0 = X(next(a for a, v in p if v < 4.6))
    return "#2A1C5E", (f'<path d="M0 -40H{x0:.1f}L{d}V384H0Z" fill="#6B4DBE"/><path class="l" d="M{d}" fill="none" stroke="#F4EFFF" stroke-width="5" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/>'
        f'<path d="M0 {Y(3.2999):.1f}H384" stroke="#F4EFFF" stroke-opacity=".6" stroke-width="1.8" stroke-dasharray="6 6"/><path fill="#F4EFFF" fill-opacity=".78" d="{G4.path("OpenAI 3.300", 356, Y(3.2999) - 12, 18.5, "end")}"/>'
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="8" fill="#F0B94A" stroke="#6B4DBE" stroke-width="4"/><path fill="#fff" d="{G6.path("3.075", 356, by + 38, 25, "end")}"/>'
        + label("GPT-2", "124M, trained from scratch", "#FFFFFF", dim=.8)), ".l{animation:l 7s cubic-bezier(.4,0,.2,1) infinite}@keyframes l{0%{stroke-dashoffset:1}40%,100%{stroke-dashoffset:0}}"


def redcell():
    s = 10.4; c = "".join(f'<path fill="#8a8f98" fill-rule="evenodd" d="M{x} {y}h6v6h-6ZM{x + 1} {y + 1}v4h4v-4Z"/>' for y in (1, 9, 17) for x in (1, 9, 17) if (x, y) != (17, 9))
    return "#F3F4F6", f'<g transform="translate({28 - s:.1f} {28 - s:.1f}) scale({s})">{c}<path class="r" fill="#e5383b" d="M17 9h6v6h-6Z"/></g>' + label("RedCell", "Checks what agents really did", "#14171C"), ".r{transform-box:fill-box;transform-origin:center;animation:r 3s ease-in-out infinite}@keyframes r{0%,60%,100%{transform:none}75%{transform:scale(1.13)}}"


def vesqen():
    ln = "".join(f'<rect class="w" style="animation-delay:-{i * .7}s" x="{192 - w / 2}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="#E8DFC8" opacity="{o}"/>' for i, (y, w, h, o) in enumerate(((190, 184, 6, .8), (209, 136, 5, .6), (226, 88, 4, .45), (241, 46, 3, .3))))
    return "#1D4442", f'<g class="s"><circle cx="192" cy="142" r="98" fill="#E8DFC8"/></g><rect y="174" width="384" height="210" fill="#1D4442"/>{ln}' + label("Vesqen", "Offline music for Android", "#E8DFC8", SERIF, 54, -.01), ".s{animation:s 9s ease-in-out infinite alternate}@keyframes s{to{transform:translateY(22px)}}.w{transform-box:fill-box;transform-origin:center;animation:w 2.8s ease-in-out infinite alternate}@keyframes w{from{transform:scaleX(.82)}to{transform:scaleX(1.08)}}"


def skylink():
    a, b = "M50 31H35C28.9 31 24 35.9 24 42V51C24 57.1 28.9 62 35 62H52", "M56 46H73C79.1 46 84 50.9 84 57V66C84 72.1 79.1 77 73 77H58"
    return "#2864DC", (f'<g transform="translate(192 146) scale(3.7) translate(-54 -54)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="10"><path d="{a}" stroke="#fff"/><path d="{b}" stroke="#fff"/>'
        f'<path class="p" d="{a}" stroke="#8FB6FF" pathLength="1" stroke-dasharray=".001 2"/><path class="p q" d="{b}" stroke="#8FB6FF" pathLength="1" stroke-dasharray=".001 2"/></g>' + label("SkyLink", "Files to the device next to you", "#FFFFFF", MAN, 40, -.03, .85)), ".p{animation:p 3.2s linear infinite}.q{animation-delay:1.1s}.p{stroke-dashoffset:0;opacity:0}@keyframes p{0%{stroke-dashoffset:0;opacity:0}3%{opacity:1}31%{opacity:1}34%,100%{stroke-dashoffset:-1;opacity:0}}"


def note():
    L = "M192 92C160 58 100 50 48 62V226C100 214 160 222 192 254Z"; R_ = "M192 92C224 58 284 50 336 62V226C284 214 224 222 192 254Z"
    return "#0B6147", (f'<path d="M48 74V240C100 230 160 236 192 264C224 236 284 230 336 240V74Z" fill="#06402E" opacity=".55"/><path d="{L}" fill="#FBFBF7"/><path d="{R_}" fill="#EFF1EA"/><path class="t" d="{R_}" fill="#FFFFFF"/><path class="b" d="M270 54h34v78l-17-17-17 17Z" fill="#12855F"/>'
        + label("Note Portal", "Your Markdown, as a site", "#FFFFFF", dim=.82)), ".t{transform-origin:192px 0;animation:t 5s cubic-bezier(.5,0,.3,1) infinite}@keyframes t{0%,40%{transform:none}75%,100%{transform:scaleX(-1)}}.t{opacity:1}"


OUT.mkdir(parents=True, exist_ok=True)
for i, (key, fn, alt) in enumerate((("wippen", wippen, "Wippen"), ("gpt2", gpt2, "GPT-2 from scratch"), ("redcell", redcell, "RedCell"), ("vesqen", vesqen, "Vesqen"), ("skylink", skylink, "SkyLink"), ("note-portal", note, "Note Portal"))):
    bg, body, css = fn(); col = i % 3
    (OUT / f"cover-{key}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" role="img"><title>{alt}</title><style>@media (prefers-reduced-motion:no-preference){{{css.split("@keyframes")[0]}}}@keyframes{"@keyframes".join(css.split("@keyframes")[1:])}</style>'
        f'<svg x="{col * 8}" width="384" height="384" viewBox="0 0 384 384"><clipPath id="c"><rect width="384" height="384" rx="18"/></clipPath><g clip-path="url(#c)"><rect width="384" height="384" fill="{bg}"/>{body}</g><rect x=".75" y=".75" width="382.5" height="382.5" rx="17.5" fill="none" stroke="#808890" stroke-opacity=".28" stroke-width="1.5"/></svg></svg>\n')

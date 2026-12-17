#!/usr/bin/env python3
"""Build the animated briefing card for the SAIR Understanding Challenge repository.

Original artwork in the palette these repositories already use, so the animation
can live in the repository and be attached to a post without borrowing the
competition site's own canvas.

The card describes the competition itself and is meant to outlast it, so it
carries no date, no standing and no count that will change. The limits are the
ones the organisers publish, and the three identities are checked exactly by
tests/test_picture.py.

    python .github/scripts/build_briefing_card.py .github/assets

Pillow only.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from src.picture import turns  # noqa: E402

W, H = 1200, 630
BG = (0x34, 0x08, 0x25)
PANEL = (0x3E, 0x0E, 0x2C)
EDGE = (0x6B, 0x2F, 0x4F)
INK = (0xF5, 0xF5, 0xF5)
DIM = (0xA5, 0x9C, 0xA1)
ROSE = (0xC9, 0xA9, 0xB8)
PALE = (0xD8, 0xD2, 0xD6)
GREEN = (0x2E, 0xA0, 0x43)
FRAMES, MS = 30, 90
M = 56

MONO = "C:/Windows/Fonts/consola.ttf"
SEMI = "C:/Windows/Fonts/seguisb.ttf"
UI = "C:/Windows/Fonts/segoeui.ttf"
MARK = Path(__file__).resolve().parent.parent / "assets" / "sair-mark.png"

_fc = {}


def f(path, size):
    if (path, size) not in _fc:
        _fc[(path, size)] = ImageFont.truetype(path, size)
    return _fc[(path, size)]


# The argument behind the picture, one line per figure, in the units that make
# the count come out whole: small squares for the square, small triangles for
# the triangle and the hexagon. Each line is proved in Lean and checked exactly.
LINES = [
    "triangle     (a + b)\u00b2  =  c\u00b2 + 3ab      so   c\u00b2 = a\u00b2 + b\u00b2 \u2212 ab",
    "square       (a + b)\u00b2  =  c\u00b2 + 2ab      so   c\u00b2 = a\u00b2 + b\u00b2",
    "hexagon     6(a + b)\u00b2  = 6c\u00b2 + 6ab      so   c\u00b2 = a\u00b2 + b\u00b2 + ab",
]


def panel(d, box, active=False):
    d.rounded_rectangle(box, radius=12, fill=PANEL,
                        outline=ROSE if active else EDGE, width=2 if active else 1)


def head(im, d, title, sub):
    mark = Image.open(MARK).convert("RGBA").resize((56, 56), Image.LANCZOS)
    im.paste(mark, (M, 26), mark)
    # wordmark and strapline together span the same 26..82 band as the mark
    d.text((M + 74, 22), "SAIR", font=f(SEMI, 30), fill=INK)
    d.text((M + 76, 60), "Foundation for Science and AI Research", font=f(UI, 16), fill=DIM)
    d.text((M, 100), title, font=f(SEMI, 46), fill=INK)
    d.text((M + 2, 158), sub, font=f(UI, 21), fill=ROSE)
    d.line([M, 196, W - M, 196], fill=EDGE)


def stats(d, y, cells):
    """A rule, then figure-over-label blocks justified with equal gaps between."""
    d.line([M, y, W - M, y], fill=EDGE)
    fb, fs = f(SEMI, 34), f(UI, 16)
    widths = [max(d.textlength(b, font=fb), d.textlength(s, font=fs)) for b, s in cells]
    gap = ((W - 2 * M) - sum(widths)) / (len(cells) - 1) if len(cells) > 1 else 0
    x = float(M)
    for (big, small), w in zip(cells, widths):
        d.text((x, y + 20), big, font=fb, fill=INK)
        d.text((x, y + 66), small, font=fs, fill=DIM)
        x += w + gap


def foot(d, competition):
    """One line, three zones: who made it, what it is, where to find more."""
    d.line([M, H - 62, W - M, H - 62], fill=EDGE)
    y = H - 42
    d.text((M, y), "Amey Thakur", font=f(SEMI, 22), fill=INK)
    cw = d.textlength(competition, font=f(UI, 19))
    d.text(((W - cw) / 2, y + 3), competition, font=f(UI, 19), fill=PALE)
    link = "github.com/Amey-Thakur"
    d.text((W - M - d.textlength(link, font=f(MONO, 17)), y + 4), link,
           font=f(MONO, 17), fill=ROSE)


def pipeline(d, t, boxes):
    x, wbox = M, (W - 2 * M - 2 * 52) // 3      # three boxes and two gaps, flush to both margins
    for k, (a, b) in enumerate(boxes):
        on = k <= (t * 3) % 3 < k + 1
        panel(d, [x, 214, x + wbox, 320], active=on)
        d.text((x + 20, 240), a, font=f(MONO, 20), fill=INK if on else PALE)
        d.text((x + 20, 274), b, font=f(UI, 15), fill=ROSE if on else DIM)
        if k < 2:
            x0, x1 = x + wbox + 6, x + wbox + 46
            d.line([x0, 267, x1, 267], fill=EDGE, width=2)
            travel = (t * 2 + k * 0.5) % 1.0
            dx = x0 + (x1 - x0) * travel
            d.ellipse([dx - 4, 263, dx + 4, 271], fill=ROSE)
        x += wbox + 52


def figures(im, lit):
    """The three polygons, beside the line each one belongs to. Drawn at four
    times the size and reduced, because the panel is small and a one pixel
    slanted line is mostly staircase."""
    k, size, gap, right = 4, 82, 30, W - M - 24
    x0 = right - 3 * size - 2 * gap
    tile = Image.new("RGB", ((3 * size + 2 * gap) * k + 8 * k, (size + 8) * k), PANEL)
    pen = ImageDraw.Draw(tile)
    for m, n in enumerate((3, 4, 6)):
        fig = turns.figure(n, 2, 3)
        flat = [[(float(p[0]) + (0 if n == 4 else float(p[1]) / 2),
                  -float(p[1]) * (1 if n == 4 else math.sqrt(3) / 2))
                 for p in poly] for poly in (fig.outer, fig.inner)]
        xs, ys = [p[0] for p in flat[0]], [p[1] for p in flat[0]]
        u = size / max(max(xs) - min(xs), max(ys) - min(ys))
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        ox, oy = 4 + m * (size + gap) + size / 2, 4 + size / 2
        for poly, width, colour in ((flat[0], 1.6, EDGE if m != lit else ROSE),
                                    (flat[1], 2.2, ROSE if m != lit else INK)):
            pts = [((ox + (x - cx) * u) * k, (oy + (y - cy) * u) * k)
                   for x, y in poly]
            pen.line(pts + pts[:2], fill=colour, width=round(width * k),
                     joint="curve")
    tile = tile.resize((tile.width // k, tile.height // k), Image.LANCZOS)
    im.paste(tile, (x0 - 4, 401 - tile.height // 2))


def understanding(i):
    t = i / FRAMES
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    head(im, d, "Understanding",
         "Once you see why a result is true, what does that let you discover?")
    pipeline(d, t, [("known result", "its proof is hard to follow"),
                    ("the key idea", "why the hardest step works"),
                    ("new question", "taken as far as it will go")])

    panel(d, [M, 346, W - M, 456])
    d.text((M + 20, 354),
           "the challenge\u2019s own picture: why a\u00b2 + b\u00b2 = c\u00b2, and what the same idea gives next",
           font=f(UI, 13), fill=DIM)
    lit = int(t * len(LINES)) % len(LINES)
    for k, ln in enumerate(LINES):
        d.text((M + 20, 381 + k * 23), ln, font=f(MONO, 16),
               fill=INK if k == lit else ROSE)
    figures(im, lit)

    stats(d, 470, [("15 min", "of video at most"),
                   ("10 pages", "of report at most"),
                   ("1 to 4", "people in a team"),
                   ("Lean 4", "formal proof, optional")])
    foot(d, "Understanding Challenge, Season 1")
    return im


def check_glyphs():
    """A missing glyph draws as a blank box, so every character the mono font
    is asked to draw is checked against it before any frame is rendered."""
    missing = set()
    for face, size, lines in ((MONO, 16, LINES),
                              (SEMI, 30, ["Understanding"]),
                              (UI, 19, ["Understanding Challenge, Season 1"])):
        font = f(face, size)
        for line in lines:
            for ch in line:
                if ch != " " and font.getmask(ch).getbbox() is None:
                    missing.add(ch)
    if missing:
        raise SystemExit("font lacks glyphs: "
                         + " ".join(f"{c!r} ({hex(ord(c))})" for c in sorted(missing)))


BUILDS = {"understanding.gif": understanding}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    check_glyphs()
    for name, fn in BUILDS.items():
        frames = [fn(i).convert("P", palette=Image.ADAPTIVE, colors=64) for i in range(FRAMES)]
        p = out / name
        frames[0].save(p, save_all=True, append_images=frames[1:], duration=MS, loop=0,
                       optimize=False, disposal=2)
        print(f"  {name}: {p.stat().st_size // 1024} KB, {FRAMES} frames")

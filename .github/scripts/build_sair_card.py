# ==============================================================================
# File: build_sair_card.py
# Description: Builds the repository card in the visual language of the SAIR
#   Foundation's own hero art for the Understanding Challenge: thin white line
#   work on flat burgundy, with three of four triangles sliding in a square until
#   a^2 + b^2 has become c^2. The card then draws what that picture leads to,
#   the same construction in a triangle and in a hexagon, because the theme of
#   the season is why a result is true and what comes next. Every coordinate
#   comes from src/picture, the modules the tests check, so the drawing cannot
#   disagree with the argument.
# Usage: python .github/scripts/build_sair_card.py .github/assets
# Tech Stack: Python 3.10+, Pillow, NumPy
# ==============================================================================

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from src.picture import slide, turns  # noqa: E402

W, H = 1200, 675
SS = 3
FRAMES, DURATION = 110, 60

GROUND = (0x34, 0x07, 0x24)     # sampled from the competition page
INK = (255, 255, 255)
ASSETS = os.path.join(HERE, "..", "assets")
UIB = "C:/Windows/Fonts/segoeuib.ttf"
SEMI = "C:/Windows/Fonts/seguisb.ttf"
UI = "C:/Windows/Fonts/segoeui.ttf"

A, B = 2, 3                     # the proportions the page uses

# -- layout -----------------------------------------------------------------

LOGO = (84, 48, 324, 100)
SQUARE = (84, 150, 414, 480)    # the rearrangement
TRI = (694, 128, 874, 300)      # the same picture in a triangle
HEX = (694, 340, 874, 512)      # and in a hexagon
SQ_CAP = (84, 500, 414, 545)
TRI_CAP = (904, 190, 1130, 238)
HEX_CAP = (904, 402, 1130, 450)
BRANCH = (440, 200, 670, 440)
FOOT = (300, 586, 900, 622)

BOXES = {"logo": LOGO, "square": SQUARE, "triangle": TRI, "hexagon": HEX,
         "square caption": SQ_CAP, "triangle caption": TRI_CAP,
         "hexagon caption": HEX_CAP, "branch": BRANCH, "foot": FOOT}


def assert_no_overlap():
    names = list(BOXES)
    bad = []
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            a, b = BOXES[p], BOXES[q]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 0 and oy > 0:
                bad.append(f"{p}/{q} by {ox:.0f}x{oy:.0f}")
    if bad:
        raise SystemExit("layout collision: " + "; ".join(bad))


OFFSET = [0.0, 0.0]


def f(path, size):
    return ImageFont.truetype(path, int(round(size * SS)))


def dim(amount):
    """White faded toward the ground, so a mark can recede without alpha."""
    amount = max(0.0, min(1.0, amount))
    return tuple(round(GROUND[i] + (INK[i] - GROUND[i]) * amount)
                 for i in range(3))


def ease(t):
    return t * t * (3 - 2 * t)


def span(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    return ease((t - a) / (b - a))


class Pen:
    def __init__(self, draw):
        self.d = draw

    def _p(self, pts):
        ox, oy = OFFSET
        return [((x + ox) * SS, (y + oy) * SS) for x, y in pts]

    def line(self, pts, colour, width):
        self.d.line(self._p(pts), fill=colour, width=int(round(width * SS)),
                    joint="curve")

    def loop(self, pts, colour, width):
        # Closed past its own first corner, so the joint there is drawn like
        # every other one instead of showing two square ends.
        self.line(list(pts) + [pts[0], pts[1]], colour, width)

    def along(self, pts, progress, colour, width):
        if progress <= 0:
            return
        segs = [(p, q, math.dist(p, q)) for p, q in zip(pts, pts[1:])]
        left = sum(s[2] for s in segs) * progress
        for p, q, length in segs:
            if left <= 0:
                return
            u = min(1.0, left / length)
            self.line([p, (p[0] + (q[0] - p[0]) * u,
                           p[1] + (q[1] - p[1]) * u)], colour, width)
            left -= length

    def dot(self, p, r, colour):
        (x, y), = self._p([p])
        self.d.ellipse([x - r * SS, y - r * SS, x + r * SS, y + r * SS],
                       fill=colour)

    def text(self, pos, s, font, colour, anchor="mm"):
        (x, y), = self._p([pos])
        self.d.text((x, y), s, font=font, fill=colour, anchor=anchor)


# -- the rearrangement ------------------------------------------------------

def to_square(p):
    unit = (SQUARE[2] - SQUARE[0]) / (A + B)
    return (SQUARE[0] + p[0] * unit, SQUARE[1] + p[1] * unit)


def centre_of(poly):
    return (sum(p[0] for p in poly) / len(poly),
            sum(p[1] for p in poly) / len(poly))


def rearrangement(pen, t):
    """Two triangles slide to their corners, then the third follows, in the
    order the competition page moves them."""
    back = 1 - span(t, 0.90, 0.99)
    first = span(t, 0.12, 0.25) * back
    second = span(t, 0.27, 0.40) * back
    part = {"top right": 0.0, "left": first, "lower": first, "centre": second}
    tri, move = slide.start(A, B), slide.slides(A, B)
    sq = slide.squares(A, B)

    pen.loop([to_square(p) for p in [(0, 0), (A + B, 0), (A + B, A + B),
                                     (0, A + B)]], dim(0.62), 2.2)
    for name, pts in tri.items():
        dx, dy = move[name]
        u = part[name]
        pen.loop([to_square((x + dx * u, y + dy * u)) for x, y in pts],
                 dim(0.62), 2.2)

    two = (1 - span(t, 0.07, 0.12)) + span(t, 0.985, 1.0)
    for key in ("a", "b"):
        if two > 0.01:
            pen.loop([to_square(p) for p in sq[key]], dim(0.62 + 0.38 * two), 3)
            pen.text(to_square(centre_of(sq[key])), key + "²",
                     f(UI, 40), dim(two))
    one = span(t, 0.41, 0.46) * (1 - span(t, 0.86, 0.90))
    if one > 0.01:
        pen.loop([to_square(p) for p in sq["c"]], dim(0.62 + 0.38 * one), 3.4)
        pen.text(to_square(centre_of(sq["c"])), "c²", f(UI, 46), dim(one))

    mid, cy = (SQ_CAP[0] + SQ_CAP[2]) / 2, (SQ_CAP[1] + SQ_CAP[3]) / 2
    font = f(SEMI, 29)
    left, rest = "a² + b²", " = c²"
    wl = pen.d.textlength(left, font=font) / SS
    wr = pen.d.textlength(rest, font=font) / SS
    x = mid - wl / 2 - wr / 2 * one
    pen.text((x, cy), left, font, INK, "lm")
    if one > 0.01:
        pen.text((x + wl, cy), rest, font, dim(one), "lm")


# -- what comes next --------------------------------------------------------

def euclid(p):
    """Lattice coordinates to the plane, with y turned to run down."""
    return (float(p[0]) + float(p[1]) / 2, -float(p[1]) * math.sqrt(3) / 2)


def placed(n, box):
    """The figure fitted into its box, outer polygon and inner polygon."""
    fig = turns.figure(n, A, B)
    outer = [euclid(p) for p in fig.outer]
    inner = [euclid(p) for p in fig.inner]
    xs, ys = [p[0] for p in outer], [p[1] for p in outer]
    k = min((box[2] - box[0]) / (max(xs) - min(xs)),
            (box[3] - box[1]) / (max(ys) - min(ys)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    mx, my = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return ([(mx + (x - cx) * k, my + (y - cy) * k) for x, y in outer],
            [(mx + (x - cx) * k, my + (y - cy) * k) for x, y in inner])


def consequence(pen, t, n, box, cap, label, t0):
    """The outline, then the marks, then the polygon they cut out."""
    gone = 1 - span(t, 0.88, 0.95)
    out = span(t, t0, t0 + 0.12)
    cut = span(t, t0 + 0.11, t0 + 0.25)
    said = span(t, t0 + 0.22, t0 + 0.29)
    outer, inner = placed(n, box)
    pen.loop(outer, dim(0.16), 2.2)
    if gone > 0.01:
        pen.along(outer + [outer[0]], out, dim(0.16 + 0.46 * gone), 2.2)
        pen.along(inner + [inner[0]], cut, dim(gone), 3.2)
        for i, p in enumerate(inner):
            on = span(out, (i + 0.2) / n, (i + 0.7) / n) * gone
            if on > 0.01:
                pen.dot(p, 4.6 * on, dim(gone))
        pen.text((cap[0], (cap[1] + cap[3]) / 2), label, f(SEMI, 25),
                 dim(said * gone), "lm")


def branch(pen, t):
    """One idea, two consequences."""
    gone = 1 - span(t, 0.88, 0.95)
    x0, y0, x1, y1 = BRANCH
    ym = (SQUARE[1] + SQUARE[3]) / 2
    ty, hy = (TRI[1] + TRI[3]) / 2, (HEX[1] + HEX[3]) / 2
    xm = (x0 + x1) / 2
    for yy, t0 in ((ty, 0.43), (hy, 0.47)):
        path = [(x0, ym), (xm, ym), (xm, yy), (x1 - 14, yy)]
        p = span(t, t0, t0 + 0.10)
        pen.along(path, p, dim(0.62 * gone), 2.2)
        if p > 0.985 and gone > 0.01:
            pen.line([(x1 - 24, yy - 9), (x1 - 10, yy), (x1 - 24, yy + 9)],
                     dim(0.62 * gone), 2.2)


FOOTER = "why it\u2019s true  \u00b7  what comes next"


def logo(im):
    art = Image.open(os.path.join(ASSETS, "sair-logo.png")).convert("RGBA")
    w = LOGO[2] - LOGO[0]
    h = art.height * (w / art.width)
    art = art.resize((round(w * SS), round(h * SS)), Image.LANCZOS)
    ox, oy = OFFSET
    im.paste(art, (round((LOGO[0] + ox) * SS), round((LOGO[1] + oy) * SS)), art)


def frame(i):
    t = i / FRAMES
    im = Image.new("RGB", (W * SS, H * SS), GROUND)
    pen = Pen(ImageDraw.Draw(im))
    logo(im)
    rearrangement(pen, t)
    branch(pen, t)
    consequence(pen, t, 3, TRI, TRI_CAP, "c² = a² + b² \u2212 ab", 0.50)
    consequence(pen, t, 6, HEX, HEX_CAP, "c² = a² + b² + ab", 0.55)
    pen.text((W / 2 - OFFSET[0], (FOOT[1] + FOOT[3]) / 2), FOOTER,
             f(UIB, 24), dim(0.60))
    return im.resize((W, H), Image.LANCZOS)


# The frame on which everything is drawn and nothing has started to leave.
FULL = round(0.85 * FRAMES)


def ink_box(im):
    import numpy as np
    a = np.asarray(im).astype(int)
    ink = np.abs(a - np.array(GROUND)).sum(axis=2) > 90
    cols, rows = np.where(ink.any(axis=0))[0], np.where(ink.any(axis=1))[0]
    return (int(cols.min()), int(rows.min()),
            int(W - 1 - cols.max()), int(H - 1 - rows.max()))


def check_layout(im):
    left, top, right, bottom = ink_box(im)
    print(f"  margins  left {left}  right {right}  top {top}  bottom {bottom}")
    if abs(left - right) > 4 or abs(top - bottom) > 4:
        raise SystemExit("card is not centred")
    if min(left, right, top, bottom) < 24:
        raise SystemExit("ink runs too close to an edge")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ASSETS
    os.makedirs(out, exist_ok=True)
    assert_no_overlap()
    slide.check(A, B)
    for n in (3, 4, 6):
        turns.check(n, A, B)
    left, top, right, bottom = ink_box(frame(FULL))
    OFFSET[0], OFFSET[1] = (right - left) / 2, (bottom - top) / 2
    frames = [frame(i) for i in range(FRAMES)]
    check_layout(frames[FULL])
    pal = frames[FULL].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    q = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
    # The finished picture is held long enough to be read.
    hold = [DURATION] * FRAMES
    hold[0] = 900
    hold[FULL] = 2200
    path = os.path.join(out, "understanding-sair.gif")
    q[0].save(path, save_all=True, append_images=q[1:], duration=hold,
              loop=0, optimize=True, disposal=1)
    print(f"  {os.path.basename(path)}: {os.path.getsize(path) // 1024} KB, "
          f"{FRAMES} frames, {sum(hold) / 1000:.1f} s, {W}x{H}")

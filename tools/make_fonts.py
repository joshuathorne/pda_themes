"""Generate the themes' typefaces into graphics/themefont/ and fontdefs.txt.

Run: python tools/make_fonts.py [FONT...]     (default: every face; named faces alone write their glyphs,
                                               and fontdefs.txt always holds every face)
Needs numpy and Pillow, and the sources below in FONTS (tools/fetch_fonts.py). All are SIL OFL 1.1
(credits.txt).

| Font     | Source                | For                                             |
| GRIMTEXT | Texturina SemiBold    | the device's text (skin role `face`)            |
| GRIMHTIC | Manufacturing Consent | headings, carved green, in Heretic (`headFace`) |
| GRIMHEXN | Manufacturing Consent | the same, carved red, in Hexen                  |
| SANTEXT  | Grenze SemiBold       | The Dark Sanctum's text                         |
| SANHEAD  | Jacquard 24           | The Dark Sanctum's headings: blackletter in pixels |
| CHATEXT  | Voltaire              | Charnel's text                                  |
| CHAHEAD  | LETTERS below         | Charnel's headings, drawn after the Glasgow School |
| CASTEXT, CASHEAD | BLOCK (blockface.py) | Castle: a pixel face drawn here after Wolfenstein's menus, flat; white text, yellow headings |
| CODTEXT  | VT323                 | Codec's text: Siren's codec green, in pixels    |
| CODHEAD  | VT323 at twice its grid, a pixel heavier | Codec's headings: the orange of its speaker names |
| PRATEXT  | Saira Medium, semi-expanded | PRAETOR's text                                |
| PRAHEAD  | Michroma              | PRAETOR's headings: wide, square capitals, white to steel |

Capitals alone are unreadable in blackletter, so a heading's A-Z are small letters, as in the
games' own FONTB. The text is 65 units tall, as the PDA's layouts expect
(docs/themes.md, Typeface).
"""
import os
import string
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from make_grimoire import FONTS, blur, light, noise, solid

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "graphics", "themefont")
DEFS = os.path.join(HERE, "..", "fontdefs.txt")

TALL = 65
HEAD_TALL = 82          # headings: small letters are half as tall as their line, so the line is taller
SS = 4
PT = 120

# FONTDEFS has no escape for a double quote or a brace.
PUNCT = {"+": "PL", "-": "MI", "!": "BG", "%": "PC", ".": "DT", ",": "CM", ":": "CL", "/": "SL", "'": "AP",
         "?": "QU", "(": "LP", ")": "RP", "[": "LB", "]": "RB", "<": "LT", ">": "GT", "=": "EQ", "*": "ST",
         "#": "HS", "_": "ZU", ";": "SC", "&": "AM", "@": "AT", "$": "DO", "|": "PI"}


def names(prefix):
    """char -> lump name, 8 characters or fewer; lump names ignore case."""
    out = {c: prefix + "U" + c for c in string.ascii_uppercase}
    out.update({c: prefix + "W" + c.upper() for c in string.ascii_lowercase})
    out.update({c: prefix + "N" + c for c in string.digits})
    out.update({c: prefix + v for c, v in PUNCT.items()})
    return out


def load(path, weight=None, size=None):
    f = ImageFont.truetype(os.path.join(FONTS, path), size or PT * SS)
    if weight:
        axes = f.get_variation_axes()
        def named(a):
            return a["name"] if isinstance(a["name"], bytes) else a["name"].encode()
        # Weight as asked, and the width when `weight` is (weight, width); else the width axis at its default,
        # so a face keeps its normal proportions.
        wght, wdth = weight if isinstance(weight, tuple) else (weight, None)
        f.set_variation_by_axes([wght if b"eight" in named(a) else
                                 (wdth or a["default"]) if b"idth" in named(a) else a["minimum"] + 6
                                 for a in axes])
    return f


def lining(path):
    """A copy of the font whose figures stand on the line: 0 in old-style figures reads as an o."""
    from fontTools.ttLib import TTFont

    f = TTFont(os.path.join(FONTS, path))
    order = set(f.getGlyphOrder())
    for table in f["cmap"].tables:
        for cp in range(0x30, 0x3A):
            g = table.cmap.get(cp)
            new = [g.split(".")[0] + e for e in (".lf", ".lnum", ".lining", ".ss01") if g and g.split(".")[0] + e in order]
            if new:
                table.cmap[cp] = new[0]
    out = os.path.join(FONTS, "lining_" + path)
    f.save(out)
    return os.path.basename(out)


def masks(font, chars, shape, gap, tall):
    """Glyphs as L images `tall` high on one baseline. `shape` maps a character to the one drawn."""
    pad = PT * SS
    raw = {}
    for c in chars:
        im = Image.new("L", (pad * 4, pad * 3), 0)
        ImageDraw.Draw(im).text((pad, pad * 2), shape(c), font=font, fill=255, anchor="ls")
        raw[c] = im

    # The band letters and figures span; taller brackets lose their tips.
    main = [raw[c].getbbox() for c in chars if c.isalnum()]
    top, bot = min(b[1] for b in main), max(b[3] for b in main)
    k = (tall - 2) / (bot - top)

    out = {}
    for c, im in raw.items():
        b = im.getbbox()
        adv = font.getlength(shape(c))
        x0, x1 = min(b[0], pad), max(b[2], pad + int(adv))
        g = im.crop((x0, top, x1, bot))
        w = max(2, int(round((x1 - x0) * k)))
        cell = Image.new("L", (w + gap, tall), 0)
        cell.paste(g.resize((w, tall - 2), Image.LANCZOS), (gap // 2, 1))
        out[c] = cell
    return out, int(round(font.getlength(" ") * k))


# The room round a letter for its edge.
EDGE = 4


# Jacquard 24 at one pixel of the design to one of the image, and the image's pixels to one of those.
JACQUARD_PX = 43
JACQUARD_K = 3

# Capitals that read as others in Jacquard, taken from Pirata One at this size.
PIRATA, PIRATA_PX = "AEOQUVXY", 36


def drawn(path, chars):
    """Glyphs of a face drawn in pixels, as masks with EDGE round them."""
    font = ImageFont.truetype(os.path.join(FONTS, path), JACQUARD_PX)
    other = ImageFont.truetype(os.path.join(FONTS, "PirataOne-Regular.ttf"), PIRATA_PX)
    base, raw = font, {}
    for c in chars:
        font = other if c in PIRATA else base
        im = Image.new("1", (120, 90), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((30, 60), c, font=font, fill=1, anchor="ls")
        raw[c] = im.convert("L")
    main = [raw[c].getbbox() for c in chars if c.isalnum()]
    top, bot = min(b[1] for b in main), max(b[3] for b in main)
    k = JACQUARD_K
    out = {}
    for c, im in raw.items():
        b = im.getbbox()
        x1 = max(b[2], 30 + int(round((other if c in PIRATA else base).getlength(c))))
        g = im.crop((min(b[0], 30), top, x1, bot))
        g = g.resize((g.width * k, g.height * k), Image.NEAREST)
        cell = Image.new("L", (g.width + EDGE * 2, g.height + EDGE * 2), 0)
        cell.paste(g, (EDGE, EDGE))
        out[c] = cell
    return out, int(base.getlength(" ") * k)


def ember(m):
    """A letter drawn off the fire: yellow at its head, blood at its foot, edged in black."""
    a = np.asarray(m).astype(float)
    h, w = a.shape
    y = np.clip((np.arange(h)[:, None] - h * 0.18) / (h * 0.56), 0, 1)
    hot, mid, low = np.array([255, 206, 104.0]), np.array([226, 88, 22.0]), np.array([150, 18, 8.0])
    rgb = np.where((y < 0.5)[..., None], hot + (mid - hot) * (y * 2)[..., None], mid + (low - mid) * (y * 2 - 1)[..., None])
    rgb = np.broadcast_to(rgb, (h, w, 3)) * (0.96 + noise(h, w, 8, 3) * 0.22)[..., None]
    # Each pixel of the letter is cut square, and lit on its head.
    lit = (a > 127) & (np.roll(a, JACQUARD_K, 0) < 128)
    rgb = np.where(lit[..., None], np.minimum(255, rgb * 1.25 + 24), rgb)
    edge = np.asarray(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(0.8))).astype(float)
    out = solid(np.broadcast_to(np.array([16, 3, 1.0]), (h, w, 3)), edge)
    out.alpha_composite(solid(rgb, a))
    return out


def pixel(path, chars, px, k, weight=None, thick=1, track=1):
    """Glyphs of a pixel font set on its own grid: each pixel `k` units square, strokes `thick` pixels
    heavier to the right, and `track` pixels after each letter. The face's textPixel is `k`."""
    font = load(path, weight, px)
    raw = {}
    x0, base = px, px * 2
    for c in chars:
        im = Image.new("1", (px * 5, px * 3), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((x0, base), c, font=font, fill=1, anchor="ls")
        a = np.asarray(im.convert("L")) > 0
        for _ in range(thick):
            a = a | np.roll(a, 1, axis=1)
        raw[c] = Image.fromarray((a * 255).astype(np.uint8))
    main = [raw[c].getbbox() for c in chars if c.isalnum() and raw[c].getbbox()]
    top, bot = min(b[1] for b in main), max(b[3] for b in main)
    out = {}
    for c, im in raw.items():
        b = im.getbbox() or (x0, top, x0, bot)
        x1 = max(b[2], x0 + int(round(font.getlength(c))) + thick) + track
        g = im.crop((min(b[0], x0), top, x1, bot))
        g = g.resize((g.width * k, g.height * k), Image.NEAREST)
        cell = Image.new("L", (g.width + EDGE * 2, g.height + EDGE * 2), 0)
        cell.paste(g, (EDGE, EDGE))
        out[c] = cell
    return out, int(round(font.getlength(" "))) * k + track * k


def blocked(chars, k):
    """Glyphs of BLOCK (blockface.py), each pixel `k` units square, with two rows of air above for the
    line's leading and one below. The face's textPixel is `k`."""
    import blockface
    rows_all = blockface.ROWS + 3
    out = {}
    for c in chars:
        top, rows = blockface.GLYPHS[c]
        w = len(rows[0]) + blockface.TRACK
        im = Image.new("L", (w, rows_all), 0)
        px = im.load()
        for y, r in enumerate(rows):
            for x, v in enumerate(r):
                if v == "#":
                    px[x, top + y + 2] = 255
        g = im.resize((w * k, rows_all * k), Image.NEAREST)
        cell = Image.new("L", (g.width + EDGE * 2, g.height + EDGE * 2), 0)
        cell.paste(g, (EDGE, EDGE))
        out[c] = cell
    return out, (blockface.SPACE + blockface.TRACK) * k


def flat(rgb):
    """A paint of one color, as a pixel font's letters are."""
    return lambda m: solid(np.broadcast_to(np.array(rgb, float), (m.height, m.width, 3)), np.asarray(m).astype(float))


def arc(cx, cy, rx, ry, a0, a1, n=20):
    """Points round an ellipse; degrees, 0 to the right and 90 down."""
    return [(cx + rx * np.cos(np.radians(a)), cy + ry * np.sin(np.radians(a))) for a in np.linspace(a0, a1, n)]


def letters():
    """Capitals and figures of Charnel's headings, as (width, strokes) on lines 0 to 10. Tall bowls over
    short legs, bars well below the middle, and an S that is all slope."""
    ell = lambda cx, cy, rx, ry: arc(cx, cy, rx, ry, -90, 270, 44)
    q = {
        "A": (6.3, [[(.7, 10), (.7, 4)] + arc(3.5, 4, 2.8, 3.4, 180, 270) + [(5.6, .6), (5.6, 10)], [(.7, 6.7), (5.6, 6.7)]]),
        "B": (6.4, [[(.7, .6), (.7, 9.4)], [(.7, .6), (2.4, .6)] + arc(2.4, 2.0, 1.8, 1.4, 270, 450) + [(.7, 3.4)],
                    [(.7, 3.4), (2.6, 3.4)] + arc(2.6, 6.4, 3.1, 3.0, 270, 450) + [(.7, 9.4)]]),
        "C": (6.3, [arc(4.3, 5, 3.6, 4.4, 298, 62, 34)]),
        "D": (7.0, [[(.7, .6), (.7, 9.4)], [(.7, .6), (2.2, .6)] + arc(2.2, 5, 4.1, 4.4, 270, 450, 30) + [(.7, 9.4)]]),
        "E": (5.5, [[(5, .6), (.7, .6), (.7, 9.4), (5, 9.4)], [(.7, 5.9), (4.2, 5.9)]]),
        "F": (5.2, [[(5, .6), (.7, .6), (.7, 10)], [(.7, 5.9), (4.2, 5.9)]]),
        "G": (7.0, [arc(4.3, 5, 3.6, 4.4, 298, 90, 30) + [(6.3, 9.4), (6.3, 5.9), (4.0, 5.9)]]),
        "H": (6.4, [[(.7, 0), (.7, 10)], [(5.7, 0), (5.7, 10)], [(.7, 6.7), (5.7, 6.7)]]),
        "I": (1.4, [[(.7, 0), (.7, 10)]]),
        "J": (4.4, [[(3.7, 0), (3.7, 7)] + arc(2.1, 7, 1.6, 2.4, 0, 115)]),
        "K": (6.2, [[(.7, 0), (.7, 10)], [(5.6, .2), (.9, 6.4)], [(2.5, 4.6), (5.8, 10)]]),
        "L": (5.1, [[(.7, 0), (.7, 9.4), (4.9, 9.4)]]),
        "M": (7.6, [[(.7, 10), (.7, .9), (3.8, 7.0), (6.9, .9), (6.9, 10)]]),
        "N": (6.4, [[(.7, 10), (.7, .9), (5.7, 7.6)], [(5.7, 0), (5.7, 10)]]),
        "O": (7.6, [ell(3.8, 5, 3.15, 4.4)]),
        "P": (6.0, [[(.7, 10), (.7, .6), (2.3, .6)] + arc(2.3, 3.7, 3.1, 3.1, 270, 450) + [(.7, 6.8)]]),
        "Q": (7.6, [ell(3.8, 5, 3.15, 4.4), [(4.0, 7.2), (7.3, 10.2)]]),
        "R": (6.1, [[(.7, 10), (.7, .6), (2.3, .6)] + arc(2.3, 3.7, 3.1, 3.1, 270, 450) + [(.7, 6.8)], [(2.9, 6.8), (5.7, 10)]]),
        "S": (5.6, [[(5.2, .6), (2.9, .6)] + arc(2.9, 2.2, 2.0, 1.6, 270, 145) + arc(3.1, 7.4, 2.0, 2.0, -38, 90) + [(.3, 9.4)]]),
        "T": (6.0, [[(.1, .6), (5.9, .6)], [(3, .6), (3, 10)]]),
        "U": (6.4, [[(.7, 0), (.7, 6)] + arc(3.2, 6, 2.5, 3.4, 180, 0) + [(5.7, 0)], [(5.7, 5), (5.7, 10)]]),
        "V": (6.4, [[(.5, 0), (3.2, 9.5), (5.9, 0)]]),
        "W": (8.8, [[(.5, 0), (2.5, 9.2), (4.4, 2.8), (6.3, 9.2), (8.3, 0)]]),
        "X": (6.2, [[(.5, 0), (5.7, 10)], [(5.7, 0), (.5, 10)]]),
        "Y": (6.2, [[(.7, 0), (.7, 3.2)] + arc(3.1, 3.2, 2.4, 2.8, 180, 0) + [(5.5, 0)], [(3.1, 6), (3.1, 10)]]),
        "Z": (5.8, [[(.4, .6), (5.1, .6), (.6, 9.4), (5.4, 9.4)]]),
        "0": (6.6, [ell(3.3, 5, 2.65, 4.4)]),
        "1": (3.4, [[(.4, 2.6), (2.6, .8), (2.6, 10)]]),
        "2": (5.8, [arc(2.9, 3.0, 2.2, 2.4, 190, 385) + [(.6, 9.4), (5.5, 9.4)]]),
        "3": (5.8, [[(.6, .6), (5.0, .6), (2.4, 4.2)] + arc(2.5, 6.8, 2.6, 2.6, 270, 485)]),
        "4": (6.0, [[(4.2, 10), (4.2, .9), (.6, 7.2), (5.9, 7.2)]]),
        "5": (5.7, [[(5.1, .6), (1.3, .6), (1.0, 4.5)] + arc(2.6, 6.8, 2.6, 2.6, 248, 490)]),
        "6": (6.2, [[(4.9, .5), (2.3, 2.8), (.75, 6.2)], ell(3.2, 6.8, 2.5, 2.6)]),
        "7": (5.4, [[(.3, .6), (5.0, .6), (2.2, 10)]]),
        "8": (6.2, [ell(3.1, 2.7, 1.9, 2.1), ell(3.1, 7.1, 2.5, 2.3)]),
        "9": (6.2, [ell(3.0, 3.2, 2.5, 2.6), [(5.45, 3.8), (3.9, 7.2), (1.3, 9.5)]]),
    }
    return q


PEN = 1.5              # of a letter's 10


def penned(chars, path, tall):
    """Glyphs of letters(), and the rest from a font."""
    q, k = letters(), tall / 12.6           # room over and under a letter
    SZ = 4
    f = ImageFont.truetype(os.path.join(FONTS, path), int(tall * SZ * 0.94))
    out = {}
    for c in chars:
        up = c.upper()
        if up in q:
            w, lines = q[up]
            im = Image.new("L", (int((w + 1.1) * k * SZ), tall * SZ), 0)
            d = ImageDraw.Draw(im)
            at = lambda p: ((p[0] + 0.55) * k * SZ, (p[1] + 1.3) * k * SZ)
            for ln in lines:
                pts = [at(p) for p in ln]
                d.line(pts, fill=255, width=int(PEN * k * SZ), joint="curve")
            # A letter stops square at its lines.
            d.rectangle([0, 0, im.width, 1.3 * k * SZ - 1], fill=0)
            d.rectangle([0, (11.3 + (0.5 if up == "Q" else 0)) * k * SZ, im.width, im.height], fill=0)
            g = im.resize((max(2, im.width // SZ), tall), Image.LANCZOS)
        else:
            w = int(f.getlength(c) + 10 * SZ)
            im = Image.new("L", (w, tall * SZ), 0)
            ImageDraw.Draw(im).text((5 * SZ, 11.3 * k * SZ), c, font=f, fill=255, anchor="ls")
            g = heavier(im.resize((max(2, w // SZ), tall), Image.LANCZOS))
        out[c] = g
    return out, int(3.2 * k)


def gore(m):
    """Red, darker towards its foot, with a lit edge and a black one."""
    a = np.asarray(m).astype(float)
    h, w = a.shape
    y = np.linspace(0, 1, h)[:, None]
    li, _ = light(blur(a, 1.6) / 255 * 6 + noise(h, w, 4, 2) * 0.25, 1.0, 0.5)
    worn = 0.94 + noise(h, w, 7, 3) * 0.2
    rgb = (np.array([236, 22, 16.0])[None, None] * (1.08 - 0.52 * y)[..., None] * np.clip(li * worn, 0.35, 1.25)[..., None])
    rgb += np.array([255, 120, 96.0])[None, None] * (np.clip(li - 1.06, 0, 1) * 0.8)[..., None]
    return solid(rgb, a)


def dash(c):
    """A hyphen is lost at the size of a hint."""
    return "\u2013" if c == "-" else c


def text_glyph(m):
    """White, dimming towards the foot: CR_ colors follow the luminance, so gold and silver both
    take a leaf's sheen."""
    a = np.asarray(m).astype(float)
    y = np.linspace(0, 1, a.shape[0])[:, None]
    lum = 238 - 60 * np.clip((y - 0.25) / 0.75, 0, 1) ** 1.3
    return solid(np.repeat(np.broadcast_to(lum, a.shape)[..., None], 3, 2), a)


def steel_glyph(m):
    """White at the head to steel at the foot, a little cool, as headings stand at rest."""
    a = np.asarray(m).astype(float)
    y = np.linspace(0, 1, a.shape[0])[:, None]
    lum = 248 - 70 * np.clip((y - 0.30) / 0.70, 0, 1) ** 1.2
    rgb = np.broadcast_to(lum, a.shape)[..., None] * np.array([0.95, 0.98, 1.0])
    return solid(rgb, a)


def heavier(m):
    """The letter with its thin strokes thickened."""
    return m.resize((m.width * 3, m.height * 3), Image.BICUBIC).filter(ImageFilter.MaxFilter(3)).resize(
        m.size, Image.LANCZOS)


def carved(m, base, hi):
    """A letter cut in relief: beveled, lit from the upper left, with a dark lip."""
    m = heavier(m)
    a = np.asarray(m).astype(float)
    h, w = a.shape
    hgt = blur(a, 2.2) / 255 * 8 + noise(h, w, 4, 3) * 0.5
    li, sp = light(hgt, 1.0, 0.40)
    grain = 0.96 + noise(h, w, 6, 3) * 0.26
    rgb = np.array(base, float)[None, None] * (li * grain)[..., None]
    rgb += np.array(hi, float)[None, None] * (np.clip(li - 0.95, 0, 1) * 0.9 + sp * 0.5)[..., None]
    out = solid(rgb, a)

    lip = m.filter(ImageFilter.GaussianBlur(1.4)).point(lambda v: min(255, int(v * 1.5)))
    under = Image.new("RGBA", m.size, (6, 8, 5, 0))
    under.putalpha(lip)
    under.alpha_composite(out)
    return under


def pad(m, l, t, r, b):
    out = Image.new("L", (m.width + l + r, m.height + t + b), 0)
    out.paste(m, (l, t))
    return out


FACES = [
    ("GRIMTEXT", "GRT", "Texturina.ttf", 680, dash, text_glyph, 2, TALL),
    ("GRIMHTIC", "GRH", "ManufacturingConsent-Regular.ttf", None, str.lower,
     lambda m: carved(m, (58, 112, 46), (96, 150, 70)), 4, HEAD_TALL),
    ("GRIMHEXN", "GRX", "ManufacturingConsent-Regular.ttf", None, str.lower,
     lambda m: carved(m, (150, 26, 20), (190, 70, 50)), 4, HEAD_TALL),
    ("SANTEXT", "SNT", "Grenze.ttf", 620, dash, text_glyph, 2, TALL),
    ("SANHEAD", "SNH", "Jacquard24-Regular.ttf", None, "drawn", ember, EDGE * 2, None),
    ("CHATEXT", "BLT", "Voltaire-Regular.ttf", None, dash, lambda m: text_glyph(heavier(m)), 3, TALL),
    ("CHAHEAD", "BLH", "Voltaire-Regular.ttf", None, "pen", gore, 0, HEAD_TALL),
    ("CASTEXT", "XCT", None, None, "block", flat((236, 236, 236)), EDGE * 2, 3),
    ("CASHEAD", "XCH", None, None, "block", flat((249, 233, 0)), EDGE * 2, 3),
    ("CODTEXT", "XST", "VT323-Regular.ttf", None, "pixel", flat((236, 236, 236)), EDGE * 2, (20, 3, 0)),
    ("CODHEAD", "XSH", "VT323-Regular.ttf", None, "pixel", flat((232, 150, 52)), EDGE * 2, (40, 2, 1)),
    ("PRATEXT", "PRT", "Saira.ttf", (500, 112), dash, text_glyph, 2, TALL),
    ("PRAHEAD", "PRH", "Michroma-Regular.ttf", None, dash, steel_glyph, 2, TALL),
]

# Glyph sets reshaped before they are painted.
RESHAPE = {}

# Kerning of the faces whose paint pads a glyph for its edge or drop: the pad overlaps the next letter.
KERN = {}

# Space widths that outlast their kerning: the engine kerns either side of a space as well.
SPACE = {}


def main():
    only = set(a.upper() for a in sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if not only:
            os.remove(os.path.join(OUT, f))

    block = ["// Generated by tools/make_fonts.py."]

    for font_name, prefix, path, weight, shape, paint, gap, tall in FACES:
        chars = names(prefix)
        if shape == "pen":
            glyphs, space = penned(chars, path, tall)
        elif shape == "pixel":
            glyphs, space = pixel(path, chars, *tall[:2], weight=weight, thick=tall[2] if len(tall) > 2 else 1)
        elif shape == "block":
            glyphs, space = blocked(chars, tall)
        elif shape == "drawn":
            glyphs, space = drawn(path, chars)
            space += gap
        else:
            font = load(lining(path) if weight else path, weight)
            glyphs, space = masks(font, chars, shape, gap, tall)

        if font_name in RESHAPE:
            glyphs = RESHAPE[font_name](glyphs)
        for c, m in glyphs.items():
            im = paint(m)
            if not only or font_name in only:
                im.save(os.path.join(OUT, chars[c] + ".png"), optimize=True)

        block += ["", font_name, "{"]
        block += ["\t%s %s" % (c, chars[c]) for c in sorted(chars)]
        block += ["\tSPACEWIDTH %d" % SPACE.get(font_name, max(space, 14)),"\tKERNING %d" % -KERN.get(font_name, gap if gap > 2 else 0),
                  "\tMinLuminosity 0", "\tMaxLuminosity 255", "}"]
        print(font_name, len(chars), "glyphs, space", space)

    with open(DEFS, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(block) + "\n")


if __name__ == "__main__":
    sys.exit(main())

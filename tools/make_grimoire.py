"""Generate the Grimoire's images into graphics/grimoire/.

Run: python tools/make_grimoire.py [name...]     (default: every image)
Needs numpy and Pillow, and Noto Sans Symbols in FONTS (tools/fetch_fonts.py).

WHEEL repeats the PDA's wheel geometry (pda_classes/widgets/wheel.txt), BAR its bar's (bar.txt), and RAIL its
rail's (tabs.txt).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "graphics", "grimoire")
FONTS = os.environ.get("PDA_THEMES_FONTS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))

# The wheel, design units: its center, and the radii its rings meet at.
WHEEL = dict(cx=-170, rim=580, ring=566, stone=498, field=222, glass=178, strip=410)

SS = 2              # supersample of drawn shapes

SILVER = np.array([168, 172, 176.0])
IRON = np.array([96, 96, 100.0])
GOLD = np.array([196, 148, 62.0])
STONE = np.array([86, 84, 82.0])
LEATHER = np.array([19, 18, 19.0])

rng = np.random.default_rng(1994)


# Fields

def blur(a, r):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.float32), "F")
    # GaussianBlur has no F mode: two 8-bit planes keep 16 bits of depth.
    lo = np.asarray(im)
    hi = np.floor(lo)
    fr = (lo - hi) * 255
    g = ImageFilter.GaussianBlur(r)
    h = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(g)).astype(float)
    f = np.asarray(Image.fromarray(fr.astype(np.uint8)).filter(g)).astype(float)
    return h + f / 255


def noise(h, w, cell, octaves=4, gain=0.55):
    """Value noise in -1..1."""
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        gh, gw = max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)
        g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
        a = np.asarray(g.resize((w, h), Image.BICUBIC)).astype(float) / 127.5 - 1
        out += a * amp
        tot += amp
        amp *= gain
        cell = max(1.5, cell / 2)
    return out / tot


def pebble(h, w, cell):
    """Leather grain: cell distances, 0 in the creases to 1 on the pebbles."""
    gh, gw = int(h / cell) + 3, int(w / cell) + 3
    jy, jx = rng.random((gh, gw)), rng.random((gh, gw))
    yy, xx = np.mgrid[0:h, 0:w] / cell
    iy, ix = yy.astype(int) + 1, xx.astype(int) + 1
    d1 = np.full((h, w), 9.0)
    d2 = np.full((h, w), 9.0)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cy, cx = np.clip(iy + oy, 0, gh - 1), np.clip(ix + ox, 0, gw - 1)
            d = np.hypot(cy - 1 + jy[cy, cx] - yy, cx - 1 + jx[cy, cx] - xx)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            d1 = np.where(near, d, d1)
    return np.clip((d2 - d1) * 2.2, 0, 1)


def light(height, depth=1.0, ambient=0.42):
    """Lambert shading of a height field lit from the upper left; and a specular term."""
    gy, gx = np.gradient(height * depth)
    n = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx / n, -gy / n, 1 / n
    lx, ly, lz = -0.48, -0.62, 0.62
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    # Half vector towards the viewer.
    hx, hy, hz = lx, ly, lz + 1
    hl = math.sqrt(hx * hx + hy * hy + hz * hz)
    spec = np.clip((nx * hx + ny * hy + nz * hz) / hl, 0, 1) ** 24
    return ambient + (1 - ambient) * diff / lz, spec


def solid(rgb, alpha):
    a = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)])
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def metal(mask, base, bevel=3.0, depth=1.0, grain=0.10, spec=90):
    """A shape (L image) as embossed metal."""
    m = np.asarray(mask).astype(float)
    hgt = blur(m, bevel) / 255 * bevel * 2.4 + noise(*m.shape, 5, 3) * 0.25
    d, s = light(hgt, depth)
    g = 1 + noise(*m.shape, 26, 4) * grain
    rgb = base[None, None, :] * (d * g)[..., None] + (s * spec)[..., None]
    return solid(rgb, m)


def shadow(im, off, r, strength=0.8):
    a = im.getchannel("A")
    sh = Image.new("L", im.size, 0)
    sh.paste(a, off)
    sh = sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * strength))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.putalpha(sh)
    out.alpha_composite(im)
    return out


def save(im, name, colors=0):
    os.makedirs(OUT, exist_ok=True)
    if colors:
        im = im.convert("RGB").quantize(colors, dither=Image.FLOYDSTEINBERG)
    p = os.path.join(OUT, name + ".png")
    im.save(p, optimize=True)
    print("%-14s %4dx%-4d %7d bytes" % (name, im.width, im.height, os.path.getsize(p)))


def canvas(w, h):
    im = Image.new("L", (w * SS, h * SS), 0)
    return im, ImageDraw.Draw(im)


def down(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def stroke(d, pts, t):
    pts = [(x * SS, y * SS) for x, y in pts]
    d.line(pts, fill=255, width=max(1, int(t * SS)), joint="curve")
    r = t * SS / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)


def ring(d, cx, cy, r, t):
    R = r * SS
    d.ellipse([cx * SS - R, cy * SS - R, cx * SS + R, cy * SS + R], outline=255,
              width=max(1, int(t * SS)))


def disc(d, cx, cy, r, v=255):
    R = r * SS
    d.ellipse([cx * SS - R, cy * SS - R, cx * SS + R, cy * SS + R], fill=v)


def spiral(cx, cy, r0, r1, a0, turns, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0) + t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


# Images

def ground():
    """The book's cover: black leather, blind-tooled frame lines, darker at the edges."""
    w, h = 1280, 720
    g = pebble(h, w, 5.2)
    hgt = g * 1.1 + noise(h, w, 60, 4) * 2.0

    # Tooling: two pressed lines and a row of pressed lozenges between them.
    tool = np.zeros((h, w))
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(float)
    for at, t in ((13.5, 1.6), (27.5, 1.6)):
        tool += np.clip(1 - abs(edge - at) / t, 0, 1)
    along = np.where((edge == np.minimum(xx, w - 1 - xx)), yy - h / 2, xx - w / 2)
    loz = abs(edge - 20.5) + abs((along + 9) % 18 - 9) * 0.8
    tool += np.clip(1 - abs(loz - 3.6) / 1.3, 0, 1) * 0.8
    tool = np.clip(tool, 0, 1)
    tool = blur(tool * 255, 0.6) / 255
    hgt -= tool * 4.5

    d, s = light(hgt, 1.0, 0.5)
    r = np.hypot((xx - w * 0.56) / (w * 0.62), (yy - h * 0.48) / (h * 0.72))
    vig = np.clip(1.12 - 0.62 * r ** 2, 0.34, 1.1)
    tone = LEATHER * np.array([1.12, 1.0, 0.92])
    rgb = tone[None, None, :] * (d * vig)[..., None] + (s * 5 * vig)[..., None]
    # The pressed lines keep a trace of old gilding.
    rgb += (GOLD * 0.16)[None, None, :] * tool[..., None]
    save(solid(rgb, np.full((h, w), 255)), "ground", 64)


def corner():
    """Silver filigree corner-piece, top left; the frame flips it for the other three."""
    n = 112             # drawn at; saved at three quarters of it
    im, d = canvas(n, n)
    S = SS

    # A plate whose long side is cusped: the corner of a book's furniture.
    plate = Image.new("L", im.size, 0)
    p = ImageDraw.Draw(plate)
    p.polygon([(0, 0), (n * S, 0), (n * S, 5 * S), (0, n * S)], fill=255)
    p.polygon([(0, 0), (n * S, 0), (0, n * S), (5 * S, n * S)], fill=255)
    cut = ImageDraw.Draw(plate)
    for cx, cy, r in ((70, 70, 34), (103, 37, 25), (37, 103, 25)):
        cut.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=0)

    # Raised work on it.
    stroke(d, [(5, 108), (5, 5), (108, 5)], 3.2)
    stroke(d, spiral(27, 27, 17, 3, 225, 1.6), 2.6)
    stroke(d, spiral(62, 17, 10, 2, 180, 1.4), 2.2)
    stroke(d, [(y, x) for x, y in spiral(62, 17, 10, 2, 180, 1.4)], 2.2)
    stroke(d, [(39, 39), (46, 46)], 2.2)
    disc(d, 49, 49, 4.2)
    for x in (82, 93, 101):
        disc(d, x, 12, 2.4 - (x - 82) * 0.04)
        disc(d, 12, x, 2.4 - (x - 82) * 0.04)
    stroke(d, [(x, 70 - math.sqrt(max(0, 37 ** 2 - (x - 70) ** 2))) for x in np.linspace(47, 70, 20)], 1.6)
    stroke(d, [(70 - math.sqrt(max(0, 37 ** 2 - (y - 70) ** 2)), y) for y in np.linspace(47, 70, 20)], 1.6)

    pl = np.asarray(down(plate, n, n)).astype(float)
    raised = np.asarray(down(im, n, n)).astype(float)
    raised = np.minimum(raised, pl)
    hgt = blur(pl, 2.0) / 255 * 4 + blur(raised, 0.9) / 255 * 3.2 + noise(n, n, 4, 3) * 0.25
    li, sp = light(hgt, 1.0, 0.36)
    tarnish = np.clip(0.62 + noise(n, n, 22, 3) * 0.35 + blur(raised, 0.7) / 255 * 0.55, 0.3, 1.2)
    rgb = SILVER[None, None, :] * (li * tarnish * 0.52)[..., None] + (sp * 46)[..., None]
    save(shadow(solid(rgb, pl), (2, 3), 3).resize((84, 84), Image.LANCZOS), "corner")


def polar(w, h, cx, cy):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    return np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))


def band(r, a, b, soft=0.8):
    """1 inside radii a..b."""
    return np.clip((r - a) / soft + 0.5, 0, 1) * np.clip((b - r) / soft + 0.5, 0, 1)


def wheel():
    """What stands still: the stone ring, the labels' field, and the shadow it throws."""
    W = WHEEL
    # Taller than a 16:9 screen: a taller screen shows all of it.
    w, h = W["strip"] + 24, W["rim"] * 2 + 48
    r, th = polar(w, h, W["cx"], h / 2)

    # Stone blocks between the field and the rim, jointed every 7.5 degrees.
    joint = abs((th + 3.75) % 7.5 - 3.75) * math.pi / 180 * r
    block = np.floor((th + 3.75) / 7.5)
    tone = 0.86 + 0.22 * np.sin(block * 12.9898) % 0.24
    st = noise(h, w, 34, 5, 0.62)
    chip = noise(h, w, 9, 3)
    sh = (st * 5 + chip * 1.6) + np.clip(joint / 3.2, 0, 1) * 3.4
    sh += np.clip((r - W["stone"]) / 5, 0, 1) * 4 - np.clip((r - W["ring"] + 5) / 5, 0, 1) * 4
    li, sp = light(sh, 0.62, 0.34)
    stone = STONE[None, None, :] * (li * tone * (0.82 + st * 0.22))[..., None]
    stone *= np.clip(0.35 + joint / 2.4, 0, 1)[..., None]

    # The field the labels lie on: dark, lit a little towards the pointer.
    lit = np.clip(1 - abs(th) / 62, 0, 1) ** 1.6
    fg = 9 + 7 * lit + noise(h, w, 3, 2) * 1.2
    field = np.dstack([fg * 1.06, fg * 0.98, fg * 0.94])
    for at in (W["stone"] - 5, W["field"] + 5):
        k = np.clip(1 - abs(r - at) / 1.1, 0, 1) * (0.35 + 0.5 * lit)
        field += GOLD[None, None, :] * k[..., None]
    # Shadow of the stone's lip on the field.
    field *= np.clip((W["stone"] - r) / 16, 0.25, 1)[..., None]

    rim = np.sin(np.clip((r - W["ring"]) / (W["rim"] - W["ring"]), 0, 1) * math.pi) * 7
    ri, rs = light(rim + noise(h, w, 3, 2) * 0.3, 1.0, 0.3)
    iron = IRON[None, None, :] * ri[..., None] + (rs * 70)[..., None]

    rgb = np.zeros((h, w, 3))
    inner = band(r, 0, W["field"])
    rgb = rgb * (1 - band(r, W["field"], W["stone"])[..., None]) + field * band(r, W["field"], W["stone"])[..., None]
    for tex, a, b in ((stone, W["stone"], W["ring"]), (iron, W["ring"], W["rim"])):
        k = band(r, a, b)[..., None]
        rgb = rgb * (1 - k) + tex * k

    # A thin dark seat for the turning glass.
    rgb *= (1 - 0.0 * inner)[..., None]
    alpha = np.clip(W["rim"] - r + 0.5, 0, 1) * 255
    cast = np.clip(1 - (r - W["rim"]) / 22, 0, 1) ** 1.6 * 190
    a = np.maximum(alpha, cast * (alpha < 255))
    rgb *= (alpha / 255)[..., None]
    # Ends of the arc fall into shadow.
    rgb *= np.clip(1.22 - (abs(th) / 70) ** 3, 0.25, 1)[..., None]
    save(solid(rgb, a), "wheel")


def glass():
    """What turns inside it: a leaded red band carrying the planets and the zodiac."""
    W = WHEEL
    R = W["field"] + 2
    n = R * 2
    r, th = polar(n, n, R, R)

    seg = 360 / 24
    k = np.floor((th + 180) / seg)
    bright = 0.55 + 0.45 * ((np.sin(k * 78.233) * 43758.5453) % 1)
    mott = noise(n, n, 18, 4)
    base = np.dstack([116 * bright + mott * 26, 14 * bright + mott * 6, 10 * bright + mott * 4])
    base *= (0.8 + 0.5 * np.clip((r - W["glass"]) / (W["field"] - W["glass"]), 0, 1))[..., None]

    lead = np.clip(abs((th + 180 + seg / 2) % seg - seg / 2) * math.pi / 180 * r / 1.6, 0, 1)
    lead *= np.clip(abs(r - W["glass"] - 2) / 2, 0, 1) * np.clip(abs(W["field"] - 2 - r) / 2, 0, 1)
    base *= lead[..., None]
    hub = band(r, 0, W["glass"])
    dark = np.full((n, n, 3), 7.0) + noise(n, n, 8, 3)[..., None] * 3
    base = base * (1 - hub[..., None]) + dark * hub[..., None]
    for at in (W["glass"] + 1, W["field"] - 1):
        kk = np.clip(1 - abs(r - at) / 1.4, 0, 1)[..., None]
        base = base * (1 - kk) + GOLD[None, None, :] * 0.9 * kk
    im = solid(base, np.clip(W["field"] + 0.5 - r, 0, 1) * 255)

    f = ImageFont.truetype(os.path.join(FONTS, "NotoSansSymbols.ttf"), 30 * 2)
    signs = "♄♈♃♉♂♊☊♋♀♌☿♍☽♎♆♏♅♐♇♑☊♒☋♓"
    mid = (W["glass"] + W["field"]) / 2
    for i, c in enumerate(signs[:24]):
        g = Image.new("L", (96, 96), 0)
        ImageDraw.Draw(g).text((48, 48), c, font=f, fill=255, anchor="mm")
        ang = (i + 0.5) * seg
        g = g.rotate(-ang - 90, Image.BICUBIC).resize((40, 40), Image.LANCZOS)
        x = R + mid * math.cos(math.radians(ang)) - 20
        y = R + mid * math.sin(math.radians(ang)) - 20
        for dx, dy, col in ((1.4, 1.4, (20, 2, 0)), (0, 0, (236, 190, 96))):
            im.paste(Image.new("RGBA", (40, 40), col + (255,)), (int(x + dx), int(y + dy)), g)
    save(im, "glass", 0)


def rim():
    """What turns around it: the iron rim's degree marks, gold let into the metal."""
    R = WHEEL["rim"]
    n = R * 2
    im, d = canvas(n, n)
    for i in range(180):
        a = math.radians(i * 2)
        long = i % 15 == 0
        r0, r1 = (R - 13, R - 2) if long else (R - 9, R - 4)
        stroke(d, [(R + r0 * math.cos(a), R + r0 * math.sin(a)),
                   (R + r1 * math.cos(a), R + r1 * math.sin(a))], 2.4 if long else 1.2)
    m = np.asarray(down(im, n, n)).astype(float)
    rgb = np.broadcast_to(GOLD * 1.1, m.shape + (3,))
    save(solid(rgb, m * 0.9), "rim")


def socket():
    """The seat of a destination's icon in the stone, and the lit one."""
    n = 64
    r, _ = polar(n, n, 32, 32)
    for name, glow in (("socket", 0), ("socket_on", 1)):
        hgt = np.sin(np.clip((r - 23) / 6, 0, 1) * math.pi) * 5
        li, sp = light(hgt, 1.0, 0.3)
        metal_c = (GOLD if glow else IRON * 1.1)
        rgb = metal_c[None, None, :] * li[..., None] + (sp * (110 if glow else 60))[..., None]
        bowl = np.clip(1 - r / 24, 0, 1)
        inside = np.dstack([14 + bowl * 4, 12 + bowl * 4, 12 + bowl * 4])
        if glow:
            inside = np.dstack([70 + bowl * 120, 10 + bowl * 26, 6 + bowl * 8])
        k = band(r, 0, 23.5)[..., None]
        rgb = rgb * (1 - k) + inside * k
        a = np.clip(29.5 - r, 0, 1) * 255
        save(shadow(solid(rgb, a), (1, 2), 2), name)


def arrow():
    """The wheel's pointer, after the games' own menu cursor: a silver arrow set with a red gem."""
    w, h = 84, 44
    im, d = canvas(w, h)
    c = 22
    d.polygon([(x * SS, y * SS) for x, y in
               [(6, c - 6), (44, c - 6), (44, c - 17), (80, c), (44, c + 17), (44, c + 6), (6, c + 6),
                (11, c)]], fill=255)
    m = down(im, w, h)
    out = metal(m, SILVER * 0.95, 2.0, 1.1, 0.16, 120)

    g, gd = canvas(w, h)
    gd.polygon([(x * SS, y * SS) for x, y in [(44, c), (52, c - 8), (66, c), (52, c + 8)]], fill=255)
    gm = np.asarray(down(g, w, h)).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    face = np.clip(1.25 - ((xx - 50) * 0.03 + (yy - c) * 0.07), 0.35, 1.8)
    gem = np.dstack([206 * face, 26 * face ** 2, 18 * face ** 2])
    spark = np.exp(-(((xx - 52) / 2.6) ** 2 + ((yy - c + 3) / 1.6) ** 2)) * 170
    gim = solid(gem + spark[..., None], gm)
    seat = Image.fromarray(np.clip(blur(gm, 1.6) * 1.6, 0, 255).astype(np.uint8))
    out.paste(Image.new("RGBA", (w, h), (18, 8, 8, 255)), (0, 0), ImageChops.multiply(seat, m))
    out.alpha_composite(gim)
    save(shadow(out, (2, 3), 2), "arrow")


def chain():
    """One repeat of the life chain, and the gem that runs along it."""
    w, h = 44, 14
    im, d = canvas(w * 3, h)
    for k in range(-1, 7):
        x = k * 22 + 11
        if k % 2 == 0:
            d.rounded_rectangle([(x - 14) * SS, 2 * SS, (x + 14) * SS, 12 * SS], 5 * SS, outline=255,
                                width=int(3.2 * SS))
        else:
            d.rounded_rectangle([(x - 13) * SS, 5 * SS, (x + 13) * SS, 9 * SS], 2 * SS, fill=255)
    tile = metal(down(im, w * 3, h), np.array([98, 98, 104.0]), 1.0, 1.1, 0.08, 70).crop((w, 0, w * 2, h))
    save(tile, "chain")

    w, h = 50, 22
    im, d = canvas(w, h)
    d.rounded_rectangle([1 * SS, 1 * SS, (w - 3) * SS, (h - 3) * SS], 9 * SS, fill=255)
    out = metal(down(im, w, h), GOLD, 1.6, 1.1, 0.1, 100)
    im, d = canvas(w, h)
    d.rounded_rectangle([6 * SS, 5 * SS, (w - 8) * SS, (h - 7) * SS], 5 * SS, fill=255)
    gm = np.asarray(down(im, w, h)).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    f = np.clip(1.3 - (yy - 5) / 13, 0.4, 1.4)
    gem = np.dstack([214 * f, 30 * f ** 2, 20 * f ** 2])
    spark = np.exp(-(((xx - 17) / 6) ** 2 + ((yy - 7) / 1.4) ** 2)) * 150
    out.alpha_composite(solid(gem + spark[..., None], gm))
    save(shadow(out, (1, 2), 2), "gem")


def panel():
    """Nine-slice panel border: two ruled lines, and a gilt stud on each corner. Text starts six
    units inside a panel, so everything stays outside that."""
    n, at = 64, 16
    line, d = canvas(n, n)
    i = 3
    d.rectangle([i * SS, i * SS, (n - i) * SS - 1, (n - i) * SS - 1], outline=255, width=int(1.5 * SS))
    fine, e = canvas(n, n)
    e.rectangle([6 * SS, 6 * SS, (n - 6) * SS - 1, (n - 6) * SS - 1], outline=255, width=SS)
    stud, s = canvas(n, n)
    for cx in (i + 1, n - i - 1):
        for cy in (i + 1, n - i - 1):
            r = 6
            for g in (d, e):
                g.polygon([(x * SS, y * SS) for x, y in ((cx - r - 1, cy), (cx, cy - r - 1), (cx + r + 1, cy),
                                                         (cx, cy + r + 1))], fill=0)
            s.polygon([(x * SS, y * SS) for x, y in ((cx - r, cy), (cx, cy - r), (cx + r, cy), (cx, cy + r))],
                      fill=255)
    outer = np.asarray(down(line, n, n)).astype(float)
    fine = np.asarray(down(fine, n, n)).astype(float)
    st = down(stud, n, n)

    a = np.maximum(outer * 0.55, fine * 0.2)
    rgb = np.where((outer >= fine)[..., None], SILVER[None, None, :], GOLD[None, None, :])
    im = solid(rgb, a)
    im.alpha_composite(metal(st, GOLD * 1.05, 1.0, 1.2, 0.05, 80))

    # Edge cells stretch: every column between the insets must match (docs/themes.md, Nine-slice art).
    px = np.asarray(im).astype(int)
    mid = px[:, at:n - at]
    assert abs(mid - mid[:, :1]).max() <= 2, "top and bottom edges vary"
    mid = px[at:n - at]
    assert abs(mid - mid[:1]).max() <= 2, "left and right edges vary"
    save(im, "panel9")
    print("   panelArt=graphics/grimoire/panel9.png,%d,%d,%d,%d" % ((at,) * 4))


def seal():
    """The circle pressed into the page behind the destination, after Solomon's pentacles: names
    written round inside a double circle, a seven-pointed star, planets at its points."""
    n = 720
    c = n / 2
    im, d = canvas(n, n)
    for r, t in ((352, 3), (344, 1), (300, 1), (294, 2.4), (150, 2), (142, 1)):
        ring(d, c, c, r, t)
    for k in (2, 3):
        pts = [(c + 294 * math.sin(i * k * 2 * math.pi / 7), c - 294 * math.cos(i * k * 2 * math.pi / 7))
               for i in range(8)]
        stroke(d, pts, 1.6)
    m = down(im, n, n)

    f = ImageFont.truetype(os.path.join(FONTS, "ManufacturingConsent-Regular.ttf"), 40 * 2)
    text = "d'sparil + korax + eidolon + parthoris + cronos + thyrion + "
    total = sum(f.getlength(x) for x in text) / 2
    R = 322
    scale = 2 * math.pi * R / total
    at = 0.0
    for ch in text:
        adv = f.getlength(ch) / 2 * scale
        ang = math.degrees((at + adv / 2) / R)
        g = Image.new("L", (120, 120), 0)
        ImageDraw.Draw(g).text((60, 60), ch, font=f, fill=255, anchor="ms")
        g = g.transform((120, 120), Image.AFFINE, (1, 0, 0, 0, 1, -18)).rotate(-ang, Image.BICUBIC)
        g = g.resize((60, 60), Image.LANCZOS)
        x = c + R * math.sin(math.radians(ang)) - 30
        y = c - R * math.cos(math.radians(ang)) - 30
        m.paste(255, (int(x), int(y)), g)
        at += adv

    f = ImageFont.truetype(os.path.join(FONTS, "NotoSansSymbols.ttf"), 46)
    dd = ImageDraw.Draw(m)
    for i, ch in enumerate("♄♃♂☉♀☿☽"):
        a = i * 2 * math.pi / 7
        dd.ellipse([c + 222 * math.sin(a) - 30, c - 222 * math.cos(a) - 30,
                    c + 222 * math.sin(a) + 30, c - 222 * math.cos(a) + 30], fill=0, outline=255, width=2)
        sx, sy = c + 222 * math.sin(a), c - 222 * math.cos(a)
        if ch == "☉":
            # Not in the font.
            dd.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], outline=255, width=3)
            dd.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=255)
        else:
            dd.text((sx, sy), ch, font=f, fill=255, anchor="mm")
    rgb = np.broadcast_to(np.array([210, 168, 92.0]), (n, n, 3))
    save(solid(rgb, np.asarray(m).astype(float)), "seal")


def blood():
    """The sheet that runs down between pages: a streaked trailing edge, an opaque middle from BODY[0]
    to BODY[1] of its height (PDA_Turn), and drips. Viscous: its outline is drawn hard, blurred and
    cut again, which rounds every join."""
    w, h = 1024, 1792
    BODY = (0.22, 0.74)
    r = np.random.default_rng(666)
    top, foot = int(h * BODY[0]), int(h * BODY[1])

    # Outline
    shape = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(shape)
    line = noise(4, w, 120, 3)[0] * 34
    d.polygon([(0, top - 60)] + [(x, foot + line[x]) for x in range(0, w, 4)] + [(w, foot), (w, top - 60)], fill=255)

    bulbs = []
    for x in np.sort(r.random(64)) * w:
        far = r.random() ** 2.6
        wide = 5 + 15 * r.random() + 6 * (1 - far)
        end = foot + 20 + far * (h - foot - 90)
        waist = wide * (0.42 + 0.2 * r.random())
        d.polygon([(x - wide * 2.2, foot - 30), (x - waist, foot + (end - foot) * 0.35), (x - waist * 0.8, end),
                   (x + waist * 0.8, end), (x + waist, foot + (end - foot) * 0.35), (x + wide * 2.2, foot - 30)], fill=255)
        d.ellipse([x - wide, end - wide * 1.9, x + wide, end + wide * 1.15], fill=255)
        bulbs.append((x, end, wide))

    # Loose drops ahead of the drips, clear of them.
    near = np.asarray(shape.filter(ImageFilter.MaxFilter(41)))
    for _ in range(60):
        x, y, q = 12 + r.random() * (w - 24), foot + 120 + r.random() * (h - foot - 150), 2 + r.random() ** 2 * 7
        if not near[int(y), int(x)]:
            d.ellipse([x - q, y - q * 1.5, x + q, y + q], fill=255)

    soft = blur(np.asarray(shape).astype(float), 5)
    mask = np.clip((soft - 118) / 22, 0, 1)

    # The trailing edge: runs thinning to threads.
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    threads = np.asarray(Image.fromarray(((noise(24, w, 9, 3) + 1) * 127).clip(0, 255).astype(np.uint8)).resize(
        (w, h), Image.BICUBIC)).astype(float) / 255
    rise = np.clip(yy / top, 0, 1)
    trail = np.clip((threads - (1.02 - rise * 0.92)) / 0.16, 0, 1) * np.clip(rise * 3, 0, 1)
    mask = np.where(yy < top, np.maximum(trail, mask * 0), mask)
    mask[top - 2:top + 2] = 1
    seam = np.clip((yy - top + 50) / 50, 0, 1) * (yy < top)
    mask = np.maximum(mask, np.clip(seam * 1.6 - (1 - threads), 0, 1))

    # Depth: thin at the edges, ridged where runs have joined, swollen at each drip, clotted.
    a255 = mask * 255
    depth = blur(a255, 3) / 255 * 5 + blur(a255, 12) / 255 * 9
    runs = np.asarray(Image.fromarray(((noise(h // 9, w, 64, 3, 0.4) + 1) * 127).clip(0, 255).astype(np.uint8)).resize(
        (w, h), Image.BICUBIC)).astype(float) / 127 - 1
    depth += blur((runs + 1) * 127, 3) / 127 * 9 - 9
    depth += noise(h, w, 90, 3, 0.45) * 4.0
    clot = np.clip(noise(h, w, 60, 4) * 2.2 - 0.55, 0, 1)
    depth += blur(clot * 255, 4) / 255 * 7
    for x, y, q in bulbs:
        y0, y1, x0, x1 = int(max(0, y - q * 4)), int(min(h, y + q * 3)), int(max(0, x - q * 3)), int(min(w, x + q * 3))
        gy, gx = np.mgrid[y0:y1, x0:x1]
        depth[y0:y1, x0:x1] += np.exp(-(((gx - x) / (q * 0.8)) ** 2 + ((gy - y + q * 0.3) / (q * 1.3)) ** 2)) * q * 0.55

    # Bubbles in the body.
    for _ in range(90):
        x, y, q = r.random() * w, top + r.random() * (foot - top), 2 + r.random() ** 3 * 8
        y0, y1, x0, x1 = int(y - q * 2), int(y + q * 2), int(max(0, x - q * 2)), int(min(w, x + q * 2))
        gy, gx = np.mgrid[y0:y1, x0:x1]
        e = np.hypot(gx - x, gy - y) / q
        depth[y0:y1, x0:x1] += np.where(e < 1, np.sqrt(np.clip(1 - e * e, 0, 1)) * q * 0.7, 0)

    # Wet light: soft body shade, a broad sheen, and hard glints.
    gy, gx = np.gradient(blur(np.clip(depth * 3.4 + 40, 0, 255), 1.4) / 3.4)
    n = np.sqrt(gx * gx + gy * gy + 0.55)
    nx, ny, nz = -gx / n, -gy / n, np.sqrt(0.55) / n
    diff = np.clip(nx * -0.5 + ny * -0.62 + nz * 0.6, 0, 1)
    half = np.clip(nx * -0.28 + ny * -0.36 + nz * 0.89, 0, 1)
    sheen, glint = half ** 14, np.clip(nx * -0.46 + ny * -0.56 + nz * 0.69, 0, 1) ** 70

    thick = np.clip(depth / 18, 0, 1)
    thin = np.array([158, 16, 12.0])[None, None] * (1 - thick)[..., None]
    deep = np.array([58, 2, 5.0])[None, None] * thick[..., None]
    rgb = (thin + deep) * (0.26 + 0.86 * diff)[..., None]
    rgb *= (1 - clot * 0.5)[..., None]
    rgb += (sheen * 34)[..., None] * np.array([1.0, 0.16, 0.14]) + (glint * 235)[..., None] * np.array([1.0, 0.72, 0.68])

    alpha = mask * np.clip(0.72 + thick * 0.6, 0, 1)
    alpha = np.where((yy > top) & (yy < foot - 60), np.maximum(alpha, mask), alpha)
    im = solid(rgb, alpha * 255)
    save(im.resize((896, 1568), Image.LANCZOS), "blood")


def leaf():
    """The underside of a turning page: a leaf of the book, written, round where it folds."""
    w, h = 512, 1024
    r = np.random.default_rng(1480)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u = xx / (w - 1)

    skin = 1 + noise(h, w, 120, 5) * 0.22 + noise(h, w, 5, 3) * 0.07
    fox = np.clip(noise(h, w, 50, 4) * 2.4 - 1.1, 0, 1)
    rgb = np.array([112, 95, 70.0])[None, None] * (skin * (1 - fox * 0.4))[..., None]

    # Two columns of writing, ruled, with red and gold initials.
    f = ImageFont.truetype(os.path.join(FONTS, "ManufacturingConsent-Regular.ttf"), 25)
    big = ImageFont.truetype(os.path.join(FONTS, "ManufacturingConsent-Regular.ttf"), 64)
    ink = Image.new("L", (w, h), 0)
    red = Image.new("L", (w, h), 0)
    gold = Image.new("L", (w, h), 0)
    rule = Image.new("L", (w, h), 0)
    di, dr, dg, du = (ImageDraw.Draw(x) for x in (ink, red, gold, rule))
    words = ("serpentis equites tres mundos tenebris operuerunt et ordo septem tomos claudere iussit "
             "sanguis ignis umbra lapis clavis porta mors draco liber sigillum anima nox").split()
    for x0, x1 in ((52, 244), (274, 462)):
        y, n = 92, 0
        while y < h - 110:
            du.line([(x0 - 6, y + 25), (x1 + 6, y + 25)], fill=70)
            x = x0
            if n % 9 == 0:
                dg.rectangle([x, y, x + 50, y + 56], outline=255, width=2)
                dr.text((x + 25, y + 52), r.choice(list("abdhmqst")).upper(), font=big, fill=255, anchor="ms")
            if n % 9 < 2:
                x += 58
            first = n % 9 == 2
            while True:
                word = str(r.choice(words))
                wide = f.getlength(word + " ")
                if x + wide > x1 + 8:
                    break
                (dr if first else di).text((x, y), word, font=f, fill=235)
                x += wide
            y += 29
            n += 1
        du.line([(x0 - 8, 70), (x0 - 8, h - 70)], fill=70)
        du.line([(x1 + 8, 70), (x1 + 8, h - 70)], fill=70)
    fade = np.clip(0.75 + noise(h, w, 80, 3) * 0.5, 0.3, 1)
    for m, col, k in ((rule, (92, 40, 34), 0.8), (ink, (34, 22, 14), 0.9), (red, (128, 22, 14), 0.95), (gold, (190, 146, 64), 0.9)):
        a = (np.asarray(m).astype(float) / 255 * fade * k)[..., None]
        rgb = rgb * (1 - a) + np.array(col, float)[None, None] * a

    # Lies back flat from its free edge, then rolls under into the fold.
    roll = 0.62 + 0.38 * np.sin(np.clip(u / 0.62, 0, 1) * math.pi / 2)
    roll *= 1 - 0.90 * np.clip((u - 0.62) / 0.38, 0, 1) ** 1.5
    sheen = np.exp(-((u - 0.58) / 0.09) ** 2) * 20
    rgb = rgb * roll[..., None] + sheen[..., None] * np.array([1.0, 0.9, 0.7])
    rgb += (np.exp(-((u - 0.006) / 0.005) ** 2) * 60)[..., None]
    save(solid(rgb, np.full((h, w), 255.0)).convert("RGB").convert("RGBA"), "leaf")


def mapart():
    """Map art, white and shaped by alpha: a candle's light, and the circle a figure stands in."""
    n = 128
    r, th = polar(n, n, 64, 64)
    core = np.clip(1 - r / 64, 0, 1) ** 2.4
    rays = (0.5 + 0.5 * np.cos(np.radians(th * 8))) ** 6 * np.clip(1 - r / 62, 0, 1) ** 1.4 * 0.35
    save(solid(np.full((n, n, 3), 255.0), np.clip(core + rays, 0, 1) * 255), "map_glow")

    im, d = canvas(n, n)
    ring(d, 64, 64, 60, 3)
    ring(d, 64, 64, 50, 1.5)
    for k in range(5):
        a, b = k * 4 * math.pi / 5 - math.pi / 2, (k + 1) * 4 * math.pi / 5 - math.pi / 2
        stroke(d, [(64 + 50 * math.cos(a), 64 + 50 * math.sin(a)),
                   (64 + 50 * math.cos(b), 64 + 50 * math.sin(b))], 2)
    m = np.asarray(down(im, n, n)).astype(float)
    save(solid(np.full((n, n, 3), 255.0), np.maximum(m, (r < 60) * 70)), "map_base")


# Icons drawn in place of the PDA's under iconSuffix=_g: (path under graphics/, Font Awesome codepoint).
ICONS = [
    ("pdaicon/csh_tab_results_g", 0xF70E),     # scroll
    ("pdaicon/csh_tab_progress_g", 0xF521),    # crown
    ("pdaicon/csh_tab_bestiary_g", 0xF6D5),    # dragon
    ("pdaicon/csh_tab_armory_g", 0xF66D),      # khanda
    ("pdaicon/csh_tab_equipment_g", 0xF0C3),   # flask
    ("pdaicon/csh_tab_skills_g", 0xF6E8),      # hat-wizard
    ("pdaicon/csh_tab_settings_g", 0xF013),    # gear
    ("pdaicon/csh_tab_save_g", 0xF52D),        # feather
    ("pdaicon/csh_tab_load_g", 0xF518),        # book-open
    ("pdaicon/csh_tab_quit_g", 0xF52A),        # door-closed
    ("pdaicon/pda_tab_newgame_g", 0xF6D9),     # dungeon
    ("pdaicon/pda_tab_loadout_g", 0xF3ED),     # shield-halved
    ("pdaicon/pda_tab_map_g", 0xF14E),         # compass
    ("pdaicon/pda_tab_replaceui_g", 0xF630),   # masks-theater
    ("pda_tab_cards_g", 0xF520),               # crow
    ("grimoire/chronicle", 0xF6B7),            # book-skull
    ("grimoire/relics", 0xF084),               # key
    ("demo/demo_g", 0xF121),                   # code
]
FA = os.path.join(FONTS, "Font Awesome 6 Free-Solid-900.otf")


def icons():
    """Bone, cut in relief."""
    for path, cp in ICONS:
        n = 72
        m = Image.new("L", (n * 4, n * 4), 0)
        size = int(n * 4 * 0.74)
        f = ImageFont.truetype(FA, size)
        b = f.getbbox(chr(cp))
        k = min(1.0, n * 4 * 0.9 / max(b[2] - b[0], b[3] - b[1]))
        f = ImageFont.truetype(FA, int(size * k))
        ImageDraw.Draw(m).text((n * 2, n * 2), chr(cp), font=f, fill=255, anchor="mm")
        im = metal(m.resize((n, n), Image.LANCZOS), np.array([214, 198, 160.0]), 1.8, 1.0, 0.12, 60)
        p = os.path.join(OUT, "..", path + ".png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shadow(im, (1, 2), 2, 1.0).save(p, optimize=True)
    print(len(ICONS), "icons")


# The bar the PDA draws along the top or bottom (pda_classes/widgets/bar.txt): the strip's bands (BAND, at least
# PAD), an icon's seat (ICON by SEAT_K), the gap to its name, and the name at LABEL_PX by the theme's barText and
# its textScale.
BAR = dict(band=13, icon=30, seat=1.6, gap=4, label=12.35, text=1.15, scale=1.25)

# The rail down the left (pda_classes/widgets/tabs.txt): TAB_W and TAB_H by the theme's railText, inside the
# frame's side bands; and the rows' height on a 16:9 screen, where thirteen fit between the frame's top and
# bottom bands.
RAIL = dict(tab_w=172, text=1.3, left=14, right=10, top=24, bottom=24, row=79)


def strip():
    """Nine-slice strip under the bar: black leather between iron straps, each strap edged in gold; at each end
    an iron plate of scrollwork round a gold-set gem. The straps are its top and bottom bands, the room the bar
    keeps clear of its names; it is the bar's height, so its ends draw at their size, and every column between
    them is one column of straps and leather, stretched across."""
    global rng
    shared, rng = rng, np.random.default_rng(1414)

    b = BAR
    edge = b["band"]
    h = math.ceil(edge * 2 + b["icon"] * b["seat"] + b["gap"] + b["label"] * b["text"] * b["scale"])
    cap, w = 112, 512

    # One column of straps and leather, top to bottom: the leather between the bands is one color.
    yy = np.arange(h, dtype=float)[:, None] * np.ones((1, 8))
    d = np.minimum(yy, h - 1 - yy)
    hgt = np.sin(np.clip(d / 9, 0, 1) * math.pi) * 3.0 * (d < 9)
    li, sp = light(hgt, 1.0, 0.4)
    steel = SILVER[None, None, :] * 0.5 * li[..., None] + (sp * 40)[..., None]
    gold = GOLD[None, None, :] * (0.95 + 0.25 * (np.abs(d - 10) < 0.6))[..., None]
    hide = np.broadcast_to(LEATHER * 1.25, d.shape + (3,))
    hide = np.where((np.abs(d - 12) < 0.6)[..., None], LEATHER * 0.5, hide)
    col = np.where((d < 9)[..., None], steel, np.where((d < 11)[..., None], gold, hide))[:, 3:4, :]
    im = solid(np.repeat(col, w, axis=1), np.full((h, w), 255.0))

    # The end plate: a slab with a boss for the gem and tabs over the straps.
    S, mid = SS, h / 2
    plate, p = canvas(cap, h)
    p.rectangle([0, 0, 80 * S, h * S], fill=255)
    p.ellipse([(70 - 32) * S, (mid - 32) * S, (70 + 32) * S, (mid + 32) * S], fill=255)
    for y0 in (0, h - 11):
        p.rectangle([0, y0 * S, 104 * S, (y0 + 11) * S], fill=255)

    # Raised work on it: a bead down the outer edge, a scroll above and below the gem, a ring round it.
    raised, r = canvas(cap, h)
    stroke(r, [(5, 4), (5, h - 4)], 2.4)
    stroke(r, spiral(28, mid - 21, 12, 2.5, 200, 1.4), 2.2)
    stroke(r, [(x, h - y) for x, y in spiral(28, mid - 21, 12, 2.5, 200, 1.4)], 2.2)
    ring(r, 70, mid, 24, 2.2)

    pl = np.asarray(down(plate, cap, h)).astype(float)
    rz = np.minimum(np.asarray(down(raised, cap, h)).astype(float), pl)
    hgt = blur(pl, 2.0) / 255 * 4 + blur(rz, 0.9) / 255 * 3.2 + noise(h, cap, 4, 3) * 0.25
    li, sp = light(hgt, 1.0, 0.36)
    tarnish = np.clip(0.62 + noise(h, cap, 22, 3) * 0.35 + blur(rz, 0.7) / 255 * 0.55, 0.3, 1.2)
    end = shadow(solid(SILVER[None, None, :] * (li * tarnish * 0.52)[..., None] + (sp * 46)[..., None], pl), (2, 2), 3)

    # Gilt rivets on the tabs.
    studs, s = canvas(cap, h)
    for x in (90, 99):
        disc(s, x, 5.5, 2.6)
        disc(s, x, h - 5.5, 2.6)
    end.alpha_composite(metal(down(studs, cap, h), GOLD * 1.05, 1.0, 1.2, 0.05, 80))

    # The gem in a gold bezel.
    rr, _ = polar(cap, h, 70, mid)
    bh = np.sin(np.clip((rr - 12.5) / 5.5, 0, 1) * math.pi) * 3
    li, sp = light(bh, 1.0, 0.35)
    end.alpha_composite(solid(GOLD[None, None, :] * li[..., None] + (sp * 110)[..., None], band(rr, 12.5, 18) * 255))
    dome = np.sqrt(np.clip(1 - (rr / 13) ** 2, 0, 1)) * 6
    li, sp = light(dome, 1.0, 0.3)
    red = np.array([150, 14, 10.0])[None, None, :] * (0.45 + li * 0.9)[..., None] + (sp * 210)[..., None]
    end.alpha_composite(solid(red, np.clip(13.2 - rr, 0, 1) * 255))

    im.alpha_composite(end, (0, 0))
    im.alpha_composite(end.transpose(Image.FLIP_LEFT_RIGHT), (w - cap, 0))

    # Columns between the ends stretch: each must match (docs/themes.md, Nine-slice art).
    px = np.asarray(im).astype(int)
    body = px[:, cap:w - cap]
    assert abs(body - body[:, :1]).max() <= 2, "the strip varies between its ends"
    rng = shared
    save(im, "strip9")
    print("   barStripArt=graphics/grimoire/strip9.png,%d,%d,%d,%d" % (cap, edge, cap, edge))


def index():
    """The rail as the bar stood on end: a well of black leather between steel straps, each edged in gold, under
    an iron cap at the head and tail; and a leather tab for each destination, rounded where it stands out. A
    resting tab stops short of the rail's edge, the one under the pointer stands further out and lighter, and
    the open one reaches the edge in oxblood, ruled in bright gold. Every stretched surface is smooth: the
    frame's middle row runs down the whole rail and a tab's middle row down its height, so any grain would draw
    as streaks."""
    global rng
    shared, rng = rng, np.random.default_rng(1415)

    R = RAIL
    w = round(R["tab_w"] * R["text"]) + R["left"] + R["right"]
    h = R["top"] + 1 + R["bottom"]

    # One row of the frame, the strip's straps (strip) turned on end: steel to 9 from each side, gold at 10,
    # then the well, shaded darker towards the straps.
    xx = np.arange(w, dtype=float)[None, :] * np.ones((h, 1))
    d = np.minimum(xx, w - 1 - xx)
    hgt = np.sin(np.clip(d / 9, 0, 1) * math.pi) * 3.0 * (d < 9)
    li, sp = light(hgt, 1.0, 0.4)
    steel = SILVER[None, None, :] * 0.5 * li[..., None] + (sp * 40)[..., None]
    gold = GOLD[None, None, :] * (0.95 + 0.25 * (np.abs(d - 10) < 0.6))[..., None]
    well = LEATHER[None, None, :] * (0.75 + 0.5 * np.clip((d - 11) / 14, 0, 1))[..., None]
    rgb = np.where((d < 9)[..., None], steel, np.where((d < 11)[..., None], gold, well))
    im = solid(rgb, np.full((h, w), 255.0))

    # The caps: an iron plate across the head and tail with a tongue down the middle, gilt rivets at its ends.
    for top in (True, False):
        m, dr = canvas(w, R["top"])
        dr.polygon([(0, 0), (w * SS, 0), (w * SS, 9 * SS), ((w - 30) * SS, 9 * SS), ((w - 40) * SS, 20 * SS),
                    (40 * SS, 20 * SS), (30 * SS, 9 * SS), (0, 9 * SS)], fill=255)
        pl = np.asarray(down(m, w, R["top"])).astype(float)
        cap_h = blur(pl, 1.6) / 255 * 3.5 + noise(R["top"], w, 4, 3) * 0.25
        li, sp = light(cap_h, 1.0, 0.36)
        tarnish = np.clip(0.66 + noise(R["top"], w, 22, 3) * 0.3, 0.35, 1.1)
        piece = shadow(solid(SILVER[None, None, :] * (li * tarnish * 0.55)[..., None] + (sp * 46)[..., None], pl),
                       (2, 2), 2.5)
        studs, s = canvas(w, R["top"])
        for x in (16, w - 16, w / 2 - 22, w / 2 + 22):
            disc(s, x, 4.6 if x in (16, w - 16) else 14.2, 2.6)
        piece.alpha_composite(metal(down(studs, w, R["top"]), GOLD * 1.05, 1.0, 1.2, 0.05, 80))
        if not top:
            piece = piece.transpose(Image.FLIP_TOP_BOTTOM)
        im.alpha_composite(piece, (0, 0 if top else h - R["bottom"]))

    ins = (R["left"], R["top"], R["right"], R["bottom"])
    px = np.asarray(im).astype(int)
    assert abs(px[R["top"]:h - R["bottom"]] - px[R["top"]:R["top"] + 1]).max() <= 2, "the frame varies down the rail"
    save(im, "index9")
    print("   navArt=graphics/grimoire/index9.png,%d,%d,%d,%d" % ins)

    # The tabs: smooth leather, lit from the upper left and a shade darker at the foot, with a gold rule inside
    # the edge. Resting: black and dim; under the pointer: lifted and lighter; open: oxblood, full reach.
    tw, th = round(R["tab_w"] * R["text"]), R["row"]
    yy = np.arange(th, dtype=float)[:, None] * np.ones((1, tw))
    foot = 1.12 - 0.26 * np.clip((yy - 6) / (th - 12), 0, 1)
    looks = (("tab9", "railCellArt", 22, np.array([34, 27, 24.0]), 0.55),
             ("tab9_hot", "railCellHotArt", 12, np.array([58, 44, 36.0]), 0.9),
             ("tab9_on", "railCellOnArt", 2, np.array([104, 24, 17.0]), 1.1))
    for name, role, short, hide, gilt in looks:
        reach = tw - short
        m, dr = canvas(tw, th)
        dr.rounded_rectangle([0, 6 * SS, reach * SS, (th - 6) * SS], radius=(th - 12) * SS // 2, fill=255)
        dr.rectangle([0, 6 * SS, 40 * SS, (th - 6) * SS], fill=255)
        mask = np.asarray(down(m, tw, th)).astype(float)
        li, sp = light(blur(mask, 2.4) / 255 * 4, 1.0, 0.5)
        rgb = hide[None, None, :] * (li * foot)[..., None] + (sp * 34)[..., None]
        rule = outline_of(mask, 4) - outline_of(mask, 2.5)
        rgb = rgb * (1 - rule[..., None]) + GOLD * gilt * rule[..., None]
        tab = shadow(solid(rgb, mask), (2, 2), 2.5, 0.7)
        ins = (46, th // 2, 76, th - th // 2)
        px = np.asarray(tab).astype(int)
        mid = px[:, ins[0]:tw - ins[2]]
        assert abs(mid - mid[:, :1]).max() <= 2, "a tab varies along its length"
        save(tab, name)
        print("   %s=graphics/grimoire/%s.png,%d,%d,%d,%d" % ((role, name) + ins))

    rng = shared


def outline_of(mask, t):
    """The band of a mask within `t` pixels of its edge, 0..1."""
    m = Image.fromarray(np.clip(mask, 0, 255).astype(np.uint8))
    inner = np.asarray(m.filter(ImageFilter.MinFilter(int(round(t)) * 2 + 1))).astype(float)
    return np.clip((mask - inner) / 255, 0, 1)


ALL = (ground, corner, wheel, glass, rim, socket, arrow, chain, panel, seal, blood, leaf, mapart, icons, strip, index)

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if not want or fn.__name__ in want:
            fn()

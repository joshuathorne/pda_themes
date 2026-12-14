"""Generate The Dark Sanctum theme's images into graphics/sanctum/, and its icons.

Run: python tools/make_sanctum.py [name...]     (default: every image)
Needs numpy, scipy and Pillow. WHEEL repeats the PDA's wheel geometry (pda_classes/widgets/wheel.txt).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree

import make_grimoire
from make_grimoire import FA, SS, WHEEL, band, blur, canvas, down, light, metal, noise, polar, ring, shadow, solid, stroke
from skulls import skull_mask

HERE = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.join(HERE, "..", "graphics")
OUT = os.path.join(GFX, "sanctum")

MARBLE = np.array([92, 102, 74.0])
IRON = np.array([62, 58, 54.0])
BONE = np.array([178, 154, 112.0])
BLOOD = np.array([118, 8, 5.0])
FLAME = np.array([255, 150, 46.0])
EMBER = np.array([222, 62, 14.0])

# Degrees between two destinations at rest: 2 * PDA_Wheel.SPREAD / wheelShows.
STEP = 2 * 57.0 / 9

rnd = np.random.default_rng(1666)


def save(im, name, jpg=0):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + (".jpg" if jpg else ".png"))
    if jpg:
        im.convert("RGB").save(p, quality=jpg)
    else:
        im.save(p, optimize=True)
    print("%-12s %4dx%-4d %7d bytes" % (name, im.width, im.height, os.path.getsize(p)))


def arr(im):
    return np.asarray(im).astype(float)


def over(rgb, tex, a):
    k = np.clip(a, 0, 1)[..., None]
    return rgb * (1 - k) + tex * k


def marble(h, w, scale=1.0):
    """Mottled green marble: tone and relief."""
    warp = noise(h, w, 90 * scale, 4)
    blot = noise(h, w, 34 * scale, 5, 0.6)
    vein = np.exp(-(np.abs(noise(h, w, 70 * scale, 4) + warp * 0.3) / 0.035) ** 2)
    tone = np.clip(0.82 + blot * 0.5 - vein * 0.42, 0.25, 1.4)
    tint = np.clip(0.5 + noise(h, w, 120 * scale, 3) * 0.8, 0, 1)[..., None]
    rgb = (MARBLE * (1 - tint) + np.array([104, 94, 74.0]) * tint) * tone[..., None]
    return rgb, blot * 1.2 - vein * 1.5 + noise(h, w, 4, 2) * 0.4


def skull(w, h, base=BONE, eyes=None):
    """A skull in relief; `eyes` lights the sockets, 0 to 1."""
    bone, hole = skull_mask(w, h)
    m, o = arr(bone.resize((w, h), Image.LANCZOS)), arr(hole.resize((w, h), Image.LANCZOS))
    s = w / 46
    hgt = blur(m, 5 * s) / 255 * 15 * s + blur(m, 1.2 * s) / 255 * 2.4 * s - blur(o, 1.1 * s) / 255 * 6 * s + noise(h, w, 5, 3) * 0.6
    li, sp = light(hgt, 0.85, 0.28)
    rgb = base[None, None] * (li * (0.9 + noise(h, w, 10, 4) * 0.3))[..., None] + (sp * 36)[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rgb *= np.clip(1.16 - (yy / h - 0.25) * 0.7, 0.4, 1.1)[..., None]
    rgb *= (1 - o / 255 * 0.95)[..., None]
    if eyes:
        for q in (-1, 1):
            e = np.hypot(xx - (w / 2 + q * 8.7 * s), yy - h * 0.455)
            rgb += FLAME[None, None] * (eyes * (np.exp(-(e / (2.2 * s)) ** 2) + 0.4 * np.exp(-(e / (5 * s)) ** 2)))[..., None]
    return solid(rgb, m)


# The church

def arch(cx, cy, s, wide=1.0, spring=-0.15, apex=-1.5, foot=0.72, n=26):
    """A pointed opening round (cx, cy), `s` pixels to its half width."""
    side = [(wide * (1 - (t ** 1.9)), spring + (apex - spring) * (math.sin(t * math.pi / 2) ** 0.92)) for t in np.linspace(0, 1, n)]
    pts = [(wide, foot)] + side + [(-x, y) for x, y in side[::-1]] + [(-wide, foot)]
    return [(cx + x * s, cy + y * s) for x, y in pts]


def hanged(d, x, y0, y1, s, r):
    """Somebody on a chain, head down, as a silhouette."""
    for y in np.arange(y0, y1, 9):
        d.ellipse([x - 3, y, x + 3, y + 8], outline=255, width=2)
    t = (r.random() - 0.5) * 0.12

    def p(px, py):
        return x + s * (px + t * py), y1 + s * py

    d.line([p(0.05, -0.05), p(0.10, 0.75)], fill=255, width=int(s * 0.20))      # the bound leg
    d.line([p(0.10, 0.75), p(-0.22, 0.45), p(-0.10, 0.12)], fill=255, width=int(s * 0.15))
    d.polygon([p(-0.20, 0.72), p(0.24, 0.72), p(0.30, 1.45), p(-0.28, 1.45)], fill=255)
    d.line([p(-0.24, 1.40), p(-0.42, 1.85), p(-0.30, 2.25)], fill=255, width=int(s * 0.12))
    d.line([p(0.26, 1.40), p(0.36, 1.90), p(0.30, 2.35)], fill=255, width=int(s * 0.12))
    cx, cy = p(0.02, 1.68)
    d.ellipse([cx - s * 0.16, cy - s * 0.20, cx + s * 0.16, cy + s * 0.22], fill=255)


def candles(rgb, spots):
    """Candles at (x, foot, height), each with its flame and light."""
    h, w = rgb.shape[:2]
    for x, y, t in spots:
        x0, x1, y0, y1 = int(max(0, x - 110)), int(min(w, x + 110)), int(max(0, y - t - 120)), int(min(h, y + 40))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        wide = max(2.2, t * 0.13)
        wax = (abs(xx - x) < wide * (1 + 0.12 * np.sin(yy * 0.7))) & (yy > y - t) & (yy < y)
        lit = np.exp(-(yy - (y - t)) / (t * 0.45))
        tone = BONE[None, None] * (0.10 + 0.75 * lit)[..., None] * np.clip(1.1 - abs(xx - x + wide * 0.3) / wide * 0.6, 0.2, 1)[..., None]
        part = rgb[y0:y1, x0:x1]
        part[wax] = tone[wax]
        fy = y - t - t * 0.16 - 3
        e = np.hypot((xx - x) / (wide * 0.62 * np.clip(1 + (yy - fy) / (t * 0.35), 0.12, 1.3)), (yy - fy) / (wide * 1.9))
        part += np.array([255, 214, 130.0])[None, None] * np.exp(-e ** 2.4)[..., None]
        glow = np.hypot(xx - x, (yy - fy))
        part += FLAME[None, None] * (0.30 * np.exp(-(glow / 13) ** 1.3) + 0.085 * np.exp(-(glow / 42) ** 1.4))[..., None]
        rgb[y0:y1, x0:x1] = part


def ground():
    """Down the nave by night: arch within arch, to whatever burns at the end."""
    w, h = 1920, 1080
    cx, cy = 1180, 640
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    tex, rel = marble(h, w, 1.4)
    li, _ = light(rel, 1.2, 0.55)
    tex = tex * li[..., None] / MARBLE.mean()

    rgb = np.array([16, 17, 13.0])[None, None] * tex
    # Dressed blocks on the nearest wall.
    rows = yy % 120
    col = (xx + np.floor(yy / 120) % 2 * 110) % 220
    joint = np.minimum.reduce([rows, 120 - rows, col, 220 - col])
    rgb *= np.clip(0.35 + joint / 5, 0.35, 1)[..., None]

    sizes = [960 * 0.70 ** k for k in range(8)]
    for k, s in enumerate(sizes):
        far = k / (len(sizes) - 1)
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        d.polygon(arch(cx, cy, s), fill=255)
        hole = arr(m.filter(ImageFilter.GaussianBlur(0.8))) / 255
        # The bay beyond it: darker, then redder.
        bay = np.array([7, 7, 6.0]) * (1 - far) + np.array([44, 12, 6.0]) * far
        wall = bay[None, None] * tex
        # Clustered shafts against its walls.
        u = (xx - cx) / s
        shaft = np.clip((abs(u) - 0.78) / 0.22, 0, 1)
        wall *= (0.62 + 0.5 * shaft * (0.5 + 0.5 * np.sin(abs(u) * 92)))[..., None]
        rgb = over(rgb, wall, hole)
        # Mouldings round the opening, lit from within.
        for grow, t, a in ((1.0, 3.2, 0.55), (1.035, 1.6, 0.30), (1.085, 1.6, 0.22)):
            e = Image.new("L", (w, h), 0)
            ImageDraw.Draw(e).line(arch(cx, cy, s * grow), fill=255, width=max(1, int(t * (0.5 + s / 700))), joint="curve")
            edge = arr(e.filter(ImageFilter.GaussianBlur(0.9))) / 255
            heat = np.array([46, 40, 26.0]) * (1 - far) + np.array([150, 52, 16.0]) * far
            rgb += heat[None, None] * (edge * a * np.clip(0.25 + 0.75 * (yy - cy + s * 1.6) / (s * 2.3), 0.2, 1))[..., None]

    # The floor: flags running to the altar, and what has been spilled down the middle.
    v = np.clip((yy - cy - 26) / (h - cy), 0, 1)
    depth = np.where(yy > cy + 26, 1.0 / np.maximum(0.02, v), 0)
    u = (xx - cx) / np.maximum(1, (yy - cy)) * 0.62
    tile = np.minimum(abs((u * 5) % 1 - 0.5), abs((depth * 1.7) % 1 - 0.5))
    floor = (np.array([13, 12, 10.0])[None, None] * tex) * np.clip(0.4 + tile * 5, 0.4, 1)[..., None]
    runner = np.clip((0.36 + noise(h, w, 60, 3) * 0.10 - abs(u)) / 0.05, 0, 1)
    floor = over(floor, np.array([34, 4, 3.0])[None, None] * tex, runner * 0.85)
    floor += np.array([120, 34, 8.0])[None, None] * (np.exp(-abs(u) / 0.35) * np.exp(-v / 0.10))[..., None] * 0.5
    mask = np.clip((yy - cy - 60 * (1 - np.exp(-abs(xx - cx) / 200))) / 60, 0, 1) * np.clip(v * 8, 0, 1)
    rgb = over(rgb, floor, mask * 0.92)

    # The altar: fire.
    s = sizes[-1]
    fire = np.exp(-(((xx - cx) / (s * 0.7)) ** 2 + ((yy - cy + s * 0.35) / (s * 0.95)) ** 2))
    rgb += np.array([210, 74, 16.0])[None, None] * (fire * 0.75)[..., None]
    haze = np.exp(-(np.hypot((xx - cx) / 1.1, yy - cy + 20) / 260))
    rgb += np.array([64, 15, 5.0])[None, None] * haze[..., None] * 0.9

    # The congregation.
    r = np.random.default_rng(31)
    b = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(b)
    for x, y1, sz in ((620, 150, 92), (845, 330, 46), (985, 420, 27), (1395, 400, 30), (1545, 290, 52), (1800, 120, 100)):
        hanged(d, x, -10, y1, sz, r)
    for x in (735, 1460, 1690):
        y1 = 120 + 160 * r.random()
        for y in np.arange(-10, y1, 11):
            d.ellipse([x - 4, y, x + 4, y + 10], outline=255, width=2)
        d.arc([x - 14, y1 - 2, x + 14, y1 + 34], 20, 260, fill=255, width=5)
    rgb = over(rgb, np.array([4, 3, 3.0])[None, None], arr(b.filter(ImageFilter.GaussianBlur(1.0))) / 255 * 0.96)

    # Candles along both walls, and crowding the foot.
    spots = []
    for k in range(5):
        t = 0.30 * 0.62 ** k
        for q in (-1, 1):
            spots.append((cx + q * (690 * 0.66 ** k), cy + 300 * 0.60 ** k, 150 * t))
    for _ in range(34):
        x = 560 + (w - 560) * r.random()
        spots.append((x, h - 4 - 62 * r.random() ** 1.6, 12 + 34 * r.random() ** 1.5))
    for x0 in (660, 1010, 1730, 1860):
        for _ in range(6):
            spots.append((x0 + r.normal(0, 38), h - 4 - 30 * r.random(), 14 + 30 * r.random()))
    candles(rgb, sorted(spots, key=lambda q: q[1]))

    # The page's hints are read over them.
    rgb *= (1 - 0.50 * np.clip((yy - h * 0.84) / (h * 0.05), 0, 1))[..., None]

    # Dark where the page is read and where the wheel stands.
    read = np.exp(-(((xx - w * 0.60) / (w * 0.36)) ** 2 + ((yy - h * 0.40) / (h * 0.46)) ** 2))
    rgb *= (0.92 - 0.30 * read)[..., None]
    rgb *= np.clip((xx - 200) / 420, 0.35, 1)[..., None]
    rgb += rnd.normal(0, 0.8, (h, w, 1))
    save(solid(rgb, np.full((h, w), 255.0)), "ground", jpg=91)


# The wheel: a rose window in the same marble

def wheel():
    """What stands still: black glass for the names, a marble arcade for the icons, and the seam of
    heat round it."""
    W = WHEEL
    glow = 46
    w, h = W["strip"] + glow, W["rim"] * 2 + glow * 2
    r, th = polar(w, h, W["cx"], h / 2)

    lit = np.clip(1 - abs(th) / 58, 0, 1) ** 1.5
    rgb = np.array([7, 6, 5.0])[None, None] + np.array([46, 10, 5.0])[None, None] * (0.10 + 0.35 * lit * np.clip((r - 240) / 260, 0, 1))[..., None]
    rgb *= (1 + noise(h, w, 5, 3) * 0.16)[..., None]

    st, rel = marble(h, w, 0.8)
    hgt = rel * 1.6
    hgt += np.sin(np.clip((r - W["stone"]) / 9, 0, 1) * math.pi) * 6 + np.sin(np.clip((W["ring"] + 2 - r) / 9, 0, 1) * math.pi) * 6
    k = ((th + STEP / 2) % STEP - STEP / 2) / (STEP / 2)
    rise = np.clip(1 - abs(k) / 0.95, 0, 1) ** 0.5
    lip = W["stone"] + 8 + (W["ring"] - W["stone"] - 14) * rise
    inside = np.clip((lip - r) / 1.2, 0, 1) * np.clip((r - W["stone"] - 8) / 1.2, 0, 1) * (abs(k) < 0.93)
    edge = np.exp(-((r - lip) / 2.6) ** 2) * (abs(k) < 0.97) * (r > W["stone"] + 6)
    hgt += edge * 7 - inside * 4
    li, sp = light(hgt, 0.95, 0.30)
    stone = st * 0.86 * li[..., None] + (sp * 26)[..., None]
    stone *= (1 - inside * 0.82)[..., None]
    stone *= np.clip(0.55 + edge * 0.5 + (1 - inside) * 0.5, 0, 1.15)[..., None]
    rgb = over(rgb, stone, band(r, W["stone"], W["ring"] + 4))
    rgb *= np.where(r < W["stone"], np.clip((W["stone"] - r) / 14, 0.2, 1), 1)[..., None]
    for at in (W["stone"] - 5, W["field"] + 6):
        rgb = over(rgb, (BONE * 0.45)[None, None], np.exp(-((r - at) / 1.2) ** 2) * (0.4 + 0.5 * lit))

    # Blood down from the top of the ring.
    run = np.clip(noise(h, w, 18, 4) * 1.6 + np.clip((-th - 34) / 30, -1, 1) * 0.7 - 0.25, 0, 1) * band(r, W["stone"], W["ring"])
    rgb = over(rgb, BLOOD[None, None] * (0.4 + 0.5 * li)[..., None], run * 0.8)

    rgb *= np.clip(1.2 - (abs(th) / 72) ** 3, 0.3, 1)[..., None]

    # A seam that has opened all the way round, hotter here than there.
    wander = noise(h, w, 26, 3) * 3.4
    at = W["rim"] - 7
    d = r - at + wander
    heat = np.clip(0.55 + noise(h, w, 90, 3) * 0.75, 0.12, 1.1) * (0.6 + 0.4 * np.clip(1 - abs(th) / 70, 0, 1))
    core = np.exp(-(d / 1.5) ** 2) * heat
    near = np.exp(-abs(d) / 5.0) * heat
    iron_h = np.sin(np.clip((r - W["ring"]) / (W["rim"] - W["ring"]), 0, 1) * math.pi) * 6 + noise(h, w, 4, 3) * 1.2
    ii, isp = light(iron_h, 1.0, 0.3)
    rim_ = IRON[None, None] * ii[..., None] + (isp * 40)[..., None]
    rgb = over(rgb, rim_, band(r, W["ring"] + 2, W["rim"]))
    rgb += EMBER[None, None] * (near * 0.6)[..., None] + np.array([255, 190, 90.0])[None, None] * (core * 0.95)[..., None]

    body = np.clip(W["rim"] - r + 0.5, 0, 1)
    out = np.clip(r - W["rim"], 0, glow)
    cast = np.exp(-out / 9.0) * heat * 0.45 * np.clip(1 - out / glow, 0, 1)
    dark = np.exp(-out / 16.0) * 0.75 * np.clip(1 - out / glow, 0, 1)
    a = np.where(body > 0.5, 1.0, np.maximum(cast, dark))
    rgb = np.where((body > 0.5)[..., None], rgb, EMBER[None, None] * (cast / np.maximum(0.01, np.maximum(cast, dark)))[..., None])
    save(solid(rgb, a * 255), "wheel")


def hub():
    """What turns inside it: the heart of the rose, leaded red and amber."""
    W = WHEEL
    R = W["field"] + 2
    n = R * 2
    r, th = polar(n, n, R, R)
    count = 28
    seg = 360 / count
    k = np.floor((th + 180) / seg)
    tint = (k % 2)[..., None]
    col = np.array([150, 12, 6.0]) * (1 - tint) + np.array([150, 84, 18.0]) * tint
    q = np.clip((r - W["glass"] + 8) / (W["field"] - W["glass"] + 8), 0, 1)
    rgb = col * ((0.7 + noise(n, n, 14, 4) * 0.5) * (0.28 + 0.6 * q))[..., None]
    rgb *= np.clip((r - W["glass"] + 10) / 8, 0, 1)[..., None]
    rgb += np.array([5, 4, 4.0])
    im, d = canvas(n, n)
    for i in range(count):
        a0 = (i + 0.5) / count * 2 * math.pi
        for t, off in ((3.0, 0.0), (1.4, 0.24)):
            pts = []
            for u in np.linspace(-1, 1, 41):
                rad = W["glass"] - 4 + (W["field"] - W["glass"] - 1) * ((1 - abs(u) ** 1.7) ** 0.62 * (1 - off * 0.7))
                a = a0 + u * math.pi / count * (0.94 - off)
                pts.append((R + rad * math.cos(a), R + rad * math.sin(a)))
            stroke(d, pts, t)
    lead = down(im, n, n)
    out = solid(rgb, np.clip(W["field"] + 0.5 - r, 0, 1) * 255)
    out.alpha_composite(shadow(metal(lead, IRON * 1.5, 1.2, 1.1, 0.1, 70), (1, 1), 1.5))
    save(out, "hub")


def rim():
    """What turns around it: nails in the iron, a spike at each quarter hour."""
    R = WHEEL["rim"]
    n = R * 2
    im, d = canvas(n, n)

    def at(deg, rad):
        a = math.radians(deg)
        return R + rad * math.cos(a), R + rad * math.sin(a)

    for i in range(0, 360, 3):
        if i % 15 == 0:
            d.polygon([(x * SS, y * SS) for x, y in (at(i, R - 28), at(i - 0.28, R - 13), at(i + 0.28, R - 13))], fill=255)
        else:
            x, y = at(i, R - 13.5)
            d.ellipse([(x - 1.7) * SS, (y - 1.7) * SS, (x + 1.7) * SS, (y + 1.7) * SS], fill=255)
    m = arr(down(im, n, n))
    save(solid(np.broadcast_to(BONE * 0.7, m.shape + (3,)), m * 0.85), "rim")


def seat():
    """Under each icon: a quatrefoil cut in the stone, and one with a fire in it."""
    n = 96
    for name, on in (("seat", False), ("seat_on", True)):
        im, d = canvas(n, n)
        c, s, q = n / 2, 11.5, 15.0
        for ax, ay in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            x, y = c + ax * s, c + ay * s
            d.ellipse([(x - q) * SS, (y - q) * SS, (x + q) * SS, (y + q) * SS], fill=255)
        d.rectangle([(c - s) * SS, (c - s) * SS, (c + s) * SS, (c + s) * SS], fill=255)
        full = down(im, n, n)
        hole = down(im.filter(ImageFilter.MinFilter(13)), n, n)
        edge = ImageChops.subtract(full, hole)
        yy, xx = np.mgrid[0:n, 0:n].astype(float)
        bowl = np.clip(1 - np.hypot(xx - c, (yy - c - 8) / 1.1) / 34, 0, 1)
        fill = np.array([6, 5, 4.0])[None, None] + (np.array([196, 62, 10.0]) if on else np.array([12, 10, 8.0]))[None, None] * (bowl ** 1.3)[..., None]
        out = solid(fill, arr(full))
        out.alpha_composite(metal(edge, (BONE * 0.95 if on else IRON * 1.2), 1.4, 1.1, 0.12, 60))
        if on:
            halo = np.clip(blur(arr(full), 8) * 1.1, 0, 255)
            lamp = solid(np.broadcast_to(EMBER, (n, n, 3)), halo * 0.55)
            lamp.alpha_composite(out)
            out = lamp
        else:
            out = shadow(out, (1, 2), 2)
        save(out, name)


def pointer():
    """The wheel's pointer: the spike of a railing, used."""
    w, h = 108, 60
    c = h / 2
    im, d = canvas(w, h)

    def poly(pts):
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=255)

    poly([(2, c - 3.5), (40, c - 3.5), (40, c + 3.5), (2, c + 3.5)])
    poly([(40, c), (52, c - 12), (66, c - 9), (104, c), (66, c + 9), (52, c + 12)])
    for q in (-1, 1):
        stroke(d, [(50 - 18 * math.sin(t), c + q * (8 + 15 * math.sin(t * 0.9))) for t in np.linspace(0.1, 2.4, 24)], 4.2)
    d.ellipse([36 * SS, (c - 7) * SS, 48 * SS, (c + 7) * SS], fill=255)
    m = down(im, w, h)
    out = metal(m, IRON * 1.9, 2.0, 1.2, 0.2, 110)
    xx = np.arange(w)[None, :].repeat(h, 0).astype(float)
    wet = np.clip((xx - 56 + noise(h, w, 14, 3) * 16) / 10, 0, 1) * arr(m) / 255
    li, sp = light(blur(arr(m), 3) / 255 * 8, 1.0, 0.4)
    out.alpha_composite(solid(np.array([150, 8, 5.0])[None, None] * li[..., None] + (sp * 120)[..., None], wet * 235))
    save(shadow(out, (2, 3), 2), "pointer")


# The page

def corner():
    """A bracket of cast-iron tracery, top left, with a boss where its arms meet: the other corners mirror
    it, so nothing in it has a right way up."""
    n = 150
    im, d = canvas(n, n)
    stroke(d, [(4, n - 6), (4, 4), (n - 6, 4)], 5)
    for off, t in ((0, 4.0), (9, 2.0)):
        stroke(d, [(4 + (100 - off) * (1 - math.sin(a)), 4 + (100 - off) * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 40)], t)
    for px, py, q in ((58, 14, 6), (14, 58, 6), (78, 10, 4), (10, 78, 4)):
        ring(d, px, py, q, 2.2)
    for e in ((n - 8, 4), (4, n - 8)):
        d.polygon([(x * SS, y * SS) for x, y in ((e[0] - 7, e[1]), (e[0], e[1] - 4), (e[0] + 7, e[1]), (e[0], e[1] + 4))], fill=255)
    out = shadow(metal(down(im, n, n), IRON * 1.35, 1.6, 1.15, 0.2, 60), (2, 3), 3)
    boss, e = canvas(n, n)
    for ax, ay in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        x, y, q = 27 + ax * 8.5, 27 + ay * 8.5, 9.5
        e.ellipse([(x - q) * SS, (y - q) * SS, (x + q) * SS, (y + q) * SS], fill=255)
    out.alpha_composite(shadow(metal(down(boss, n, n), BONE * 0.55, 3.0, 1.0, 0.2, 50), (1, 2), 2, 1.0))
    eye, e = canvas(n, n)
    e.ellipse([22 * SS, 22 * SS, 32 * SS, 32 * SS], fill=255)
    out.alpha_composite(metal(down(eye, n, n), np.array([120, 14, 8.0]), 2.0, 1.2, 0.1, 120))
    save(out, "corner")


def panel():
    """Nine-slice panel border: a line of old iron, a nail in each corner. All of it lies within six
    units of the edge, where text starts."""
    n, at, i = 60, 18, 3
    line, d = canvas(n, n)
    d.rectangle([i * SS, i * SS, (n - i) * SS - 1, (n - i) * SS - 1], outline=255, width=int(2.0 * SS))
    nail, e = canvas(n, n)
    for x in (i + 1, n - i - 1):
        for y in (i + 1, n - i - 1):
            e.polygon([((x + a) * SS, (y + b) * SS) for a, b in ((-4.5, 0), (0, -4.5), (4.5, 0), (0, 4.5))], fill=255)
    im = metal(down(line, n, n), np.array([104, 84, 58.0]), 0.8, 1.0, 0.0, 30)
    px = np.asarray(im).copy()
    px[:, at:n - at] = px[:, n // 2:n // 2 + 1]
    px[at:n - at] = px[n // 2:n // 2 + 1]
    im = Image.fromarray(px, "RGBA")
    im.alpha_composite(metal(down(nail, n, n), BONE * 0.8, 1.0, 1.2, 0.05, 70))
    save(im, "panel9")
    print("   panelArt=graphics/sanctum/panel9.png,%d,%d,%d,%d" % ((at,) * 4))


def rosary():
    """One repeat of the beads along the foot, and the skull told along them."""
    w, h = 60, 16
    im, d = canvas(w * 3, h)
    c = h / 2
    stroke(d, [(0, c), (w * 3, c)], 1.6)
    for k in range(18):
        q = 5.6 if k % 6 == 0 else 3.6
        x = k * 10 + 5
        d.ellipse([(x - q) * SS, (c - q) * SS, (x + q) * SS, (c + q) * SS], fill=255)
    save(metal(down(im, w * 3, h), BONE * 0.62, 1.3, 1.2, 0.12, 60).crop((w, 0, w * 2, h)), "beads")
    save(shadow(skull(36, 40, BONE, 1.0), (1, 2), 2, 1.0), "skull")


def emblem():
    """Washed behind each page: something horned, carved, with a pentagram scrawled over it in blood."""
    n = 900
    c = n / 2
    # The carving.
    # Horns: out from the brow, then up, thinning; `along` holds how far up them a point is.
    horns, along = Image.new("L", (n, n), 0), Image.new("L", (n, n), 0)
    dh, da = ImageDraw.Draw(horns), ImageDraw.Draw(along)
    for q in (-1, 1):
        for t in np.linspace(0, 1, 220):
            x = c + q * ((1 - t) ** 2 * 70 + 2 * t * (1 - t) * 400 + t * t * 250)
            y = c + ((1 - t) ** 2 * -120 + 2 * t * (1 - t) * -130 + t * t * -425)
            wide = 50 * (1 - t) ** 0.75 + 3
            dh.ellipse([x - wide, y - wide, x + wide, y + wide], fill=255)
            da.ellipse([x - wide, y - wide, x + wide, y + wide], fill=int(t * 255))
    bone, hole = skull_mask(360, 400, 4)
    b, o = bone.resize((360, 400), Image.LANCZOS), hole.resize((360, 400), Image.LANCZOS)
    at = (int(c - 180), int(c - 210))
    face, pits = Image.new("L", (n, n), 0), Image.new("L", (n, n), 0)
    face.paste(b, at)
    pits.paste(o, at)
    h_, f_, p_ = arr(horns), arr(face), arr(pits)
    ridges = np.sin(blur(arr(along), 2) / 255 * 120) * np.clip(1.1 - arr(along) / 255, 0, 1)
    hgt = blur(h_, 13) / 255 * 40 + ridges * 3.4 * (h_ > 60) * (f_ < 60)
    hgt = np.where(f_ > 60, blur(f_, 24) / 255 * 64 + blur(f_, 6) / 255 * 10, hgt) - blur(p_, 5) / 255 * 26 + noise(n, n, 14, 4) * 2.4
    li, sp = light(hgt, 0.8, 0.12)
    m = np.maximum(h_, f_) / 255
    rgb = (MARBLE * 1.5)[None, None] * np.clip(li, 0, 1.5)[..., None]
    rgb *= (1 - p_ / 255 * 0.9)[..., None]
    alpha = blur(m * 255, 1.5) / 255 * np.clip(0.25 + li * 0.8, 0, 1) * 0.85

    # The pentagram, point down, in somebody's blood.
    im, d = canvas(n, n)
    R = 400

    def scrawl(pts, t):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in np.linspace(0, 1, 30):
                out.append((x0 + (x1 - x0) * k + rnd.normal(0, 1.2), y0 + (y1 - y0) * k + rnd.normal(0, 1.2)))
        stroke(d, out, t)

    for q in range(2):
        scrawl([(c + (R + q * 4 + 4 * math.sin(a * 3 + q)) * math.cos(a), c + (R + 4 * math.sin(a * 2 + q)) * math.sin(a)) for a in np.linspace(0.2 + q, 0.2 + q + 6.3, 60)], 9)
        pts = [(c + R * math.sin(k * 4 * math.pi / 5 + 0.0), c + R * math.cos(k * 4 * math.pi / 5)) for k in range(6)]
        scrawl([(x + rnd.normal(0, 5), y + rnd.normal(0, 5)) for x, y in pts], 10)
    for _ in range(46):
        a = rnd.random() * 6.28
        x, y = c + R * math.cos(a), c + R * math.sin(a)
        ln = 12 + 70 * rnd.random() ** 2
        stroke(d, [(x, y), (x + 1, y + ln)], 4.5)
    ink = arr(down(im, n, n))
    dry = np.clip(0.62 + noise(n, n, 9, 3) * 0.6 + noise(n, n, 60, 3) * 0.4, 0.1, 1)
    ink = np.clip((blur(ink, 1.6) - 70) / 90, 0, 1) * dry
    out = solid(rgb, alpha * 255)
    out.alpha_composite(solid(np.broadcast_to(np.array([176, 14, 8.0]), (n, n, 3)), ink * 255))
    save(out.resize((640, 640), Image.LANCZOS), "emblem")


# Between pages

def window():
    """The window that breaks: a rose about a pentagram, between lancets: blood, amber and bottle green."""
    w, h = 1600, 900
    S = 2
    im = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(im)

    def line(pts, t):
        d.line([(x * S, y * S) for x, y in pts], fill=255, width=int(t * S), joint="curve")

    def circle(x, y, q, t):
        d.ellipse([(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S], outline=255, width=int(t * S))

    cx, cy, R = 960, 440, 392
    circle(cx, cy, R, 20)
    circle(cx, cy, R * 0.93, 5)
    circle(cx, cy, R * 0.56, 12)
    n = 15
    for i in range(n):
        a, b = (i + 0.5) / n * 2 * math.pi + math.pi / 2, i / n * 2 * math.pi + math.pi / 2
        for t, k0 in ((8, 1.0), (3, 0.72)):
            pts = []
            for k in np.linspace(-1, 1, 31):
                rad = R * (0.57 + 0.27 * k0 * (1 - abs(k) ** 1.7) ** 0.6)
                ang = b + k * math.pi / n * k0
                pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
            line(pts, t)
        circle(cx + R * 0.855 * math.cos(a), cy + R * 0.855 * math.sin(a), R * 0.062, 6)
    q = R * 0.55
    star = [(cx + q * math.sin(k * 4 * math.pi / 5), cy + q * math.cos(k * 4 * math.pi / 5)) for k in range(6)]
    line(star, 13)

    open_ = Image.new("L", (w, h), 0)
    o = ImageDraw.Draw(open_)
    o.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    for x0 in (-10, 150, 310, 1370, 1530):
        x1, mid = x0 + 160, x0 + 80
        line([(x0, h + 20), (x0, 250)], 15)
        line([(x1, h + 20), (x1, 250)], 15)
        side = [(x0 + 80 * math.sin(t), 250 - 205 * t / (math.pi / 2) * (1 - 0.12 * math.sin(t * 2))) for t in np.linspace(0, math.pi / 2, 24)]
        o.polygon([(x0, h + 20)] + side + [(x0 + x1 - x, y) for x, y in side[::-1]] + [(x1, h + 20)], fill=255)
        line(side, 13)
        line([(x0 + x1 - x, y) for x, y in side], 13)
        for y in range(330, h + 60, 118):
            line([(x0, y), (mid, y - 56), (x1, y)], 3)
            line([(x0, y), (mid, y + 56), (x1, y)], 3)
    fe = arr(im.resize((w, h), Image.LANCZOS)) / 255

    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r = np.hypot(xx - cx, yy - cy)
    pts = rnd.random((1500, 2)) * [w + 80, h + 80] - 40
    dist, idx = cKDTree(pts).query(np.stack([xx.ravel(), yy.ravel()], 1), k=2)
    near, gap = idx[:, 0].reshape(h, w), (dist[:, 1] - dist[:, 0]).reshape(h, w)
    cols = np.array([(150, 10, 6), (96, 6, 5), (206, 34, 12), (58, 5, 5), (182, 96, 18), (122, 62, 12), (40, 62, 30), (26, 42, 24), (16, 12, 10), (226, 170, 70)], float)
    pick = rnd.choice(len(cols), len(pts), p=[0.22, 0.2, 0.08, 0.12, 0.08, 0.08, 0.08, 0.06, 0.06, 0.02])
    # Red inside the star's circle, whatever the rest.
    heart = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) < R * 0.56
    pick = np.where(heart & (pick > 3), rnd.integers(0, 3, len(pts)), pick)
    glass = cols[pick][near] * (0.7 + 0.5 * rnd.random(len(pts)))[near][..., None]
    glass *= (0.82 + noise(h, w, 26, 4) * 0.5)[..., None]
    glass *= (0.16 + 0.95 * np.exp(-(r / 400) ** 2))[..., None]
    glass += np.array([255, 150, 60.0])[None, None] * (np.exp(-(r / 80) ** 2) * 0.22)[..., None]
    glass *= (0.55 + 0.45 * np.clip(gap / 7, 0, 1))[..., None]
    glass = over(glass, np.array([5, 4, 4.0])[None, None], np.clip(1 - gap / 2.4, 0, 1))
    soot = np.clip(noise(h, w, 110, 4) * 1.2, 0, 1)
    glass *= (1 - soot * 0.55)[..., None]

    row = np.floor(yy / 62)
    bx = (xx + (row % 2) * 70) % 140
    joint = np.minimum.reduce([bx, 140 - bx, yy % 62, 62 - yy % 62])
    st, rel = marble(h, w, 1.0)
    sl, _ = light(np.clip(joint / 4, 0, 1) * 4 + rel * 2, 0.8, 0.4)
    stone = st * 0.26 * sl[..., None] * np.clip(0.4 + joint / 4, 0.4, 1)[..., None]
    stone += EMBER[None, None] * (np.exp(-abs(r - R) / 50.0) * 0.10)[..., None]
    rgb = over(stone, glass, arr(open_) / 255)

    li, sp = light(blur(fe * 255, 2.2) / 255 * 9 + noise(h, w, 6, 3) * 0.5, 1.0, 0.3)
    rgb = over(rgb, IRON[None, None] * 0.8 * li[..., None] + (sp * 40)[..., None], fe)
    # What has run down it.
    run = np.clip(noise(6, w, 22, 3)[0] * 2.2 - 0.6, 0, 1)
    ln = 160 + 320 * np.clip(noise(6, w, 30, 3)[1] + 0.3, 0, 1)
    drip = run[None, :] * np.clip((ln[None, :] - yy) / 30, 0, 1)
    rgb = over(rgb, np.array([64, 4, 3.0])[None, None], drip * 0.75)
    rgb *= 0.5
    save(solid(rgb, np.full((h, w), 255.0)), "window", jpg=90)


# The rail (PDA_Tabs down the right): a hymn board, its slots and the lit one; and the bar's cornice.

def own(n):
    """A generator of the image's own for make_grimoire.noise; returns the one it replaces."""
    was = make_grimoire.rng
    make_grimoire.rng = np.random.default_rng(n)
    return was


def nine(im, ins, down=True, along=True):
    """Asserts the stretched cells of a nine-slice are uniform (docs/themes.md, Nine-slice art): along it unless
    `along` is false, and down it unless `down` is false, for art drawn at the width or height it is shown."""
    l, t, r, b = ins
    px = np.asarray(im).astype(int)
    mid = px[:, l:px.shape[1] - r]
    assert not along or abs(mid - mid[:, :1]).max() <= 2, "top or bottom edge varies along it"
    mid = px[t:px.shape[0] - b]
    assert not down or abs(mid - mid[:1]).max() <= 2, "a side varies down it"


def quatrefoil(w, h, cx, cy, s, q, t):
    """A quatrefoil's outline, `t` pixels wide, as an L canvas w by h at SS: four lobes of radius `q` set `s` out
    from (cx, cy), as the wheel's seats are cut (seat)."""
    full, d = canvas(w, h)
    for ax, ay in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        x, y = cx + ax * s, cy + ay * s
        d.ellipse([(x - q) * SS, (y - q) * SS, (x + q) * SS, (y + q) * SS], fill=255)
    d.rectangle([(cx - s) * SS, (cy - s) * SS, (cx + s) * SS, (cy + s) * SS], fill=255)
    return ImageChops.subtract(full, full.filter(ImageFilter.MinFilter(int(t * SS) * 2 + 1)))


# The rail's geometry (pda_classes/widgets/tabs.txt): TAB_W by railText, inside the board's sides; and the rows'
# height on a 16:9 screen, where thirteen fit between the pediment and the plinth.
BOARD = dict(tab_w=172, text=1.3, side=18, top=120, bottom=48, row=70)
FACE = np.array([12, 14, 10.0])      # the board's face, black marble
GILT = np.array([196, 150, 72.0])


def board():
    """Behind the rail: a hymn board of black marble: a pointed pediment with a quatrefoil in a gilt
    roundel, stiles with a gilt bead on their inner edge, and a molded plinth. The board is the rail's width,
    so its pediment stands as drawn; every row between pediment and plinth is one row."""
    was = own(4111)
    B = BOARD
    w = round(B["tab_w"] * B["text"]) + B["side"] * 2
    # PDA_NineSlice clamps an inset to half the image: the face between the bands keeps each band under half.
    h = max(B["top"], B["bottom"]) * 2 + 1
    yy, xx = np.mgrid[0:h, 0:w].astype(float)

    # Stiles: marble veined down their length, so a row of them stretches; the face between them flat.
    tone, _ = marble(8, w, 0.5)
    stile = np.repeat(tone[3:4] * 0.45, h, axis=0)
    side = (xx < B["side"]) | (xx >= w - B["side"])
    rgb = np.where(side[..., None], stile, FACE)
    bead = (np.abs(xx - (B["side"] - 2.5)) < 1.2) | (np.abs(xx - (w - B["side"] + 1.5)) < 1.2)
    rgb = np.where(bead[..., None], GILT * 0.8, rgb)
    a = np.full((h, w), 255.0)

    # The pediment: a pointed arch over the board, ruled in gilt, its field black.
    top = Image.new("L", (w * SS, B["top"] * SS), 0)
    d = ImageDraw.Draw(top)
    pts = arch(w / 2, B["top"] + 6, w / 2, 1.0, -0.15, -1.55, 0.1)
    d.polygon([(x * SS, y * SS) for x, y in pts] + [(w * SS, B["top"] * SS), (0, B["top"] * SS)], fill=255)
    pm = arr(top.resize((w, B["top"]), Image.LANCZOS)) / 255
    inner = arr(top.filter(ImageFilter.MinFilter(9)).resize((w, B["top"]), Image.LANCZOS)) / 255
    ptone, _ = marble(B["top"], w, 0.5)
    prgb = np.where((inner > 0.5)[..., None], FACE, ptone * 0.45)
    rule = np.clip(pm - inner, 0, 1) * (inner < 0.98)
    prgb = over(prgb, GILT * 0.8, np.clip(rule * 3 - 1, 0, 1))
    rgb[:B["top"]] = over(np.zeros((B["top"], w, 3)), prgb, pm)
    a[:B["top"]] = pm * 255
    im = solid(rgb, a)

    # The roundel in the pediment: a gilt ring and a quatrefoil, as the wheel's seats are cut.
    cy, r0 = B["top"] * 0.56, 22
    m, d = canvas(w, B["top"])
    ring(d, w / 2, cy, r0, 3.2)
    m = ImageChops.lighter(m, quatrefoil(w, B["top"], w / 2, cy, 6.0, 7.5, 2.4))
    im.alpha_composite(shadow(metal(down(m, w, B["top"]), GILT, 1.2, 1.1, 0.06, 90), (1, 2), 2), (0, 0))

    # The plinth: two gilt fillets and a marble ledge.
    lo = h - B["bottom"]
    ledge = np.repeat(marble(B["bottom"], 8, 0.5)[0][:, 3:4] * 0.5, w, axis=1)
    py = np.arange(B["bottom"])[:, None] * np.ones((1, w))
    ledge = np.where(((np.abs(py - 4) < 1.2) | (np.abs(py - 13) < 1.0))[..., None], GILT * 0.75, ledge)
    ledge = ledge * np.where(py > 30, 0.75, 1.0)[..., None]
    im.paste(solid(ledge, np.full((B["bottom"], w), 255.0)), (0, lo))

    ins = (B["side"], B["top"], B["side"], B["bottom"])
    nine(im, ins, along=False)
    make_grimoire.rng = was
    save(im, "board9")
    print("   navArt=graphics/sanctum/board9.png,%d,%d,%d,%d" % ins)


def slot():
    """Each destination's slot in the board: a black groove between brass rails, a pin at each end; the open
    one's groove lit by candlelight, its rails bright. Every column between the pins is one column."""
    B = BOARD
    w, h = round(B["tab_w"] * B["text"]), B["row"]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    for name, on in (("slot9", False), ("slot9_on", True)):
        rgb = np.zeros((h, w, 3))
        a = np.zeros((h, w))
        groove = (yy >= 9) & (yy < h - 9) & (xx >= 4) & (xx < w - 4)
        across = np.clip(1 - np.abs(yy - h / 2) / (h / 2 - 9), 0, 1)
        fill = (EMBER * 0.35 + FLAME * 0.25 * across[..., None] ** 2) if on else (np.zeros((h, w, 3)) + np.array([4, 4, 3.0]))
        rgb = np.where(groove[..., None], fill, rgb)
        a = np.where(groove, 235, a)
        for y0 in (5, h - 9):
            rail = (yy >= y0) & (yy < y0 + 4) & (xx >= 2) & (xx < w - 2)
            tone = GILT * (1.2 if on else 0.55) * (1.15 - 0.25 * (yy - y0) / 4)[..., None]
            rgb = np.where(rail[..., None], tone, rgb)
            a = np.where(rail, 255, a)
        im = solid(rgb, a)
        m, d = canvas(w, h)
        for x in (7, w - 7):
            d.ellipse([(x - 3.2) * SS, (h / 2 - 3.2) * SS, (x + 3.2) * SS, (h / 2 + 3.2) * SS], fill=255)
        im.alpha_composite(metal(down(m, w, h), GILT * (1.1 if on else 0.7), 1.0, 1.0, 0.05, 80))
        ins = (14, h // 2, 14, h - h // 2)
        nine(im, ins, False)
        save(im, name)
        print("   %s=graphics/sanctum/%s.png,%d,%d,%d,%d" % (("railCellOnArt" if on else "railCellArt", name) + ins))


# The bar's geometry (pda_classes/widgets/bar.txt): the cornice's bands, the seat, the gap and the name at
# LABEL_PX by barText and textScale.
CORNICE = dict(top=10, bottom=12, end=44, icon=30, seat=1.6, gap=4, label=12.35, text=1.15, scale=1.25)


def cornice():
    """Under the bar: a cornice of green marble, a gilt fillet along each edge, and at each end a marble block
    with a gilt quatrefoil. It is the bar's height, so its ends draw at their size; every column between
    them is one column."""
    was = own(4112)
    C = CORNICE
    h = math.ceil(C["top"] + C["bottom"] + C["icon"] * C["seat"] + C["gap"] + C["label"] * C["text"] * C["scale"])
    w, e = 256, C["end"]
    py = np.arange(h, dtype=float)[:, None] * np.ones((1, w))
    tone = np.repeat(marble(h, 8, 0.5)[0][:, 3:4], w, axis=1)
    rgb = np.where(((py < C["top"]) | (py >= h - C["bottom"]))[..., None], tone * 0.55, FACE * 1.1)
    gilt = (np.abs(py - (C["top"] - 2)) < 1.0) | (np.abs(py - (h - C["bottom"] + 2)) < 1.0) | (np.abs(py - (h - 3)) < 0.8)
    rgb = np.where(gilt[..., None], GILT * 0.8, rgb)
    im = solid(rgb, np.full((h, w), 228.0))

    # The end blocks, marble, each with its quatrefoil.
    for x0 in (0, w - e):
        btone, bh = marble(h, e, 0.4)
        li, sp = light(bh * 0.6 + np.sin(np.clip(np.minimum(np.arange(e), e - 1 - np.arange(e)) / 5, 0, 1) * math.pi / 2)[None, :] * 3, 1.0, 0.4)
        block = solid(btone * 0.55 * li[..., None] + (sp * 30)[..., None], np.full((h, e), 255.0))
        m = quatrefoil(e, h, e / 2, h / 2, 5.5, 7.0, 2.2)
        block.alpha_composite(shadow(metal(down(m, e, h), GILT, 1.0, 1.0, 0.05, 90), (1, 1), 1.5))
        im.paste(block, (x0, 0))

    ins = (e, C["top"], e, C["bottom"])
    nine(im, ins, False)
    make_grimoire.rng = was
    save(im, "cornice9")
    print("   barStripArt=graphics/sanctum/cornice9.png,%d,%d,%d,%d" % ins)


ICONS = [
    ("pdaicon/csh_tab_results_s", 0xF043),     # droplet
    ("pdaicon/csh_tab_progress_s", 0xF06D),    # fire
    ("pdaicon/csh_tab_bestiary_s", 0xF54C),    # skull
    ("pdaicon/csh_tab_armory_s", 0xF66D),      # khanda
    ("pdaicon/csh_tab_equipment_s", 0xF0C3),   # flask
    ("pdaicon/csh_tab_skills_s", 0xF6B7),      # book-skull
    ("pdaicon/csh_tab_settings_s", 0xF717),    # spider
    ("pdaicon/csh_tab_save_s", 0xF52D),        # feather
    ("pdaicon/csh_tab_load_s", 0xF647),        # book-bible
    ("pdaicon/csh_tab_quit_s", 0xF52A),        # door-closed
    ("pdaicon/pda_tab_newgame_s", 0xF6D9),     # dungeon
    ("pdaicon/pda_tab_loadout_s", 0xF3ED),     # shield-halved
    ("pdaicon/pda_tab_map_s", 0xF06E),         # eye
    ("pdaicon/pda_tab_autosave_s", 0xF252),    # hourglass-half
    ("pdaicon/pda_tab_replaceui_s", 0xF630),   # masks-theater
    ("pda_tab_cards_s", 0xF520),               # crow
    ("grimoire/chronicle_s", 0xF70E),          # scroll
    ("grimoire/relics_s", 0xF084),             # key
    ("demo/demo_s", 0xF121),                   # code
]


def icons():
    """Bone, old, with what has got into the cuts."""
    for path, cp in ICONS:
        n, k = 80, 4
        m = Image.new("L", (n * k, n * k), 0)
        size = int(n * k * 0.60)
        f = ImageFont.truetype(FA, size)
        b = f.getbbox(chr(cp))
        f = ImageFont.truetype(FA, int(size * min(1.0, n * k * 0.72 / max(b[2] - b[0], b[3] - b[1]))))
        draw = ImageDraw.Draw(m)
        draw.text((n * k / 2, n * k / 2), chr(cp), font=f, fill=255, anchor="mm")
        im = metal(m.resize((n, n), Image.LANCZOS), np.array([206, 186, 146.0]), 1.8, 1.0, 0.22, 50)
        p = os.path.join(GFX, path + ".png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shadow(im, (1, 2), 2, 1.0).save(p, optimize=True)
    print(len(ICONS), "icons")


ALL = (ground, wheel, hub, rim, seat, pointer, corner, panel, rosary, emblem, window, icons, board, slot, cornice)

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if not want or fn.__name__ in want:
            fn()

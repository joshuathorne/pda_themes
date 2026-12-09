"""Generate the Charnel theme's images into graphics/charnel/.

Run: python tools/make_charnel.py [name...]     (default: every image)
Needs numpy and Pillow.

| Image | Role |
| ground.jpg | groundArt: a steel wall gone bad, dark where the page is read |
| plate.jpg, flesh.jpg | rotArt, rotArt2: the wall sound, and what is under it |
| splat.png | emblem |
| bar.png | barArt: cast pewter, which tiles across |
| panel9, button9, button9_on, row9 | panelArt, buttonArt, buttonOnArt, rowArt |
| skull1, skull2 | cursorArt, cursorArt2 |
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from make_grimoire import SS, blur, canvas, down, light, metal, noise, shadow, solid, spiral, stroke
from skulls import skull_mask

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "graphics", "charnel")

PEWTER = np.array([112, 112, 116.0])
BONE = np.array([158, 132, 92.0])
BLOOD = np.array([150, 8, 6.0])
FOOT_BAND = 124         # PDA_Layout.FOOT_BAND

rnd = np.random.default_rng(666)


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


def streaks(h, w, across, along, octaves=3):
    """Noise drawn out down the image."""
    a = noise(max(4, h // along), w, across, octaves)
    return arr(Image.fromarray(((a + 1) * 127).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 127 - 1


# Surfaces

def steel(h, w):
    """Painted wall plate: panels, seams, rivets, rust run down from them. RGB, about 0 to 130."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    pw, ph = 200, 225
    ox = (np.floor(yy / ph) % 2) * 0
    px, py = (xx + ox) % pw, yy % ph
    seam = np.minimum.reduce([px, pw - px, py, ph - py])
    inset = np.clip((seam - 2) / 3, 0, 1) * 3.5
    frame = np.clip((seam - 20) / 3, 0, 1) * np.clip((26 - seam) / 3 + 1, 0, 1)
    hgt = inset - np.exp(-((seam - 23) / 2.0) ** 2) * 2.4
    hgt += streaks(h, w, 3, 40) * 0.55 + noise(h, w, 4, 2) * 0.4 + noise(h, w, 90, 3) * 1.6
    # Rivets at each panel's corners and along its sides.
    for cx, cy in ((11, 11), (pw - 11, 11), (11, ph - 11), (pw - 11, ph - 11), (pw / 2, 11), (pw / 2, ph - 11), (11, ph / 2), (pw - 11, ph / 2)):
        d = np.hypot(px - cx, py - cy)
        hgt += np.sqrt(np.clip(1 - (d / 5.0) ** 2, 0, 1)) * 4
    li, sp = light(hgt, 0.9, 0.36)
    panel = np.floor(xx / pw) * 7.3 + np.floor(yy / ph) * 3.1
    tone = 0.9 + 0.2 * ((np.sin(panel * 12.9) * 43758.5) % 1)
    rgb = np.array([84, 83, 82.0])[None, None] * (li * tone * (0.94 + noise(h, w, 60, 4) * 0.22))[..., None] + (sp * 22)[..., None]
    # Rust, worst under the seams, and oil.
    rust = np.clip(noise(h, w, 70, 5, 0.6) * 1.8 + streaks(h, w, 7, 34) * 0.7 - 0.35 - np.clip((py - 26) / 190, 0, 1) * 0.5, 0, 1)
    rgb = over(rgb, np.array([74, 38, 22.0])[None, None] * (0.6 + 0.5 * li)[..., None], rust * 0.8)
    grime = np.clip(streaks(h, w, 11, 60) * 0.9 - 0.1, 0, 1)
    rgb *= (1 - grime * 0.45)[..., None]
    rgb *= np.clip(seam / 2.0, 0.25, 1)[..., None]
    return rgb


def meat(h, w):
    """Muscle, wet: warped fibres, fat, veins. RGB."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    wx, wy = noise(h, w, 260, 4) * 130, noise(h, w, 260, 4) * 130
    u, v = xx + wx, yy * 1.0 + wy
    ang = u * 0.55 + v * 0.83
    fibre = np.sin(ang / 7.5 + noise(h, w, 46, 3) * 4) * 0.5 + np.sin(ang / 19.0 + noise(h, w, 90, 3) * 5) * 0.9
    bulge = noise(h, w, 130, 4)
    hgt = fibre * 2.2 + bulge * 16 + noise(h, w, 8, 3) * 1.2
    li, sp = light(hgt, 0.75, 0.30)
    t = np.clip(0.5 + fibre * 0.16 + bulge * 0.55, 0, 1)[..., None]
    rgb = (np.array([40, 12, 8.0]) * (1 - t) + np.array([118, 60, 40.0]) * t) * (li * 0.95)[..., None]
    fat = np.clip(noise(h, w, 50, 4) * 2.4 - 0.95, 0, 1)
    rgb = over(rgb, np.array([150, 112, 82.0])[None, None] * li[..., None], fat * 0.5)
    vein = np.exp(-(noise(h, w, 120, 4) / 0.02) ** 2)
    rgb = over(rgb, np.array([46, 8, 14.0])[None, None], vein * 0.7)
    wet = np.clip(sp, 0, 1) ** 1.4
    rgb += (wet * 46)[..., None] * np.array([1.0, 0.86, 0.78])
    return rgb


def pipes(h, w, seed, bands):
    """Plumbing and wiring across bands of the image, with loose ends: an RGBA image."""
    r = np.random.default_rng(seed)
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    cast = Image.new("L", (w * S, h * S), 0)
    d, c = ImageDraw.Draw(im), ImageDraw.Draw(cast)
    tones = [np.array([128, 108, 72.0]), np.array([96, 78, 52.0]), np.array([104, 102, 98.0]), np.array([70, 40, 30.0])]

    def run(pts, wide, tone):
        p = [(x * S, y * S) for x, y in pts]
        c.line([(x + 5 * S, y + 7 * S) for x, y in p], fill=200, width=int(wide * S * 1.1), joint="curve")
        for k, f, dy in ((1.0, 0.16, 0), (0.80, 0.50, -0.04), (0.56, 0.85, -0.09), (0.26, 1.28, -0.15)):
            d.line([(x + dy * wide * S * 0.6, y + dy * wide * S) for x, y in p], fill=tuple(int(min(255, v * f)) for v in tone) + (255,),
                   width=max(1, int(wide * S * k)), joint="curve")

    def joint(x, y, wide, tone):
        run([(x - wide * 0.34, y), (x + wide * 0.34, y)], wide * 1.5, tone * 0.85)

    def wiggle(x, y, n, ang, bend):
        pts = [(x, y)]
        for _ in range(n):
            ang += (r.random() - 0.5) * bend
            x, y = x + 9 * math.cos(ang), y + 9 * math.sin(ang)
            pts.append((x, y))
        return pts

    for y0, y1 in bands:
        # Long runs, with offsets.
        for _ in range(int((y1 - y0) / 8)):
            y = y0 + (y1 - y0) * r.random()
            x, pts = -20.0, []
            while x < w + 40:
                pts.append((x, y))
                x += 60 + 260 * r.random()
                pts.append((x, y))
                if r.random() < 0.6:
                    s = (6 + 16 * r.random()) * r.choice([-1, 1])
                    if y0 < y + s < y1:
                        y += s
                        x += abs(s)
            tone, wide = tones[r.integers(len(tones))], 4.5 + 13 * r.random() ** 2
            run(pts, wide, tone)
            for px, py in pts[1:-1:3]:
                joint(px, py, wide, tone)
        # Boxes the runs go into.
        for _ in range(int(w / 190)):
            x, y = w * r.random(), y0 + (y1 - y0) * r.random()
            bw, bh = 26 + 50 * r.random(), 20 + 34 * r.random()
            c.rectangle([(x + 6) * S, (y + 8) * S, (x + bw + 8) * S, (y + bh + 10) * S], fill=210)
            for k, f in ((0, 0.2), (2, 0.75), (4, 0.5), (7, 0.16)):
                d.rectangle([(x + k) * S, (y + k) * S, (x + bw - k) * S, (y + bh - k) * S], fill=tuple(int(v * f) for v in tones[0]) + (255,))
            for q in range(3):
                run([(x + 10, y + 11 + q * 7), (x + bw - 10, y + 11 + q * 7)], 3, tones[2])
        # Risers between the runs.
        for _ in range(int(w / 70)):
            x, top = w * r.random(), y0 + (y1 - y0) * 0.4 * r.random()
            n_ = 1 + r.integers(4)
            for q in range(n_):
                run([(x + q * 9, top), (x + q * 9, y1 - 8 * r.random())], 6.5, tones[r.integers(2)])
        # Wires that leave it.
        for _ in range(int(w / 26)):
            x = w * r.random()
            up = r.random() < 0.5
            run(wiggle(x, y0 if up else y1, int(5 + 13 * r.random()), -math.pi / 2 if up else math.pi / 2, 0.9), 3.2 + 3.6 * r.random(), tones[r.integers(2)])
    im, cast = im.resize((w, h), Image.LANCZOS), cast.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.putalpha(cast)
    out.alpha_composite(im)
    return out


def flesh_sheet(h, w):
    rgb = meat(h, w)
    s = h / 900
    p = arr(pipes(h, w, 7, [(50 * s, 190 * s), (400 * s, 530 * s), (740 * s, 870 * s)]))
    return over(rgb, p[..., :3] * 0.95, p[..., 3] / 255)


def eaten(h, w, at, cell=150):
    """Where a plate is gone, 0 to 1 with hard edges; and how near its edge a point is."""
    f = noise(h, w, cell, 5, 0.52) + streaks(h, w, 46, 90) * 0.22
    gone = np.clip((f - at) / 0.012, 0, 1)
    return gone, f - at


# Images

def plate():
    rgb = steel(900, 1600)
    save(solid(rgb * 0.92, np.full((900, 1600), 255.0)), "plate", jpg=88)


def flesh():
    save(solid(flesh_sheet(900, 1600) * 0.95, np.full((900, 1600), 255.0)), "flesh", jpg=86)


def ground():
    """The wall by almost no light: sound and black behind the page, eaten away towards the edges."""
    h, w = 1080, 1920
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    st, fl = steel(h, w), flesh_sheet(h, w)

    far = np.maximum(abs(xx / w - 0.56) / 0.50, abs(yy / h - 0.46) / 0.56)
    f = noise(h, w, 150, 5, 0.54) * 0.9 + streaks(h, w, 46, 90) * 0.2 + np.clip(far - 0.62, 0, 1) * 1.15
    edge = f - 0.42
    gone = np.clip(edge / 0.014, 0, 1)

    lip = np.exp(-np.maximum(0, -edge) / 0.05) * (edge <= 0)
    st = over(st, np.array([40, 22, 14.0])[None, None], lip * 0.75)
    deep = np.clip(edge / 0.10, 0.25, 1)
    rgb = over(st, fl * deep[..., None], gone)

    read = np.clip(1 - (np.hypot((xx - w * 0.56) / (w * 0.50), (yy - h * 0.45) / (h * 0.60))), 0, 1)
    lamp = 0.52 - 0.40 * read ** 0.6
    lamp += 0.10 * np.exp(-((yy / h) / 0.10) ** 2) * (xx / w)
    rgb *= np.clip(lamp, 0.08, 1)[..., None]
    # The list's side is a column of shadow.
    rgb *= np.clip(0.42 + (xx / w - 0.10) * 3.2, 0.42, 1)[..., None]
    # Under the bar.
    rgb *= np.clip((h * 1.02 - yy) / 120, 0.3, 1)[..., None]
    rgb += rnd.normal(0, 0.8, (h, w, 1))
    save(solid(rgb, np.full((h, w), 255.0)), "ground", jpg=90)


def splat():
    """Blood thrown at the wall: a pool, spines, and drops flung off it."""
    n, S = 1000, 2
    r = np.random.default_rng(13)
    im = Image.new("L", (n * S, n * S), 0)
    d = ImageDraw.Draw(im)
    c = n / 2

    def blob(x, y, q, e=1.0, a=0.0):
        pts = []
        for k in range(40):
            t = k / 40 * 2 * math.pi
            px, py = q * e * math.cos(t), q * math.sin(t)
            pts.append(((x + px * math.cos(a) - py * math.sin(a)) * S, (y + px * math.sin(a) + py * math.cos(a)) * S))
        d.polygon(pts, fill=255)

    pts = []
    wob = noise(4, 720, 60, 4)[0]
    wob2 = noise(4, 720, 22, 3)[0]
    for k in range(720):
        t = k / 720 * 2 * math.pi
        edge = min(1.0, k / 60, (720 - k) / 60)
        q = 205 * (1 + (0.42 * wob[k] + 0.16 * wob2[k]) * edge)
        pts.append(((c + q * 1.18 * math.cos(t)) * S, (c + q * math.sin(t)) * S))
    d.polygon(pts, fill=255)
    for _ in range(120):
        t = r.random() * 2 * math.pi
        far = 215 + 250 * r.random() ** 1.8
        wide = 3 + 11 * r.random() ** 2
        x0, y0 = c + 150 * math.cos(t), c + 140 * math.sin(t)
        x1, y1 = c + far * 1.1 * math.cos(t), c + far * math.sin(t)
        nx, ny = -math.sin(t), math.cos(t)
        d.polygon([((x0 + nx * wide * 2) * S, (y0 + ny * wide * 2) * S), (x1 * S, y1 * S), ((x0 - nx * wide * 2) * S, (y0 - ny * wide * 2) * S)], fill=255)
        blob(x1, y1, wide * 0.8, 1.6 + r.random(), t)
        if r.random() < 0.6:
            f = far + 20 + 70 * r.random()
            blob(c + f * 1.1 * math.cos(t), c + f * math.sin(t), wide * (0.3 + 0.4 * r.random()), 1.0 + 1.6 * r.random(), t)
    for _ in range(520):
        t = r.random() * 2 * math.pi
        f = 190 + 290 * r.random() ** 0.8
        blob(c + f * 1.06 * math.cos(t), c + f * math.sin(t), 0.8 + 4.5 * r.random() ** 3, 1 + r.random(), t)
    # Runs.
    for _ in range(16):
        x = c + (r.random() - 0.5) * 420
        y = c + 90 + 60 * r.random()
        ln, wide = 90 + 240 * r.random(), 3 + 5 * r.random()
        d.polygon([((x - wide * 2) * S, (y - 20) * S), ((x - wide) * S, (y + ln) * S), ((x + wide) * S, (y + ln) * S), ((x + wide * 2) * S, (y - 20) * S)], fill=255)
        blob(x, y + ln, wide * 1.3, 1.0)
    m = arr(im.resize((n, n), Image.LANCZOS))
    m = np.clip((blur(m, 2.2) - 100) / 50, 0, 1)
    dry = np.clip(0.78 + noise(n, n, 60, 5) * 0.5 + noise(n, n, 5, 3) * 0.16, 0.25, 1)
    rim = np.clip(m - blur(m * 255, 5) / 255, 0, 1)
    rgb = BLOOD[None, None] * (0.75 + 0.55 * rim + noise(n, n, 80, 4) * 0.35)[..., None]
    save(solid(rgb, m * dry * 255), "splat")


def relief(hgt, base, spec=46, depth=0.9, ambient=0.28):
    h, w = hgt.shape
    li, sp = light(hgt, depth, ambient)
    patina = np.clip(0.78 + noise(h, w, 40, 4) * 0.3 + noise(h, w, 4, 2) * 0.10, 0.4, 1.2)
    return base[None, None] * (li * patina)[..., None] + (sp * spec)[..., None]


def bar():
    """The foot of the screen: cast pewter, moulded along its head and foot, round a black well that
    the figures stand in, with scrollwork just showing."""
    w, h = 372, FOOT_BAND
    S = SS
    im = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(im)
    c = w / 2
    for q in (-1, 1):
        def side(pts):
            return [(c + q * x, y) for x, y in pts]

        stroke(d, side(spiral(62, 74, 27, 3, 180, 1.6)), 5.5)
        stroke(d, side(spiral(112, 66, 19, 2.5, 0, -1.5)), 4.6)
        stroke(d, side(spiral(152, 84, 14, 2, 180, 1.4)), 4.0)
        stroke(d, side([(89, 70), (93, 100), (136, 102), (166, 72)]), 3.6)
        stroke(d, side([(36, 78), (48, 106), (92, 108)]), 3.6)
        for x, y, ang in ((97, 98, 60), (120, 100, 40), (60, 108, 20), (164, 66, -70)):
            leaf = [(x + t * 15 * math.cos(math.radians(ang)) + 4 * math.sin(t * 3), y - t * 15 * math.sin(math.radians(ang))) for t in np.linspace(0, 1, 9)]
            stroke(d, side(leaf), 4.4)
    m = arr(im.resize((w, h), Image.LANCZOS))
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    ground_ = noise(h, w, 4, 3) * 0.5

    def tiles(a):
        """Noise made to meet itself at the ends."""
        k = np.clip((xx - (w - 60)) / 60, 0, 1)
        return a * (1 - k) + np.roll(a, w - 60, 1) * k * 0 + a[:, ::-1] * k

    hgt = tiles(ground_) + blur(m, 1.5) / 255 * 9 + blur(m, 4) / 255 * 4
    for at, t, up in ((7, 6.5, 10), (h - 7, 6, 8)):
        hgt += np.sqrt(np.clip(1 - ((yy - at) / t) ** 2, 0, 1)) * up
    hgt -= np.exp(-((yy - 17) / 2.0) ** 2) * 3
    beads = np.hypot((xx % 12) - 6, yy - 26)
    hgt += np.sqrt(np.clip(1 - (beads / 4.2) ** 2, 0, 1)) * 4.5

    li, sp = light(hgt, 0.95, 0.22)
    patina = np.clip(0.86 + tiles(noise(h, w, 30, 4)) * 0.28, 0.5, 1.2)
    rgb = (PEWTER * 0.92)[None, None] * (li * patina)[..., None] + (sp * 60)[..., None]
    wall = np.clip((yy - 33) / 4, 0, 1) * np.clip((h - 15 - yy) / 4, 0, 1)
    rgb *= (1 - 0.80 * wall)[..., None]
    rgb *= np.clip(1.08 - yy / h * 0.35, 0, 1.1)[..., None]
    rgb[:2] *= 0.35
    save(solid(rgb, np.full((h, w), 255.0)), "bar")


def frame(n, thick, inner=None, base=PEWTER, rivets=True):
    """A square of cast frame, `thick` wide, on `inner` (RGBA) or nothing."""
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    e = np.minimum.reduce([xx, yy, n - 1 - xx, n - 1 - yy]) + 0.5
    hgt = np.sqrt(np.clip(1 - ((e - thick * 0.45) / (thick * 0.5)) ** 2, 0, 1)) * thick * 0.8
    if rivets:
        for cx in (thick + 1.5, n - thick - 2.5):
            for cy in (thick + 1.5, n - thick - 2.5):
                q = np.hypot(xx - cx, yy - cy)
                hgt = np.maximum(hgt, np.sqrt(np.clip(1 - (q / 4.2) ** 2, 0, 1)) * 5)
    li, sp = light(hgt, 1.0, 0.25)
    rgb = base[None, None] * (li * 0.85)[..., None] + (sp * 46)[..., None]
    a = np.clip((hgt > 0.15) * 255.0 + 0, 0, 255)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0)) if inner is None else inner
    fr = solid(rgb, np.where(e < thick, 255, a))
    out.alpha_composite(shadow(fr, (1, 1), 1.2, 0.9))
    # Edge cells stretch: all alike along the way they stretch.
    px = np.asarray(out).copy()
    at = n // 3
    px[:, at:n - at] = px[:, n // 2:n // 2 + 1]
    px[at:n - at] = px[n // 2:n // 2 + 1]
    return Image.fromarray(px, "RGBA")


def panels():
    save(frame(60, 5), "panel9")
    for name, tone in (("button9", (30, 30, 32)), ("button9_on", (96, 8, 6))):
        n = 60
        yy = np.linspace(1.25, 0.6, n)[:, None, None]
        face = np.broadcast_to(np.array(tone, float), (n, n, 3)) * yy
        im = solid(face, np.full((n, n), 255.0))
        # The face shades down, so only its width stretches: keep it flat between the insets.
        px = np.asarray(im).copy()
        px[20:40] = px[30:31]
        save(frame(n, 6, Image.fromarray(px, "RGBA"), PEWTER * (1.0 if "on" in name else 0.8), False), name)


def row():
    """The smear behind the open name: one pass of a dry brush."""
    w, h = 300, 60
    r = np.random.default_rng(3)
    lines = noise(h, 6, 3, 3)[:, 0]
    a = np.zeros((h, w))
    xx = np.arange(w).astype(float)
    for y in range(h):
        v = (y + 0.5) / h
        body = np.clip(1.1 - abs(v - 0.5) * 2.1 + lines[y] * 0.34, 0, 1)
        x0 = 8 + 46 * abs(lines[y]) + 34 * abs(v - 0.5) ** 1.5 * 2 + 5 * r.random()
        x1 = w - 10 - 78 * r.random() ** 1.6 - 40 * abs(v - 0.5)
        a[y] = body * np.clip((xx - x0) / 8, 0, 1) * np.clip((x1 - xx) / 16, 0, 1)
    a = blur(a * 255, 0.9) / 255
    a[:, 100:170] = a[:, 130:131]
    tone = np.clip(0.95 + lines * 0.35, 0.5, 1.3)[:, None]
    rgb = np.array([138, 6, 5.0])[None, None] * np.broadcast_to(tone, (h, w))[..., None]
    save(solid(rgb, a * 235), "row9")


def skulls():
    """The cursor: a skull of bone, its sockets dark, then lit."""
    w, h = 92, 100
    bone, hole = skull_mask(w, h)
    m, o = arr(bone.resize((w, h), Image.LANCZOS)), arr(hole.resize((w, h), Image.LANCZOS))
    hgt = blur(m, 9) / 255 * 30 + blur(m, 2.2) / 255 * 4 - blur(o, 2.0) / 255 * 11 + noise(h, w, 6, 4) * 1.2
    li, sp = light(hgt, 0.8, 0.28)
    stain = np.clip(noise(h, w, 22, 4) * 1.2, 0, 1)
    rgb = BONE[None, None] * (li * (0.92 + noise(h, w, 14, 4) * 0.28))[..., None] + (sp * 40)[..., None]
    rgb = over(rgb, np.array([84, 52, 30.0])[None, None] * li[..., None], stain * 0.6)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    rgb *= np.clip(1.15 - (yy / h - 0.3) * 0.7, 0.4, 1.1)[..., None]
    rgb *= (1 - o / 255 * 0.95)[..., None]
    for name, on in (("skull1", False), ("skull2", True)):
        out = rgb.copy()
        if on:
            for q in (-1, 1):
                e = np.hypot(xx - (w / 2 + q * 17.4), yy - 45.5)
                out += np.array([255, 24, 10.0])[None, None] * (np.exp(-(e / 4.2) ** 2) + 0.42 * np.exp(-(e / 10.0) ** 2))[..., None]
        save(shadow(solid(out, m), (2, 3), 3, 1.0), name)


ALL = (plate, flesh, ground, splat, bar, panels, row, skulls)

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if not want or fn.__name__ in want:
            fn()

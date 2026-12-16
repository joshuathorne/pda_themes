"""Generate the images of the themes made for two total conversions, into graphics/<theme>/.

Run: python tools/make_conversions.py [theme...]     (default: every theme)
Needs numpy and Pillow.

| Theme       | For          | Images |
| castle      | Wolfenstein  | ground.jpg (blue stone, sconces), panel9, button9, button9_on, nav9 (red menu field), icon9, row9 |
| wasteland   | Ashes        | ground.jpg (navy dark, grid, pixel blocks, scanlines), panel9 (box), buttons, ring (portrait ring) |

Castle's bleed is the Grimoire's blood sheet (make_grimoire.py, blood). Nothing here is taken from the games:
each image is drawn after what the game shows, in its colors.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from make_grimoire import blur, light, noise, shadow, solid

HERE = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.join(HERE, "..", "graphics")
SS = 4

rnd = np.random.default_rng(1992)


def save(im, theme, name, jpg=0):
    os.makedirs(os.path.join(GFX, theme), exist_ok=True)
    p = os.path.join(GFX, theme, name + (".jpg" if jpg else ".png"))
    if jpg:
        im.convert("RGB").save(p, quality=jpg)
    else:
        im.save(p, optimize=True)
    print("%-11s %-10s %4dx%-4d %7d bytes" % (theme, name, im.width, im.height, os.path.getsize(p)))


def opaque(rgb):
    h, w = rgb.shape[:2]
    return solid(rgb, np.full((h, w), 255.0))


def grid(h, w):
    return np.mgrid[0:h, 0:w].astype(float)


def mask(w, h, draw):
    """An L mask drawn at SS times the size by draw(d, k), brought down."""
    im = Image.new("L", (w * SS, h * SS), 0)
    draw(ImageDraw.Draw(im), SS)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float)


def reading(h, w, cx=0.56, cy=0.46, lit=0.52, dark=0.40):
    """The light a ground keeps: dimmest where the page is read, and under the foot's hints."""
    yy, xx = grid(h, w)
    read = np.clip(1 - np.hypot((xx - w * cx) / (w * 0.50), (yy - h * cy) / (h * 0.60)), 0, 1)
    lamp = lit - dark * read ** 0.6
    lamp *= np.clip((h * 1.02 - yy) / 140, 0.3, 1)
    return np.clip(lamp, 0.05, 1)[..., None]


def stretchable(im, ins):
    """Nine-slice: every edge cell alike along the way it stretches (docs/themes.md, Nine-slice art)."""
    px = np.asarray(im).copy()
    l, t, r, b = ins
    w, h = im.size
    px[:, l:w - r] = px[:, (l + w - r) // 2:(l + w - r) // 2 + 1]
    px[t:h - b] = px[(t + h - b) // 2:(t + h - b) // 2 + 1]
    return Image.fromarray(px, "RGBA")


def edges_even(im, ins):
    """Nine-slice whose center keeps its texture: only the edge strips are made alike along their stretch,
    so the center stretches with the box. Draw it near the size it shows at."""
    px = np.asarray(im).copy()
    l, t, r, b = ins
    w, h = im.size
    mx, my = (l + w - r) // 2, (t + h - b) // 2
    px[:t, l:w - r] = px[:t, mx:mx + 1]
    px[h - b:, l:w - r] = px[h - b:, mx:mx + 1]
    px[t:h - b, :l] = px[my:my + 1, :l]
    px[t:h - b, w - r:] = px[my:my + 1, w - r:]
    return Image.fromarray(px, "RGBA")


def bevel_frame(n, thick, base, rivets=0, rust=0.0, inner=None):
    """A square of raised frame `thick` wide, lit from the upper left; rivets in its corners."""
    yy, xx = grid(n, n)
    e = np.minimum.reduce([xx, yy, n - 1 - xx, n - 1 - yy]) + 0.5
    hgt = np.sqrt(np.clip(1 - ((e - thick * 0.45) / (thick * 0.5)) ** 2, 0, 1)) * thick * 0.8
    if rivets:
        for cx in (thick * 0.5, n - 1 - thick * 0.5):
            for cy in (thick * 0.5, n - 1 - thick * 0.5):
                q = np.hypot(xx - cx, yy - cy)
                hgt = np.maximum(hgt, np.sqrt(np.clip(1 - (q / rivets) ** 2, 0, 1)) * rivets * 1.3)
    li, sp = light(hgt + noise(n, n, 4, 3) * rust * 1.5, 1.0, 0.3)
    tone = 1 + noise(n, n, 6, 3) * rust
    rgb = np.array(base, float)[None, None] * (li * tone * 0.85)[..., None] + (sp * 40)[..., None]
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0)) if inner is None else inner
    out.alpha_composite(shadow(solid(rgb, np.where(e < thick, 255.0, 0.0)), (1, 1), 1.2, 0.9))
    at = max(thick + 4, int(rivets * 2) + 2)
    return stretchable(out, (at, at, at, at))


def face_button(n, top, bot, frame):
    """A button: a face shaded down, flat between its insets, in `frame`."""
    yy = np.linspace(0, 1, n)[:, None, None]
    face = np.array(top, float)[None, None] * (1 - yy) + np.array(bot, float)[None, None] * yy
    im = solid(np.broadcast_to(face, (n, n, 3)), np.full((n, n), 255.0))
    px = np.asarray(im).copy()
    px[n // 3:n - n // 3] = px[n // 2:n // 2 + 1]
    return frame(Image.fromarray(px, "RGBA"))


# Castle: Wolfenstein's blue stone and the red marble of its menus.

BLUE = np.array([44, 60, 176.0])
MORTAR = np.array([12, 14, 44.0])


def stones(h, w, row=96, seed=7, base=BLUE, mortar=MORTAR):
    """Blocks of stone in courses, each its own tone, cut with mortar."""
    r = np.random.default_rng(seed)
    hgt = np.zeros((h, w))
    tone = np.ones((h, w))
    y = -r.integers(0, row)
    while y < h:
        x = -r.integers(0, 160)
        rh = int(row * (0.85 + 0.3 * r.random()))
        while x < w:
            bw = int(row * (1.2 + 1.1 * r.random()))
            y0, y1, x0, x1 = max(0, y + 3), min(h, y + rh - 3), max(0, x + 3), min(w, x + bw - 3)
            if y1 > y0 and x1 > x0:
                hgt[y0:y1, x0:x1] = 1
                tone[y0:y1, x0:x1] = 0.78 + 0.36 * r.random()
            x += bw
        y += rh
    hgt = blur(hgt * 255, 2.5) / 255 * 6 + noise(h, w, 14, 4) * 0.8
    li, _ = light(hgt, 1.0, 0.35)
    rough = 1 + noise(h, w, 30, 5) * 0.25
    stone = base[None, None] * (tone * li * rough)[..., None]
    gap = np.clip(1 - blur(hgt * 40, 1.0) / 60, 0, 1)
    return stone * (1 - gap[..., None] * 0.2) + mortar[None, None] * gap[..., None] * 0.2


IRON = np.array([58, 56, 60.0])
FLAME = np.array([255, 170, 70.0])


def courses(h, w, row=96, seed=7):
    """Where stones end: each stone's height within it from 0 at its top to 1 at its foot."""
    r = np.random.default_rng(seed)
    down = np.zeros((h, w))
    y = -r.integers(0, row)
    while y < h:
        x = -r.integers(0, 160)
        rh = int(row * (0.85 + 0.3 * r.random()))
        ys = np.arange(max(0, y), min(h, y + rh))
        down[ys] = ((ys - y) / rh)[:, None]
        while x < w:
            # The same draws as stones(), so the courses line up with its blocks.
            bw = int(row * (1.2 + 1.1 * r.random()))
            if min(h, y + rh - 3) > max(0, y + 3) and min(w, x + bw - 3) > max(0, x + 3):
                r.random()
            x += bw
        y += rh
    return down


def cracks(h, w, r, n):
    """Hairline cracks wandering down the stone."""
    def draw(d, k):
        for _ in range(n):
            x, y = r.uniform(0, w), r.uniform(0, h)
            pts = [(x * k, y * k)]
            for _ in range(int(r.integers(5, 11))):
                x += r.normal(0, 9)
                y += r.uniform(6, 16)
                pts.append((x * k, y * k))
            d.line(pts, fill=255, width=int(1.6 * k))
    return mask(w, h, draw) / 255


def sconce(h, w, cx, cy, s=1.9):
    """An iron sconce on the wall with a flame in it: its mask and the flame's."""
    def iron(d, k):
        d.ellipse([(cx - 11 * s) * k, (cy + 26 * s) * k, (cx + 11 * s) * k, (cy + 48 * s) * k], fill=255)  # wall plate
        d.rectangle([(cx - 3 * s) * k, (cy + 8 * s) * k, (cx + 3 * s) * k, (cy + 38 * s) * k], fill=255)  # arm
        d.polygon([((cx - 17 * s) * k, (cy - 2 * s) * k), ((cx + 17 * s) * k, (cy - 2 * s) * k),
                   ((cx + 7 * s) * k, (cy + 10 * s) * k), ((cx - 7 * s) * k, (cy + 10 * s) * k)], fill=255)  # cup
    def fire(d, k):
        d.polygon([((cx - 10 * s) * k, (cy - 2 * s) * k), ((cx - 4 * s) * k, (cy - 22 * s) * k), (cx * k, (cy - 38 * s) * k),
                   ((cx + 5 * s) * k, (cy - 20 * s) * k), ((cx + 10 * s) * k, (cy - 2 * s) * k)], fill=255)
    m = mask(w, h, iron) / 255
    f = blur(mask(w, h, fire), 2.5) / 255
    return m, f


def castle_ground():
    h, w = 1080, 1920
    r = np.random.default_rng(1939)
    yy, xx = grid(h, w)

    # Each stone lit at its head and grimed at its foot; cracks in some.
    down = courses(h, w)
    rgb = stones(h, w) * (1.06 - 0.22 * down ** 2)[..., None]
    rgb *= (1 - cracks(h, w, r, 26) * 0.55)[..., None]

    # The ceiling falls into shadow.
    rgb *= np.clip(0.55 + yy / (h * 0.35), 0.55, 1)[..., None]
    rgb = rgb * reading(h, w, lit=0.50, dark=0.36)

    # Two iron sconces, their flames, and the warm light they throw on the stone round them.
    for cx, cy in ((w * 0.29, h * 0.095), (w * 0.965, h * 0.095)):
        m, f = sconce(h, w, cx, cy, 1.6)
        pool = np.exp(-(((xx - cx) / 300) ** 2 + ((yy - cy + 30) / 340) ** 2))
        rgb = rgb * (1 + pool[..., None] * 1.4) + FLAME[None, None] * pool[..., None] * 0.22
        li, sp = light(blur(m * 255, 1.5) / 255 * 4 + noise(h, w, 3, 2) * 0.4, 1.0, 0.4)
        lit_iron = IRON[None, None] * li[..., None] * (0.35 + pool[..., None] * 0.8) + (sp * 45)[..., None]
        rgb = rgb * (1 - m[..., None] * 0.95) + lit_iron * m[..., None] * 0.95
        glow = blur(f * 255, 14.0) / 255
        rgb = rgb + np.array([255, 120, 30.0])[None, None] * glow[..., None] * 0.6
        core = np.clip(f * 1.6 - 0.5, 0, 1) * np.clip((yy - (cy - 38 * 1.6)) / (40 * 1.6), 0, 1)
        flame = np.array([235, 90, 24.0])[None, None] * (1 - core[..., None]) + np.array([255, 236, 170.0])[None, None] * core[..., None]
        rgb = rgb * (1 - f[..., None]) + flame * f[..., None]

    rgb += rnd.normal(0, 0.8, (h, w, 1))
    save(opaque(rgb), "castle", "ground", jpg=90)


def brackets(n, arm=26, t=6.0):
    """Iron corner brackets, an L in each corner of a square with a rivet at its bend: RGBA."""
    def draw(d, k):
        for cx, sx in ((1.5, 1), (n - 1.5, -1)):
            for cy, sy in ((1.5, 1), (n - 1.5, -1)):
                d.polygon([(cx * k, cy * k), ((cx + sx * arm) * k, cy * k), ((cx + sx * arm) * k, (cy + sy * t) * k),
                           ((cx + sx * t) * k, (cy + sy * t) * k), ((cx + sx * t) * k, (cy + sy * arm) * k),
                           (cx * k, (cy + sy * arm) * k)], fill=255)
    m = mask(n, n, draw)
    yy, xx = grid(n, n)
    hgt = blur(m, 1.0) / 255 * 2.5
    for cx in (1.5 + t * 0.5, n - 1.5 - t * 0.5):
        for cy in (1.5 + t * 0.5, n - 1.5 - t * 0.5):
            q = np.hypot(xx - cx, yy - cy)
            hgt = np.maximum(hgt, np.sqrt(np.clip(1 - (q / (t * 0.62)) ** 2, 0, 1)) * t * 0.9)
    li, sp = light(hgt + noise(n, n, 3, 2) * 0.5, 1.0, 0.35)
    rgb = IRON[None, None] * li[..., None] * 1.5 + (sp * 90)[..., None]
    return solid(rgb, np.maximum(m, (hgt > t * 0.5) * 255.0))


def castle_panels():
    frame = bevel_frame(90, 6, (150, 22, 14))
    frame.alpha_composite(shadow(brackets(90), (2, 2), 1.5, 0.85))
    save(stretchable(frame, (32, 32, 32, 32)), "castle", "panel9")
    frame = lambda im: bevel_frame(60, 6, (110, 14, 10), inner=im)
    save(face_button(60, (120, 16, 10), (70, 8, 6), frame), "castle", "button9")
    frame = lambda im: bevel_frame(60, 6, (236, 180, 40), inner=im)
    save(face_button(60, (196, 28, 18), (128, 14, 10), frame), "castle", "button9_on")


def castle_nav():
    """The navigation's box, as Wolfenstein's menus set their choices: red noise with darker veins in a
    dark bevel; frames for each destination's icon; and the band under the open one."""
    r = np.random.default_rng(1945)
    w, h, ins = 460, 960, 14
    yy, xx = grid(h, w)
    field = np.array([196, 8, 6.0])[None, None] * (0.80 + r.random((h, w)) * 0.32)[..., None]
    v = np.abs(np.sin((xx * 0.010 + yy * 0.003) * 6 + noise(h, w, 110, 3) * 6))
    veins = np.clip(1 - v / 0.09, 0, 1) * 0.6
    field = field * (1 - veins[..., None]) + np.array([255, 46, 30.0])[None, None] * veins[..., None]
    e = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy])
    field = np.where((e < 4)[..., None], np.array([40, 2, 1.0])[None, None], field)
    hi = (e >= 4) & (e < 6) & ((xx < w * 0.5) & (yy < h * 0.5))
    field = np.where(hi[..., None], np.array([210, 40, 26.0])[None, None], field)
    save(edges_even(opaque(field), (ins, ins, ins, ins)), "castle", "nav9")

    n, t = 40, 3
    yy, xx = grid(n, n)
    e = np.minimum.reduce([xx, yy, n - 1 - xx, n - 1 - yy])
    rgb = np.where((e < t)[..., None], np.array([8, 8, 10.0])[None, None], np.array([16, 22, 70.0])[None, None])
    rgb = np.where(((e >= t) & (e < t + 1))[..., None], np.array([40, 52, 140.0])[None, None], rgb)
    save(stretchable(opaque(rgb), (6, 6, 6, 6)), "castle", "icon9")

    w, h = 300, 40
    yy, xx = grid(h, w)
    a = np.full((h, w), 120.0)
    a = np.where((yy < 2) | (yy >= h - 2), 200.0, a)
    save(stretchable(solid(np.zeros((h, w, 3)), a), (6, 6, 6, 6)), "castle", "row9")


# Wasteland: an olive dark, a transmission's navy panels and hairlines, its bracket.



def wasteland_ground():
    """The dark: near-black navy, the grid behind a portrait, a face broken into pixel blocks as
    its title breaks one, and scanlines."""
    h, w = 1080, 1920
    yy, xx = grid(h, w)
    r = np.random.default_rng(89)
    rgb = np.broadcast_to(np.array([9, 9, 15.0]), (h, w, 3)) * (1 + noise(h, w, 220, 4) * 0.4)[..., None]
    lines = ((xx % 96) < 1.2) | ((yy % 96) < 1.2)
    rgb = rgb + np.array([20, 34, 52.0])[None, None] * lines[..., None] * 0.6
    blocks = np.zeros((h, w))
    cx, cy = w * 0.74, h * 0.46
    for _ in range(140):
        bw, bh = int(12 + 70 * r.random() ** 2), int(8 + 40 * r.random() ** 2)
        x = int(cx + r.normal(0, 150)); y = int(cy + r.normal(0, 220))
        blocks[max(0, y):max(0, y + bh), max(0, x):max(0, x + bw)] = 0.2 + 0.8 * r.random()
    rgb = rgb + np.array([120, 130, 150.0])[None, None] * blocks[..., None] * 0.18
    rgb *= (0.84 + 0.16 * (yy % 4 < 2))[..., None]
    rgb *= reading(h, w, lit=0.95, dark=0.40)
    rgb += rnd.normal(0, 1.2, (h, w, 1))
    save(opaque(rgb), "wasteland", "ground", jpg=90)


def wasteland_panels():
    """Its boxes: flat navy-black, a lighter line along the head."""
    n = 48
    yy, xx = grid(n, n)
    rgb = np.broadcast_to(np.array([24, 22, 34.0]), (n, n, 3)).copy()
    rgb[yy < 2] = np.array([52, 50, 72.0])
    save(stretchable(solid(rgb, np.full((n, n), 236.0)), (6, 6, 6, 6)), "wasteland", "panel9")
    for name, face, edge in (("button9", (30, 28, 42), (52, 50, 72)), ("button9_on", (40, 32, 30), (232, 150, 52))):
        rgb = np.broadcast_to(np.array(face, float), (n, n, 3)).copy()
        e = np.minimum.reduce([xx, yy, n - 1 - xx, n - 1 - yy])
        rgb[e < 2] = np.array(edge, float)
        save(stretchable(solid(rgb, np.full((n, n), 245.0)), (6, 6, 6, 6)), "wasteland", name)


def wasteland_ring():
    """The ring a portrait sits in: lavender blue, glowing, open in the middle."""
    n = 96
    yy, xx = grid(n, n)
    d = np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5)
    ring = np.clip(1 - np.abs(d - 40) / 3.0, 0, 1)
    glow = np.exp(-((d - 40) / 6.0) ** 2) * 0.55
    a = np.clip(ring + glow, 0, 1) * 255
    rgb = np.array([140, 150, 250.0])[None, None] * np.ones((n, n, 1))
    rgb = rgb + (np.array([255, 255, 255.0]) - rgb) * (ring[..., None] * 0.35)
    save(solid(rgb, a), "wasteland", "ring")


THEMES = {
    "castle": (castle_ground, castle_panels, castle_nav),
    "wasteland": (wasteland_ground, wasteland_panels, wasteland_ring),
}


def main():
    want = sys.argv[1:] or list(THEMES)
    for t in want:
        if t not in THEMES:
            sys.exit("unknown theme %s: %s" % (t, ", ".join(THEMES)))
        for f in THEMES[t]:
            f()


if __name__ == "__main__":
    main()

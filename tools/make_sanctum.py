"""Generate The Dark Sanctum theme's images into graphics/sanctum/, and its icons.

Run: python tools/make_sanctum.py [name...]     (default: every image)
Needs numpy, scipy and Pillow.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
from scipy.ndimage import gaussian_filter

from make_grimoire import FA, metal, shadow

HERE = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.join(HERE, "..", "graphics")
OUT = os.path.join(GFX, "sanctum")


def save(im, name, jpg=0):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name + (".jpg" if jpg else ".png"))
    if jpg:
        im.convert("RGB").save(p, quality=jpg)
    else:
        im.save(p, optimize=True)
    print("%-12s %4dx%-4d %7d bytes" % (name, im.width, im.height, os.path.getsize(p)))


def ground():
    """A nave in near-darkness from the back pews: one candle on a far altar, a cold lancet above it, the stone
    paler where a crucifix hung, a still congregation dark against the light, and one of them turned to face you."""
    W, H = 1920, 1080
    VX, VY = 960.0, 455.0     # vanishing point: eye level, a little above the middle
    F = 900.0                 # focal length in pixels
    EYE = 1.6                 # metres from the floor to the eye
    rng = np.random.default_rng(666)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    rgb = np.zeros((H, W, 3))

    def proj(x, y, z):
        """World (x right, y down from the eye, z ahead) to screen."""
        return VX + x * F / z, VY + y * F / z

    def nblur(a, r):
        if a.ndim == 3:
            return np.stack([nblur(a[..., i], r) for i in range(3)], -1)
        return gaussian_filter(a, float(r))

    def noise(cell, octaves=4, gain=0.55):
        out = np.zeros((H, W))
        amp, tot = 1.0, 0.0
        for _ in range(octaves):
            gh, gw = max(2, int(H / cell) + 2), max(2, int(W / cell) + 2)
            g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
            out += (np.asarray(g.resize((W, H), Image.BICUBIC)).astype(float) / 127.5 - 1) * amp
            tot += amp
            amp *= gain
            cell = max(1.5, cell / 2)
        return out / tot

    def paint(mask, color, alpha=1.0):
        nonlocal rgb
        k = (np.clip(mask, 0, 1) * alpha)[..., None]
        rgb = rgb * (1 - k) + np.asarray(color, float) * k

    def rect(x0, y0, x1, y1, soft=0.8):
        """A soft-edged screen rectangle."""
        return (np.clip((xx - x0) / soft + 0.5, 0, 1) * np.clip((x1 - xx) / soft + 0.5, 0, 1)
                * np.clip((yy - y0) / soft + 0.5, 0, 1) * np.clip((y1 - yy) / soft + 0.5, 0, 1))

    def ellipse(cx, cy, rx, ry, soft=1.0):
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        return np.clip((1 - d) * min(rx, ry) / soft + 0.5, 0, 1)

    CANDLE = np.array([255, 168, 88.0])
    COLD = np.array([92, 104, 122.0])

    # Light: the altar candle and the window, as screen-space falloff fields reused by everything lit.
    ALTAR_Z = 12.0
    cx, cy = proj(0.35, EYE - 1.18, ALTAR_Z)          # the flame
    wx0, wy0 = proj(-0.75, -7.2, ALTAR_Z + 1.5)        # the window's corners on the back wall
    wx1, wy1 = proj(0.75, -2.6, ALTAR_Z + 1.5)

    warm = np.exp(-np.hypot(xx - cx, (yy - cy) * 1.15) / 300.0)            # candle falloff on screen
    cold = np.exp(-np.hypot((xx - (wx0 + wx1) / 2) / 1.6, yy - (wy0 + wy1) / 2) / 260.0)

    stone = noise(60, 5) * 0.5 + noise(9, 2) * 0.25

    # The back wall: dark stone where the candle and the window reach it, fading into the dark at its edges.
    bx0, by0 = proj(-7, -11, ALTAR_Z + 1.5)
    bx1, by1 = proj(7, EYE, ALTAR_Z + 1.5)
    wall = rect(bx0, by0, bx1, by1, 2) * np.clip(1 - np.abs(xx - VX) / (bx1 - VX), 0, 1) ** 0.7
    tone = (0.9 + stone)[..., None]
    paint(wall, (CANDLE * warm[..., None] * 0.20 + COLD * cold[..., None] * 0.08 + 3) * tone)

    # The window: a tall lancet in two lights under a pointed head, cold and faint, its glass dirty.
    lw = (wx1 - wx0) / 2
    lx = (wx0 + wx1) / 2
    head_y = wy0 + lw * 1.65
    arch = (yy < head_y) & ((xx - (lx + lw * 0.7)) ** 2 + (yy - head_y) ** 2 < (lw * 1.7) ** 2) \
        & ((xx - (lx - lw * 0.7)) ** 2 + (yy - head_y) ** 2 < (lw * 1.7) ** 2)
    pane = np.clip(rect(wx0, head_y, wx1, wy1, 1.0) + arch, 0, 1)
    glass = 0.35 + 0.65 * np.clip(noise(10, 3) * 0.8 + 0.45, 0, 1) * np.clip((yy - wy0) / (wy1 - wy0) * 0.6 + 0.4, 0, 1)
    mull = (np.abs(xx - lx) < 1.0) | (np.abs((yy - head_y) % ((wy1 - head_y) / 4)) < 0.7)
    paint(pane * glass * (~mull), COLD * 0.42, 0.9)

    # Where a crucifix hung above the altar: the stone paler in its shape, two stains run down from the nails.
    gx0, gy0 = proj(-0.08, -2.15, ALTAR_Z + 1.4)
    gx1, gy1 = proj(0.08, -0.2, ALTAR_Z + 1.4)
    hx0, hy0 = proj(-0.55, -1.7, ALTAR_Z + 1.4)
    hx1, hy1 = proj(0.55, -1.55, ALTAR_Z + 1.4)
    ghost = np.clip(rect(gx0, gy0, gx1, gy1, 0.6) + rect(hx0, hy0, hx1, hy1, 0.6), 0, 1)
    paint(ghost, CANDLE * 0.13 + 8, 0.5)
    for sx in (hx0 + 1, hx1 - 1):
        paint(rect(sx - 0.5, hy1, sx + 0.5, hy1 + 8 + rng.random() * 6, 0.5), (36, 7, 5), 0.6)

    # The altar: a stone table under a cloth that was white, its front in shadow, something dark run down it.
    ax0, ay0 = proj(-1.25, EYE - 1.05, ALTAR_Z)
    ax1, ay1 = proj(1.25, EYE, ALTAR_Z)
    paint(rect(ax0, ay0, ax1, ay1, 0.8), (10, 8, 7))
    paint(rect(ax0 - 1, ay0 - 1.0, ax1 + 1, ay0 + 1.2, 0.6), (110, 94, 76), 0.85)
    paint(rect(ax0 + 9, ay0 + 1.2, ax0 + 11, ay1 - 4, 0.6), (40, 5, 4), 0.85)

    # The candle: a short stub and its flame.
    cx0, cy0 = proj(0.30, EYE - 1.17, ALTAR_Z)
    cx1, cy1 = proj(0.40, EYE - 1.05, ALTAR_Z)
    paint(rect(cx0, cy0, cx1, cy1, 0.4), (150, 132, 104))
    paint(ellipse(cx, cy - 1.5, 1.3, 3.2, 0.6), (255, 236, 190))

    # The floor: worn stone, lit only down the aisle toward the altar.
    fl = (yy > VY) & (yy < H)
    zf = np.where(fl, EYE * F / np.maximum(yy - VY, 1e-3), 1e9)
    xf = (xx - VX) * zf / F
    lit = np.exp(-np.hypot(xf * 0.9, (zf - ALTAR_Z) * 0.55) / 1.6) * 0.8 + 0.008
    grain = 0.75 + (noise(40, 4) * 0.35 + noise(6, 2) * 0.2)
    paint(fl * (zf < ALTAR_Z), (CANDLE * lit[..., None] * 0.26 + 2) * grain[..., None])

    # The piers down both sides, their inner edges touched by the altar's light, lost upward in the dark.
    for z in (3.0, 5.5, 8.0, 10.5, 13.0):
        for side in (-1, 1):
            x_in, x_out = side * 5.0, side * 5.9
            px0, py0 = proj(min(x_in, x_out), -9.0, z)
            px1, py1 = proj(max(x_in, x_out), EYE, z)
            face = rect(px0, py0, px1, py1, 1.0)
            rim = np.exp(-np.abs(xx - (px1 if side < 0 else px0)) / 1.6) * face
            glow = 0.05 + 0.95 * np.exp(-(ALTAR_Z - z) / 8.0)
            fade = np.clip((yy - py0) / max(1.0, (py1 - py0)) * 1.6 - 0.35, 0, 1)
            paint(face, (3, 3, 3))
            paint(rim * fade, CANDLE * 0.22 * glow, 1.0)


    # Pews and the congregation, far to near. A pew shows as its top edge where the light reaches it; the people
    # sit with their backs to you, dark against the light beyond them, the light catching only the tops of their heads.
    def figure(px, pz, bow, seat_top):
        hx, hy = proj(px, EYE - 1.30 + bow, pz)
        r = 0.105 * F / pz
        sx, sy = proj(px, EYE - 1.06, pz)
        sw = 0.23 * F / pz
        head = ellipse(hx, hy, r * 0.92, r * 1.15, 0.6)
        neck = rect(hx - r * 0.38, hy, hx + r * 0.38, sy, 0.6)
        shoulders = ellipse(sx, sy + sw * 0.55, sw, sw * 0.68, 0.6) * (yy < seat_top + 1)
        return np.clip(head + neck + shoulders, 0, 1), hx, hy, r


    rows = np.round(np.arange(10.6, 2.2, -1.05), 2)
    seats = []
    for z in rows:
        for side in (-1, 1):
            if z > 3.6:
                for seat in np.arange(1.4, 4.4, 0.6):
                    if rng.random() < 0.22 + 0.3 * np.exp(-(ALTAR_Z - z) / 7.0):
                        seats.append((z, side * (seat + rng.normal(0, 0.05)), rng.normal(0.04, 0.04)))

    TURNED = (float(rows[np.argmin(np.abs(rows - 4.7))]), -2.15)
    for z in rows:
        glow = np.exp(-(ALTAR_Z - z) / 7.0)
        for side in (-1, 1):
            x_in, x_out = side * 0.95, side * 4.6
            qx0, qy0 = proj(min(x_in, x_out), EYE - 1.0, z)
            qx1, qy1 = proj(max(x_in, x_out), EYE - 0.45, z)
            paint(rect(qx0, qy0, qx1, qy1, 0.7), (3, 3, 3))
            edge = rect(qx0, qy0 - 0.5, qx1, qy0 + 0.7, 0.5) * np.clip(warm * 3.0 + 0.05, 0, 1)
            paint(edge, CANDLE * (0.04 + 0.30 * glow), 0.8)
            end_x = qx1 if side < 0 else qx0
            paint(rect(end_x - 1.2, qy0, end_x + 1.2, qy1, 0.5), CANDLE * 0.05 * glow + 2, 0.8)
        for (pz, px, bow) in [s for s in seats if s[0] == z]:
            top = proj(0, EYE - 1.0, pz)[1]
            body, hx, hy, r = figure(px, pz, bow, top)
            paint(body, (3, 2, 2))
            crown = np.clip(body - np.roll(body, int(max(1, r * 0.12)), axis=0), 0, 1)
            lit_here = float(warm[int(np.clip(hy, 0, H - 1)), int(np.clip(hx, 0, W - 1))])
            paint(crown, CANDLE * (0.03 + 0.5 * glow) * min(1.0, lit_here * 6 + 0.1), 0.8)
        if abs(z - TURNED[0]) < 0.01:
            top = proj(0, EYE - 1.0, z)[1]
            body, fx, fy, fr = figure(TURNED[1], z, 0.0, top)
            paint(body, (3, 2, 2))
            face = ellipse(fx, fy + fr * 0.12, fr * 0.66, fr * 0.9, 1.4)
            paint(face, (30, 30, 33), 0.7)
            for ex in (-0.3, 0.3):
                paint(ellipse(fx + ex * fr, fy, fr * 0.16, fr * 0.12, 0.7), (2, 2, 2), 0.95)

    # Haze: the candle and the window light the air a little.
    rgb += CANDLE * (np.exp(-np.hypot(xx - cx, yy - cy) / 60.0) * 0.20)[..., None]
    rgb += CANDLE * (warm * 0.06)[..., None]
    shaft = np.clip(1 - np.abs((xx - lx) - (yy - wy1) * 0.35) / (lw * 2.2), 0, 1) * (yy > wy1) * np.exp(-(yy - wy1) / 260.0)
    rgb += COLD * (shaft * 0.05)[..., None]

    # Darker where the page is read and toward the edges; grain over all of it.
    vig = np.clip(1.0 - (np.hypot((xx - VX) / (W * 0.62), (yy - VY) / (H * 0.70)) ** 2.2) * 0.85, 0.08, 1)
    rgb *= vig[..., None]
    rgb = nblur(rgb, 0.6)
    rgb += rng.normal(0, 2.2, (H, W))[..., None]
    rgb = np.clip(rgb, 0, 255)

    save(Image.fromarray(rgb.astype(np.uint8)), "ground", 90)


def shadow_sheet():
    """Between pages a shadow passes down the screen (bleedArt): near-black, opaque from BODY[0] to BODY[1] of its
    height (PDA_Turn), its leading and trailing edges smoke."""
    w, h = 896, 1568
    BODY = (0.22, 0.74)
    r = np.random.default_rng(1666)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)

    def field(cell, octaves=5):
        out = np.zeros((h, w))
        amp, tot = 1.0, 0.0
        for _ in range(octaves):
            gh, gw = max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)
            g = Image.fromarray((r.random((gh, gw)) * 255).astype(np.uint8))
            out += (np.asarray(g.resize((w, h), Image.BICUBIC)).astype(float) / 127.5 - 1) * amp
            tot += amp
            amp *= 0.55
            cell = max(1.5, cell / 2)
        return out / tot

    # The bleed draws the sheet in columns that shear it (pda widgets/turn.txt Bleed), so it carries no texture,
    # and its body is wholly opaque: anything inside it would shear into chevrons, and the page would show through.
    y = yy / h
    smoke = field(140) * 0.5 + field(40, 3) * 0.2
    lead = np.clip((y - (BODY[0] - 0.19)) / 0.17 + smoke * 0.35, 0, 1)
    trail = np.clip(((BODY[1] + 0.22) - y) / 0.20 + smoke * 0.35, 0, 1)
    a = np.clip(lead * trail, 0, 1) ** 1.4
    a[(y >= BODY[0]) & (y <= BODY[1])] = 1.0
    rgb = np.zeros((h, w, 3)) + np.array([5, 4, 4.0])
    im = np.dstack([rgb, np.clip(a * 255, 0, 255)]).astype(np.uint8)
    save(Image.fromarray(im, "RGBA"), "shadow")


def picture():
    """The demo's theme grid shows the altar from the nave: its candle and the heads before it, a little lifted."""
    im = Image.open(os.path.join(OUT, "ground.jpg")).convert("RGB")
    cx, cy, half = 960, 440, 230
    crop = im.crop((cx - half, cy - half, cx + half, cy + half)).resize((256, 256), Image.LANCZOS)
    save(ImageEnhance.Brightness(crop).enhance(1.8), "altar")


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


ALL = (ground, shadow_sheet, picture, icons)

if __name__ == "__main__":
    want = sys.argv[1:]
    for fn in ALL:
        if not want or fn.__name__ in want:
            fn()

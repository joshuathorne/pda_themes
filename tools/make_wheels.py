"""Generate the wheels of Charnel, Castle and Codec (the PDA's wheel art slots) into graphics/<theme>/.

Run: python tools/make_wheels.py [theme...]     (default: every theme)
Needs numpy and Pillow, and VT323 in FONTS (tools/fetch_fonts.py).

| Theme   | Edge  | The wheel                                                                        |
| charnel | right | a flesh gear: rusted plate, a ring of meat, saw teeth that turn, bolt seats, a meat hook |
| castle  | right | a war table: blue stone, an iron band with rivets that turn, shield seats, a sword |
| codec   | left  | a radio tuner: navy field, an LCD strip, a frequency scale by the hub that turns, a needle |

One pixel is a design unit. The wheel's geometry is the PDA's (make_grimoire.py, WHEEL): still art starts at
the screen's edge with the centre off it; turning art centres on the centre. Each theme draws from a
generator of its own, so one made alone matches a full run.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import make_grimoire as mg
from make_grimoire import FONTS, IRON, WHEEL, band, blur, light, polar, solid

HERE = os.path.dirname(os.path.abspath(__file__))
GFX = os.path.join(HERE, "..", "graphics")

CX, RIM = WHEEL["cx"], WHEEL["rim"]
SEAT, HUB, LABEL_OUT = 532, 222, 486
TROUGH = (SEAT - 32, SEAT + 34)
W, H = WHEEL["strip"] + 30, RIM * 2 + 48


def seed(n):
    mg.rng = np.random.default_rng(n)


def noise(h, w, cell, octaves=3):
    return mg.noise(h, w, cell, octaves)


def line(r, at, width):
    return band(r, at - width / 2, at + width / 2)


def spokes(th, r, step, width, phase=0.0):
    d = np.abs((th + phase + step / 2) % step - step / 2) * math.pi / 180 * r
    return np.clip(1 - d / width, 0, 1)


def still_alpha(r):
    a = np.clip(RIM - r + 0.5, 0, 1) * 255
    cast = np.clip(1 - (r - RIM) / 22, 0, 1) ** 1.6 * 170
    return np.maximum(a, cast * (a < 255))


def ends(rgb, th):
    return rgb * np.clip(1.22 - (np.abs(th) / 70) ** 3, 0.25, 1)[..., None]


def shape(size, pts, ss=4):
    w, h = size
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255


def outline(mask, t):
    m = Image.fromarray((mask * 255).astype(np.uint8))
    inner = np.asarray(m.filter(ImageFilter.MinFilter(int(t) * 2 + 1))).astype(float) / 255
    return np.clip(mask - inner, 0, 1)


def glow(im, r, k=1.0):
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(float)
    out = solid(halo[..., :3], halo[..., 3] * k)
    out.alpha_composite(im)
    return out


def drop(im, off=(2, 3), r=3, k=0.8):
    a = im.getchannel("A")
    sh = Image.new("L", im.size, 0)
    sh.paste(a, off)
    sh = sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * k))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.putalpha(sh)
    out.alpha_composite(im)
    return out


def save(im, theme, name):
    p = os.path.join(GFX, theme, name + ".png")
    im.save(p, optimize=True)
    print("%-24s %4dx%-4d" % (theme + "/" + name, im.width, im.height))


# Charnel: a flesh gear.

STEEL = np.array([118, 116, 112.0])
RUST = np.array([96, 48, 24.0])
MEAT = np.array([128, 26, 20.0])
FAT = np.array([206, 160, 140.0])
GORE = np.array([92, 8, 6.0])


def charnel():
    seed(3101)
    r, th = polar(W, H, CX, H / 2)
    lit = np.clip(1 - np.abs(th) / 60, 0, 1) ** 1.4

    # A plate of rusted iron, studded round the names.
    rust = np.clip(noise(H, W, 30, 4) * 1.6 + 0.2, 0, 1)
    plate = np.array([30, 28, 27.0]) * (1 - rust[..., None]) + RUST * 0.55 * rust[..., None]
    plate = plate * (0.8 + 0.4 * lit + noise(H, W, 4, 2) * 0.08)[..., None]
    studs = np.zeros_like(r)
    for at in (HUB + 12, LABEL_OUT + 6):
        studs = np.maximum(studs, np.clip(1 - np.hypot(
            (np.abs((th + 3.75) % 7.5 - 3.75) * math.pi / 180 * r), r - at) / 4.5, 0, 1))
    li, sp = light(blur(studs * 255, 1.0) / 255 * 3, 1.0, 0.4)
    plate = plate * (1 - studs[..., None]) + (STEEL * 0.8 * li[..., None] + (sp * 60)[..., None]) * studs[..., None]

    # A ring of meat where the teeth bite: flesh shot with fat, darker where it is wet.
    mk = band(r, TROUGH[0], TROUGH[1] + 6)
    streak = np.clip(noise(H, W, 9, 3) * 2.2 - 0.6, 0, 1)
    wet = np.clip(noise(H, W, 18, 3) + 0.4, 0, 1)
    meat = MEAT * (0.6 + 0.6 * wet)[..., None] * (1 - streak[..., None]) + FAT * 0.7 * streak[..., None]
    hgt = blur(mk * 255, 3) / 255 * 3 + noise(H, W, 5, 2) * 0.6
    li, sp = light(hgt, 1.0, 0.35)
    meat = meat * li[..., None] + (sp * 120 * wet)[..., None]
    rgb = plate * (1 - mk[..., None]) + meat * mk[..., None]
    rgb = rgb * np.clip((TROUGH[0] - r + 18) / 18, 0.45, 1)[..., None] ** (r < TROUGH[0])[..., None]
    save(drop(solid(ends(rgb, th), still_alpha(r))), "charnel", "wheel")

    # What turns: saw teeth round the rim, bloody at the root.
    n = (RIM + 40) * 2
    r, th = polar(n, n, n / 2, n / 2)
    k = (th % 7.5) / 7.5
    reach = TROUGH[1] + 6 + (RIM + 30 - TROUGH[1] - 6) * np.clip(1 - k * 1.15, 0, 1)
    tooth = band(r, TROUGH[1] + 4, 9999) * np.clip(reach - r, 0, 1)
    hgt = blur(tooth * 255, 2) / 255 * 4 + noise(n, n, 6, 2) * 0.3
    li, sp = light(hgt, 1.0, 0.35)
    rust = np.clip(noise(n, n, 14, 3) * 1.4, 0, 1)
    steel = STEEL * (1 - rust[..., None]) + RUST * rust[..., None]
    rgb = steel * li[..., None] + (sp * 80)[..., None]
    blood = np.clip(1 - (r - TROUGH[1] - 4) / 14, 0, 1) * np.clip(noise(n, n, 5, 2) + 0.7, 0, 1)
    rgb = rgb * (1 - blood[..., None]) + GORE * 1.2 * blood[..., None]
    save(drop(solid(rgb, tooth * 255)), "charnel", "wheel_rim")

    # Seats: a hex bolt head, and the open one wet with blood that catches the light.
    s = 64
    hexa = shape((s, s), [(32 + 24 * math.cos(math.radians(a + 30)), 32 + 24 * math.sin(math.radians(a + 30)))
                          for a in range(0, 360, 60)])
    for name, on in (("wheel_seat", False), ("wheel_seat_on", True)):
        hgt = blur(hexa * 255, 2.5) / 255 * 4 + noise(s, s, 5, 2) * 0.3
        li, sp = light(hgt, 1.0, 0.35)
        rust = np.clip(noise(s, s, 10, 2) * 1.5, 0, 1)
        base = (GORE * 1.6 * (0.7 + 0.5 * np.clip(noise(s, s, 6, 2) + 0.5, 0, 1))[..., None]) if on else (STEEL * (1 - rust[..., None]) + RUST * rust[..., None])
        rgb = base * li[..., None] + (sp * (160 if on else 70))[..., None]
        im = drop(solid(rgb, hexa * 255), (1, 2), 2)
        save(glow(im, 4, 0.6) if on else im, "charnel", name)

    # The pointer: a meat hook.
    w, h = 112, 64
    m = Image.new("L", (w * 4, h * 4), 0)
    d = ImageDraw.Draw(m)
    d.line([(4 * 4, 32 * 4), (66 * 4, 32 * 4)], fill=255, width=7 * 4)
    d.arc([(52 * 4, 10 * 4), (96 * 4, 54 * 4)], 270, 90, fill=255, width=7 * 4)
    d.polygon([(74 * 4, 54 * 4), (66 * 4, 44 * 4), (60 * 4, 58 * 4)], fill=255)
    hook = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(float) / 255
    hgt = blur(hook * 255, 2) / 255 * 4
    li, sp = light(hgt, 1.0, 0.35)
    rgb = STEEL * li[..., None] + (sp * 120)[..., None]
    drip = shape((w, h), [(74, 54), (77, 63), (71, 63)])
    rgb = rgb * (1 - drip[..., None]) + GORE * 1.8 * drip[..., None]
    save(drop(solid(rgb, np.maximum(hook, drip) * 255)), "charnel", "wheel_pointer")


# Castle: a war table.

BLUE = np.array([44, 60, 176.0])
MORTAR = np.array([12, 14, 44.0])
RED = np.array([170, 22, 18.0])
YELLOW = np.array([249, 233, 0.0])


def castle():
    seed(3102)
    r, th = polar(W, H, CX, H / 2)
    lit = np.clip(1 - np.abs(th) / 60, 0, 1) ** 1.4

    # Blue stone laid in courses round the centre, each course's joints staggered; dark enough to read on.
    course = np.floor((r - HUB) / 66)
    joint = spokes(th, r, 7.5, 1.4, course * 3.75) + line(r, HUB, 2) + sum(line(r, HUB + 66 * k, 2.2) for k in range(1, 5))
    block = np.floor((th + course * 3.75 + 3.75) / 7.5) + course * 31
    tone = 0.75 + 0.3 * ((np.sin(block * 12.9898) * 43758.5) % 1)
    hgt = noise(H, W, 20, 4) * 3 + np.clip(joint, 0, 1) * -3
    li, sp = light(hgt, 0.7, 0.4)
    stone = BLUE * (tone * li * (0.42 + 0.25 * lit))[..., None]
    rgb = np.where((np.clip(joint, 0, 1) > 0.5)[..., None], MORTAR, stone)

    # An iron band for the seats, and the rim.
    hgt = np.sin(np.clip((r - TROUGH[0]) / (RIM - TROUGH[0]), 0, 1) * math.pi) * 5 + noise(H, W, 5, 2) * 0.4
    li, sp = light(hgt, 1.0, 0.35)
    k = band(r, TROUGH[0], RIM)[..., None]
    rgb = rgb * (1 - k) + (IRON * 0.8 * li[..., None] + (sp * 70)[..., None]) * k
    save(drop(solid(ends(rgb, th), still_alpha(r))), "castle", "wheel")

    # What turns: square rivets on the band, either side of the seats.
    n = RIM * 2
    r, th = polar(n, n, n / 2, n / 2)
    a = np.zeros_like(r)
    for at in (TROUGH[0] + 7, TROUGH[1] + 7):
        tang = np.abs((th + 3.75) % 7.5 - 3.75) * math.pi / 180 * r
        a = np.maximum(a, (tang < 3.2) * (np.abs(r - at) < 3.2))
    hgt = blur(a * 255, 1.2) / 255 * 3
    li, sp = light(hgt, 1.0, 0.35)
    save(solid(IRON * 1.2 * li[..., None] + (sp * 90)[..., None], a * 255), "castle", "wheel_rim")

    # Seats: a red shield in iron, and the open one edged in yellow.
    w, h = 56, 64
    pts = [(6, 6), (50, 6), (50, 30)] + [(28 + 22 * math.cos(math.radians(a)), 30 + 28 * math.sin(math.radians(a)))
                                           for a in range(0, 181, 15)] + [(6, 30)]
    sh = shape((w, h), pts)
    for name, on in (("wheel_seat", False), ("wheel_seat_on", True)):
        edge = outline(sh, 3)
        hgt = blur(sh * 255, 2) / 255 * 3 + edge * 2
        li, sp = light(hgt, 1.0, 0.4)
        field = RED * (1.25 if on else 0.8)
        rgb = field * li[..., None] * (1 - edge[..., None]) + (YELLOW if on else IRON * 1.1) * li[..., None] * edge[..., None]
        rgb = rgb + (sp * 80)[..., None]
        im = drop(solid(rgb, sh * 255), (1, 2), 2)
        save(glow(im, 4, 0.5) if on else im, "castle", name)

    # The pointer: a sword, its point at the open destination.
    w, h = 124, 40
    blade = shape((w, h), [(36, 17), (112, 17), (122, 20), (112, 23), (36, 23)])
    guard = shape((w, h), [(28, 6), (36, 6), (36, 34), (28, 34)])
    grip = shape((w, h), [(8, 16), (28, 16), (28, 24), (8, 24)])
    pommel = shape((w, h), [(2, 14), (8, 14), (8, 26), (2, 26)])
    m = np.clip(blade + guard + grip + pommel, 0, 1)
    hgt = blur(m * 255, 1.5) / 255 * 3
    li, sp = light(hgt, 1.0, 0.4)
    rgb = np.where((grip > 0.5)[..., None], RED * 0.7, IRON * 1.6) * li[..., None] + (sp * 120)[..., None]
    save(drop(solid(rgb, m * 255)), "castle", "wheel_pointer")


# Codec: a radio tuner.

NAVY = np.array([24, 22, 44.0])
LCD = np.array([6, 16, 9.0])
GREEN = np.array([84, 224, 104.0])
ORANGE = np.array([232, 150, 52.0])


def codec():
    seed(3103)
    r, th = polar(W, H, CX, H / 2)
    lit = np.clip(1 - np.abs(th) / 60, 0, 1) ** 1.4

    # Navy with a faint grid, an LCD strip for the seats, and a bezel.
    yy, xx = np.mgrid[0:H, 0:W]
    grid = ((yy % 24) == 0) | ((xx % 24) == 0)
    rgb = NAVY * (0.8 + 0.4 * lit)[..., None] + np.array([30, 30, 60.0]) * (grid * 0.25)[..., None]
    k = band(r, *TROUGH)[..., None]
    rgb = rgb * (1 - k) + LCD * k + GREEN * ((line(r, TROUGH[0], 1.4) + line(r, TROUGH[1], 1.4)) * 0.6)[..., None]
    hgt = np.sin(np.clip((r - TROUGH[1]) / (RIM - TROUGH[1]), 0, 1) * math.pi) * 4
    li, sp = light(hgt, 1.0, 0.35)
    k = band(r, TROUGH[1] + 1, RIM)[..., None]
    rgb = rgb * (1 - k) + (np.array([62, 60, 84.0]) * li[..., None] + (sp * 50)[..., None]) * k
    save(drop(solid(ends(rgb, th), still_alpha(r))), "codec", "wheel")

    # What turns, inside the wheel's reach: ticks on the bezel every 1.5 degrees, and by the hub, where the needle
    # crosses it, a frequency scale with a figure every 15 degrees along it.
    n = RIM * 2
    r, th = polar(n, n, n / 2, n / 2)
    a = np.maximum.reduce([spokes(th, r, 1.5, 0.8) * band(r, RIM - 12, RIM - 4, 1.0) * 0.7,
                           spokes(th, r, 7.5, 1.2) * band(r, RIM - 14, RIM - 2, 1.0),
                           spokes(th, r, 3.75, 0.8) * band(r, HUB + 3, HUB + 10, 1.0) * 0.8,
                           spokes(th, r, 15, 1.2) * band(r, HUB + 2, HUB + 14, 1.0)])
    im = solid(np.broadcast_to(GREEN, (n, n, 3)), a * 255)
    font = ImageFont.truetype(os.path.join(FONTS, "VT323-Regular.ttf"), 18)
    for k in range(24):
        ang = k * 15 + 7.5
        text = "%.2f" % (140.0 + k * 0.30)
        t = Image.new("RGBA", (64, 22), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((32, 11), text, font=font, fill=tuple(int(v) for v in GREEN) + (235,), anchor="mm")
        t = t.rotate(-(ang + 90), resample=Image.BICUBIC, expand=True)
        px = n / 2 + (HUB + 26) * math.cos(math.radians(ang))
        py = n / 2 + (HUB + 26) * math.sin(math.radians(ang))
        im.alpha_composite(t, (int(px - t.width / 2), int(py - t.height / 2)))
    save(glow(im, 2, 0.6), "codec", "wheel_rim")

    # Seats: an LCD cell, and the open one lit green.
    s = 52
    box = shape((s, s), [(5, 5), (47, 5), (47, 47), (5, 47)])
    edge = outline(box, 2)
    for name, on in (("wheel_seat", False), ("wheel_seat_on", True)):
        fill = GREEN * 0.45 if on else LCD
        rgb = np.broadcast_to(fill, (s, s, 3)) * (1 - edge[..., None]) + (GREEN if on else GREEN * 0.5) * edge[..., None]
        im = solid(rgb, box * 255)
        save(glow(im, 3, 0.8) if on else im, "codec", name)

    # The pointer: a tuner's needle on its pivot.
    w, h = 128, 28
    needle = shape((w, h), [(14, 12), (124, 13), (124, 15), (14, 16)])
    yy, xx = np.mgrid[0:h, 0:w]
    pivot = np.clip(8 - np.hypot(xx - 14, yy - 14), 0, 1)
    m = np.maximum(needle, pivot)
    rgb = np.where((pivot > 0.5)[..., None], np.array([180, 176, 200.0]), ORANGE)
    save(glow(solid(rgb, m * 255), 3, 0.9), "codec", "wheel_pointer")


THEMES = {"charnel": charnel, "castle": castle, "codec": codec}

if __name__ == "__main__":
    for t in sys.argv[1:] or list(THEMES):
        THEMES[t]()

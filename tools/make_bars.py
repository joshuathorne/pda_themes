"""Generate the bars of Charnel and Castle, and Wasteland's rail, into graphics/<theme>/.

Run: python tools/make_bars.py [theme...]     (default: every theme)
Needs numpy and Pillow.

| Theme   | Files                       | What                                                                     |
| charnel | strip9, vertebra*, cord9*   | the bar as a spine: a vertebra for each destination on a cord of sinew, in a rusted iron strip |
| castle  | lintel9, banner9*           | the bar as banners hung from a lintel of blue stone, the open one let down its full length |
| wasteland | lcd9, lcdrow9, lcdcursor* | the rail as a radio's channel list: an LCD panel, the open channel lit, a blinking cursor |

One pixel is a design unit. A bar's art is drawn for the top edge, and the PDA mirrors it at the bottom
(pda_classes/widgets/bar.txt). A strip's top and bottom bands are the room the bar keeps along its long sides;
a cell's art is the bar's height, its top and bottom insets half of it, so only its middle column stretches.
"""
import math
import sys

import numpy as np

from make_grimoire import IRON, blur, light, solid
from make_wheels import BLUE, FAT, GORE, GREEN, LCD, MEAT, MORTAR, NAVY, ORANGE, RED, RUST, STEEL, YELLOW
from make_wheels import drop, glow, noise, save, seed, shape


def nine(im, ins, along=True, sides=True):
    """Asserts a nine-slice's stretched cells are uniform: its bands along their length unless `along` is false,
    and its middle rows down, the ends' too unless `sides` is false, for a strip drawn at the bar's height."""
    l, t, r, b = ins
    px = np.asarray(im).astype(int)
    h, w = px.shape[:2]
    if along and w - l - r > 1:
        mid = px[:, l:w - r]
        assert abs(mid - mid[:, :1]).max() <= 2, "a band varies along it"
    if h - t - b > 1:
        mid = px[t:h - b] if sides else px[t:h - b, l:w - r]
        assert abs(mid - mid[:1]).max() <= 2, "a side varies down it"


def report(theme, role, name, ins):
    print("   %s=graphics/%s/%s.png,%d,%d,%d,%d" % ((role, theme, name) + tuple(ins)))


def bar_height(band_top, band_bottom, icon, seat, label, text, scale):
    """PDA_Bar.Width at one unit: the strip's bands (at least PAD, 7), the icon or its seat, the gap (4), and
    the name: LABEL_PX (12.35) by barText and the theme's textScale."""
    return math.ceil(max(7, band_top) + max(7, band_bottom) + icon * seat + 4 + label * text * scale)


# Charnel: the bar as a spine.

CHARNEL = dict(top=9, bottom=9, end=64, text=1.15, scale=1.2)


def charnel():
    seed(3201)
    C = CHARNEL
    h = bar_height(C["top"], C["bottom"], 30, 1.6, 12.35, C["text"], C["scale"])
    spine = max(7, C["top"]) + 30 * 1.6 / 2      # the icons' middle, from the top

    # The strip: rusted iron, a bright edge at the screen's side and a dark one facing the page; at each end a
    # bracket bolted through.
    w, e = 320, C["end"]
    py = np.arange(h, dtype=float)[:, None] * np.ones((1, w))
    plate = np.array([34, 31, 29.0])
    rgb = np.broadcast_to(plate, (h, w, 3)).copy()
    rgb = np.where((py < 2)[..., None], STEEL * 0.75, rgb)
    rgb = np.where(((py >= 2) & (py < C["top"]))[..., None], RUST * 0.45, rgb)
    rgb = np.where((py >= h - C["bottom"])[..., None], RUST * 0.35, rgb)
    rgb = np.where((py >= h - 2)[..., None], np.array([10, 9, 8.0]), rgb)
    im = solid(rgb, np.full((h, w), 236.0))
    for x0 in (0, w - e):
        rust = np.clip(noise(h, e, 12) * 1.5 + 0.2, 0, 1)
        hgt = np.sin(np.clip(np.minimum(np.arange(e), e - 1 - np.arange(e)) / 6, 0, 1) * math.pi / 2)[None, :] * 3 + noise(h, e, 4) * 0.5
        li, sp = light(hgt, 1.0, 0.4)
        bracket = (STEEL * 0.6 * (1 - rust[..., None]) + RUST * 0.7 * rust[..., None]) * li[..., None] + (sp * 50)[..., None]
        block = solid(bracket, np.full((h, e), 255.0))
        hexa = shape((e, h), [(e / 2 + 11 * math.cos(math.radians(a + 30)), spine + 11 * math.sin(math.radians(a + 30)))
                              for a in range(0, 360, 60)])
        li, sp = light(blur(hexa * 255, 1.5) / 255 * 3, 1.0, 0.35)
        block.alpha_composite(drop(solid(STEEL * 0.9 * li[..., None] + (sp * 70)[..., None], hexa * 255), (1, 2), 2))
        im.paste(block, (x0, 0))
    ins = (e, C["top"], e, C["bottom"])
    nine(im, ins, sides=False)
    save(im, "charnel", "strip9")
    report("charnel", "barStripArt", "strip9", ins)

    # The cord through every destination at the icons' middle: sinew, wet, and engorged at the open one.
    cw = 64
    yy = np.arange(h, dtype=float)[:, None] * np.ones((1, cw))
    for name, on in (("cord9", False), ("cord9_on", True)):
        half = 7.5 if on else 5.5
        d = np.abs(yy - spine) / half
        body = np.clip(1.5 - d * 1.5, 0, 1)
        li, sp = light(np.sqrt(np.clip(1 - d * d, 0, 1)) * 5, 1.0, 0.35)
        strand = 0.85 + 0.15 * np.sin(yy * 1.7)
        rgb = MEAT * (1.35 if on else 0.8) * (li * strand)[..., None] + (sp * (150 if on else 70))[..., None]
        rgb = rgb * (1 - np.clip(1 - np.abs(d - 0.75) * 6, 0, 1) * 0.35)[..., None]
        a = body * 255
        if on:
            wash = np.clip(1 - np.abs(yy - spine) / (h * 0.5), 0, 1) ** 1.5 * 70
            rgb = np.where((body > 0.02)[..., None], rgb, GORE * 1.6)
            a = np.maximum(a, wash)
        im = solid(rgb, a)
        ins = (8, h // 2, 8, h - h // 2)
        nine(im, ins)
        save(im, "charnel", name)
        report("charnel", "barCellOnArt" if on else "barCellArt", name, ins)

    # Vertebrae: bone seen down the spine, a transverse process to each side and the spinous one below, the
    # canal open and dark in the middle where the icon sits (PDA_Bar seats it at 1/SEAT_K of the seat, 45 of 72
    # here); the open one soaked and lit, its canal full of blood.
    s = 72
    pts = [(1, 36), (9, 30), (15, 14), (27, 8), (45, 8), (57, 14), (63, 30), (71, 36), (63, 42), (57, 58),
           (44, 64), (36, 71), (28, 64), (15, 58), (9, 42)]
    bone = shape((s, s), pts)
    yy, xx = np.mgrid[0:s, 0:s].astype(float)
    d = np.hypot((xx - 36) / 23, (yy - 36) / 21)
    canal = np.clip((1 - d) * 12, 0, 1)
    lip = np.clip(1 - np.abs(d - 1.02) * 14, 0, 1)
    for name, on in (("vertebra", False), ("vertebra_on", True)):
        hgt = blur(bone * 255, 3) / 255 * 5 - canal * 5 + noise(s, s, 5) * 0.6
        li, sp = light(hgt, 1.0, 0.35)
        grime = np.clip(noise(s, s, 8) * 1.4 + 0.3, 0, 1)
        base = FAT * 0.95 * (1 - grime[..., None] * 0.5) + RUST * 0.4 * grime[..., None]
        if on:
            soak = np.clip(noise(s, s, 6) * 1.5 + 0.6, 0, 1)
            base = base * (1 - soak[..., None]) + GORE * 2.0 * soak[..., None]
        rgb = base * li[..., None] + (sp * (170 if on else 60))[..., None]
        hollow = GORE * (0.55 if on else 0.12) + np.array([6, 4, 4.0])
        rgb = rgb * (1 - canal[..., None]) + hollow * canal[..., None]
        rgb = rgb * (1 - lip[..., None] * 0.45)
        im = drop(solid(rgb, bone * 255), (1, 2), 2)
        save(glow(im, 5, 0.7) if on else im, "charnel", name)


# Castle: banners under a lintel.

CASTLE = dict(top=10, bottom=10, end=40, text=1.5, scale=0.9)


def castle():
    seed(3202)
    C = CASTLE
    h = bar_height(C["top"], C["bottom"], 30, 1.0, 12.35, C["text"], C["scale"])

    # The lintel: blue stone with an iron edge along the screen's side and a lit ledge facing the page; an iron
    # cap at each end.
    w, e = 256, C["end"]
    py = np.arange(h, dtype=float)[:, None] * np.ones((1, w))
    rgb = np.broadcast_to(BLUE * 0.34, (h, w, 3)).copy()
    rgb = np.where((py < 4)[..., None], IRON * 0.9, rgb)
    rgb = np.where(((py >= 4) & (py < C["top"]))[..., None], MORTAR * 1.4, rgb)
    rgb = np.where((py >= h - C["bottom"])[..., None], BLUE * 0.55, rgb)
    rgb = np.where((py >= h - 3)[..., None], MORTAR, rgb)
    im = solid(rgb, np.full((h, w), 240.0))
    for x0 in (0, w - e):
        hgt = noise(h, e, 6) * 2 + np.sin(np.clip(np.minimum(np.arange(e), e - 1 - np.arange(e)) / 6, 0, 1) * math.pi / 2)[None, :] * 3
        li, sp = light(hgt, 1.0, 0.4)
        cap = solid(IRON * 0.85 * li[..., None] + (sp * 60)[..., None], np.full((h, e), 255.0))
        for y in (12, h - 14):
            stud = shape((e, h), [(e / 2 - 4, y - 4), (e / 2 + 4, y - 4), (e / 2 + 4, y + 4), (e / 2 - 4, y + 4)])
            li, sp = light(blur(stud * 255, 1) / 255 * 3, 1.0, 0.35)
            cap.alpha_composite(solid(IRON * 1.4 * li[..., None] + (sp * 90)[..., None], stud * 255))
        im.paste(cap, (x0, 0))
    ins = (e, C["top"], e, C["bottom"])
    nine(im, ins, sides=False)
    save(im, "castle", "lintel9")
    report("castle", "barStripArt", "lintel9", ins)

    # Banners: red cloth bordered in yellow hung from an iron rod, a fringe at the foot; a resting banner is
    # rolled up short, the open one let down to the foot of the bar and brighter.
    bw = 64
    yy, xx = np.mgrid[0:h, 0:bw].astype(float)
    for name, on in (("banner9", False), ("banner9_on", True)):
        foot = h - (2 if on else 12)
        cloth = (yy >= 5) & (yy < foot - 5) & (xx >= 3) & (xx < bw - 3)
        fringe = (yy >= foot - 5) & (yy < foot) & (xx >= 3) & (xx < bw - 3)
        border = cloth & ((xx < 7) | (xx >= bw - 7) | (yy >= foot - 9))
        rod = (yy >= 2) & (yy < 6) & (xx >= 0) & (xx < bw)
        fold = 1.0 + 0.1 * (yy < 10)
        field = RED * (1.15 if on else 0.62) * fold[..., None]
        rgb = np.zeros((h, bw, 3))
        rgb = np.where(cloth[..., None], field, rgb)
        rgb = np.where(border[..., None], YELLOW * (0.85 if on else 0.45), rgb)
        rgb = np.where(fringe[..., None], YELLOW * (0.7 if on else 0.38) * (0.8 + 0.2 * (yy % 2))[..., None], rgb)
        rgb = np.where(rod[..., None], IRON * 1.3, rgb)
        a = np.where(cloth | fringe | rod, 255.0, 0.0)
        im = solid(rgb, a)
        im = drop(im, (2, 3), 3, 0.7)
        ins = (14, h // 2, 14, h - h // 2)
        nine(im, ins)
        save(im, "castle", name)
        report("castle", "barCellOnArt" if on else "barCellArt", name, ins)


# Wasteland: the menu as a radio's channel list (PDA_List).

def wasteland():
    seed(3203)

    # The panel: navy, ruled in dim green, an orange tick at each corner.
    s, k = 48, 14
    yy, xx = np.mgrid[0:s, 0:s]
    rgb = np.broadcast_to(NAVY * 0.7, (s, s, 3)).copy()
    a = np.full((s, s), 236.0)
    frame = (xx < 2) | (xx >= s - 2) | (yy < 2) | (yy >= s - 2)
    rgb = np.where(frame[..., None], GREEN * 0.35, rgb)
    tick = (((xx < 3) | (xx >= s - 3)) & ((yy < k) | (yy >= s - k))) | (((yy < 3) | (yy >= s - 3)) & ((xx < k) | (xx >= s - k)))
    rgb = np.where(tick[..., None], ORANGE, rgb)
    a = np.where(frame | tick, 255, a)
    im = solid(rgb, a)
    ins = (k + 2, k + 2, k + 2, k + 2)
    nine(im, ins)
    save(im, "wasteland", "lcd9")
    report("wasteland", "navArt", "lcd9", ins)

    # The open channel: an LCD band, its edge facing the panel's side lit green.
    w, h = 64, 24
    yy, xx = np.mgrid[0:h, 0:w]
    rgb = np.broadcast_to(LCD * 1.6 + GREEN * 0.12, (h, w, 3)).copy()
    rgb = np.where((xx < 4)[..., None], GREEN, rgb)
    rgb = np.where(((yy < 1) | (yy >= h - 1))[..., None] & (xx >= 4)[..., None], GREEN * 0.45, rgb)
    im = solid(rgb, np.full((h, w), 240.0))
    ins = (6, 3, 3, 3)
    nine(im, ins)
    save(im, "wasteland", "lcdrow9")
    report("wasteland", "rowArt", "lcdrow9", ins)

    # The cursor: two chevrons in LCD green, and the frame it blinks to, dimmed.
    w, h = 36, 14
    m = np.maximum(shape((w, h), [(4, 1), (14, 7), (4, 13), (8, 13), (18, 7), (8, 1)]),
                   shape((w, h), [(18, 1), (28, 7), (18, 13), (22, 13), (32, 7), (22, 1)]))
    for name, k in (("lcdcursor0", 1.0), ("lcdcursor1", 0.35)):
        save(glow(solid(np.broadcast_to(GREEN, (h, w, 3)), m * 255 * k), 2, 0.8 * k), "wasteland", name)


THEMES = {"charnel": charnel, "castle": castle, "wasteland": wasteland}

if __name__ == "__main__":
    for t in sys.argv[1:] or list(THEMES):
        THEMES[t]()

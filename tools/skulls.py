"""The outline of a skull, for make_charnel.py and make_sanctum.py."""
from PIL import Image, ImageDraw, ImageFilter


def skull_mask(w, h, k=8):
    """A skull's bone and its holes, as masks `k` times the size asked for."""
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    X = lambda v: (w / 2 + v * w / 46) * k
    Y = lambda v: v * h / 50 * k
    d.ellipse([X(-19), Y(2), X(19), Y(34)], fill=255)
    d.polygon([(X(-18), Y(20)), (X(-15.5), Y(31)), (X(-10), Y(34)), (X(10), Y(34)), (X(15.5), Y(31)), (X(18), Y(20))], fill=255)
    d.polygon([(X(-11), Y(30)), (X(-9.5), Y(46)), (X(-5), Y(48.5)), (X(5), Y(48.5)), (X(9.5), Y(46)), (X(11), Y(30))], fill=255)
    hole = Image.new("L", im.size, 0)
    e = ImageDraw.Draw(hole)
    for q in (-1, 1):
        e.polygon([(X(q * 3), Y(25)), (X(q * 4.5), Y(18.5)), (X(q * 12.5), Y(16.5)), (X(q * 14.6), Y(21)), (X(q * 13), Y(27.5)), (X(q * 6.5), Y(29))], fill=255)
    e.polygon([(X(0), Y(27.5)), (X(-3.2), Y(34)), (X(-0.6), Y(33)), (X(0.6), Y(33)), (X(3.2), Y(34))], fill=255)
    for x in (-7.2, -4.3, -1.45, 1.45, 4.3, 7.2):
        e.line([(X(x), Y(38)), (X(x * 0.95), Y(45.4))], fill=255, width=int(1.0 * k))
    e.line([(X(-9), Y(41.2)), (X(9), Y(41.2))], fill=220, width=int(0.8 * k))
    soft = ImageFilter.GaussianBlur(k * 0.5)
    return im.filter(soft).point(lambda v: 255 if v > 127 else 0), hole.filter(ImageFilter.GaussianBlur(k * 0.25))

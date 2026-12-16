"""Generate sounds/pda_themes/: what each theme plays between destinations (skin role `cue`).

Run: python tools/make_sound.py [name...]   (needs numpy; no names makes all)

| Sound  | For                  | Is                                             |
| page   | Grimoire, Heretic    | a dry leaf flicked over: crackle in bursts, a flap |
| splash | Grimoire, Hexen      | a wet mass slapping down, gurgling and dripping |
| bell   | The Dark Sanctum     | one toll, and a window breaking                |
| rot    | Charnel              | steel groaning, and something wet behind it giving way |
| pour   | Castle               | blood running down thick, and a thud under it  |
| signal | Wasteland            | a call coming in: chirps, then static clearing |
| burn   | Praetor              | a page catching: a draw of air, a flare and a low thump, then embers crackling |

Each sound seeds its own generator from its name, so one made alone matches a full run.
"""
import os
import wave

import numpy as np

RATE = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sounds", "pda_themes")
rng = np.random.default_rng(1995)


def span(secs):
    return np.arange(int(RATE * secs)) / RATE


def band(x, lo, hi, soft=0.35):
    """x between two frequencies, with soft shoulders."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    up = 1 / (1 + (lo / np.maximum(f, 1)) ** (2 / soft)) if lo else 1
    dn = 1 / (1 + (f / hi) ** (2 / soft))
    return np.fft.irfft(np.fft.rfft(x) * up * dn, len(x))


def air(t, lo, hi):
    x = band(rng.standard_normal(len(t)), lo, hi)
    return x / x.std()


def bump(t, at, rise, fall):
    """An envelope: up over `rise` seconds to 1 at `at`, down over `fall`."""
    return np.where(t < at, np.exp(-((t - at) / rise) ** 2), np.exp(-np.maximum(0, t - at) / fall))


def add(x, at, y):
    i = int(at * RATE)
    n = min(len(y), len(x) - i)
    if n > 0:
        x[i:i + n] += y[:n]


def write(name, x, rms):
    """`rms` of the loudest tenth of a second: loudness is what carries over a game."""
    assert np.isfinite(x).all(), name
    x = band(x, 40, 16000)
    n = int(RATE * 0.1)
    loud = np.sqrt(np.convolve(x * x, np.ones(n) / n, "same").max())
    x = np.tanh(x * rms / loud * 1.1)
    end = np.minimum(1, np.arange(len(x), 0, -1) / (RATE * 0.04))
    x *= end * min(1, 0.95 / abs(x).max())
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print("%-7s %.2f s" % (name, len(x) / RATE))


def grain(lo, gain):
    """One crackle of dry paper: a millisecond or two of bright noise, struck and gone. Never a tone,
    which reads as a drop of water."""
    u = span(0.0006 + 0.0024 * rng.random())
    return air(u, lo, 12000) * np.exp(-u * (900 + 1800 * rng.random())) * gain


def page():
    seed("page")
    t = span(0.6)
    x = np.zeros(len(t))
    # The leaf leaves the stack: a dry flick.
    u = span(0.012)
    add(x, 0.03, air(u, 1500, 8000) * np.exp(-u * 380) * 1.4)
    # Crackle in bursts, crowding as the leaf bends over: each burst a run of grains a few milliseconds
    # apart, loudness heavy-tailed so a few snap.
    bends = bump(t, 0.20, 0.08, 0.11)
    for _ in range(70):
        at = 0.04 + 0.46 * rng.random()
        if rng.random() > bends[int(at * RATE)]:
            continue
        for _ in range(3 + int(rng.random() * 12)):
            at += 0.0008 + 0.004 * rng.random()
            add(x, at, grain(1200 + 2800 * rng.random(), min(3.0, 0.25 * rng.pareto(2.2) + 0.15)))
    # Air over the sheet: faint, bright, and ragged.
    rough = np.abs(band(rng.standard_normal(len(t)), 0, 40))
    x += air(t, 2500, 9000) * bends * rough / rough.max() * 0.35
    # It lands flat: a short bright flap and the last few crackles. No thud: a page weighs nothing.
    u = span(0.035)
    add(x, 0.40, air(u, 500, 5000) * np.exp(-u * 120) * 0.7)
    for at in 0.405 + 0.06 * rng.random(6):
        add(x, at, grain(1800, 0.5))
    write("page", x, 0.16)


def splash():
    seed("splash")
    t = span(1.25)
    # The slap, and the weight under it.
    x = air(t, 120, 1400) * bump(t, 0.10, 0.05, 0.10) * 0.9
    x += air(t, 1200, 5200) * bump(t, 0.12, 0.04, 0.09) * 0.40
    x += np.sin(2 * np.pi * (62 + 40 * np.exp(-t * 14)) * t) * bump(t, 0.10, 0.03, 0.14) * 1.1
    # It runs.
    x += air(t, 250, 1100) * bump(t, 0.45, 0.22, 0.22) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 3 * t))) * 0.34
    # Bubbles: each rises in pitch as it closes.
    for _ in range(46):
        at = 0.08 + 0.9 * rng.random() ** 1.5
        u = span(0.03 + 0.06 * rng.random())
        hz = 160 + 520 * rng.random() ** 1.6
        rise = 1 + (0.6 + 1.4 * rng.random()) * u / u[-1]
        add(x, at, np.sin(2 * np.pi * np.cumsum(hz * rise) / RATE) * np.clip(np.sin(np.pi * u / u[-1]), 0, 1) ** 0.7 * (0.15 + 0.35 * rng.random()))
    # Last drips.
    for at in (0.82, 0.97, 1.09):
        u = span(0.07)
        add(x, at, np.sin(2 * np.pi * np.cumsum(620 + 900 * u / u[-1]) / RATE) * np.exp(-u * 46) * 0.5)
    write("splash", x, 0.20)


def bell():
    seed("bell")
    t = span(2.0)
    # The bell: hum, prime, tierce, quint, nominal, as a church bell's partials fall, cracked.
    x = np.zeros(len(t))
    for k, a, fall in ((0.5, 0.7, 1.3), (1.0, 0.8, 1.9), (1.19, 0.8, 2.3), (1.5, 0.35, 2.8), (2.0, 0.9, 3.0), (2.52, 0.4, 4.2), (3.01, 0.35, 5.0), (4.1, 0.25, 7.0), (5.43, 0.14, 10.0)):
        x += np.sin(2 * np.pi * 138 * k * t) * np.exp(-t * fall) * a + np.sin(2 * np.pi * 138 * k * 1.006 * t) * np.exp(-t * fall) * a * 0.6
    x = x * np.minimum(1, t / 0.002) * 0.20
    u = span(0.03)
    add(x, 0.0, air(u, 900, 5000) * np.exp(-u * 160) * 0.35)
    # The break: a crack, and a body under it.
    at = 0.2
    u = span(0.5)
    add(x, at, air(u, 900, 12000) * np.exp(-u * 26) * 0.95 + air(u, 200, 900) * np.exp(-u * 20) * 0.6)
    # Shards ring, each its own uneven partials; fewer and smaller as they land.
    for _ in range(120):
        when = at + rng.exponential(0.20) + 0.01
        if when > 1.25:
            continue
        u = span(0.28)
        base = 1900 + 5200 * rng.random() ** 1.3
        y = sum(np.sin(2 * np.pi * base * k * u + rng.random() * 6) * a for k, a in ((1, 1), (1.53, 0.6), (2.31, 0.35)) if base * k < 15000)
        add(x, when, y * np.exp(-u * (16 + 50 * rng.random())) * rng.random() ** 2 * 0.5 * np.exp(-(when - at) * 0.9))
    write("bell", x, 0.18)


def rot():
    seed("rot")
    t = span(1.3)
    # The plate: a long groan, its partials uneven, bending as it goes.
    bend = 1 + 0.10 * np.sin(2 * np.pi * 1.7 * t) - 0.16 * t
    x = np.zeros(len(t))
    for hz, a in ((74, 1.0), (111, 0.7), (167, 0.5), (243, 0.4), (391, 0.22), (612, 0.12)):
        shake = 1 + 0.012 * band(rng.standard_normal(len(t)), 0, 30) / 0.04
        x += np.sin(2 * np.pi * np.cumsum(hz * bend * shake) / RATE) * a
    stick = np.clip(band(rng.standard_normal(len(t)), 6, 26) * 6, 0, 1)
    x *= (0.35 + 0.65 * stick) * bump(t, 0.30, 0.22, 0.30) * 0.55
    # It is eaten: a hiss, and flakes.
    x += air(t, 1800, 7000) * bump(t, 0.40, 0.28, 0.25) * 0.10
    for _ in range(90):
        u = span(0.010)
        add(x, abs(rng.normal(0.45, 0.22)), air(u, 900, 6000) * np.exp(-u * 500) * rng.random() ** 2 * 0.8)
    # Meat: it tears, and what was in it runs out.
    for _ in range(34):
        at = abs(rng.normal(0.62, 0.22))
        u = span(0.03 + 0.07 * rng.random())
        hz = 110 + 260 * rng.random() ** 1.6
        add(x, at, np.sin(2 * np.pi * np.cumsum(hz * (1 + 1.2 * u / u[-1])) / RATE) * np.clip(np.sin(np.pi * u / u[-1]), 0, 1) * (0.2 + 0.5 * rng.random()))
        add(x, at, air(u, 300, 1800) * np.exp(-u * 60) * 0.22)
    u = span(0.2)
    add(x, 0.72, air(u, 100, 900) * np.exp(-u * 24) * 0.8 + np.sin(2 * np.pi * 58 * u) * np.exp(-u * 20) * 0.8)
    write("rot", x, 0.19)


def seed(name):
    """A generator of the sound's own, from its name."""
    global rng
    rng = np.random.default_rng(sum(ord(c) * 131 ** i for i, c in enumerate(name)) % (2 ** 32))


def pour():
    seed("pour")
    t = span(1.1)
    # The run: low, thick noise that swells as the sheet covers the screen (0.5 s), then drains.
    x = air(t, 90, 700) * bump(t, 0.45, 0.25, 0.30) * 0.8
    x += air(t, 700, 2600) * bump(t, 0.40, 0.20, 0.25) * 0.25
    # Clots: short low gulps riding on it.
    for _ in range(28):
        at = abs(rng.normal(0.45, 0.2))
        u = span(0.04 + 0.05 * rng.random())
        hz = 70 + 160 * rng.random()
        add(x, at, np.sin(2 * np.pi * np.cumsum(hz * (1 + 0.8 * u / u[-1])) / RATE) * np.clip(np.sin(np.pi * u / u[-1]), 0, 1) * (0.2 + 0.4 * rng.random()))
    # The thud as it covers.
    u = span(0.25)
    add(x, 0.5, np.sin(2 * np.pi * (48 + 30 * np.exp(-u * 30)) * u) * np.exp(-u * 14) * 1.2 + air(u, 80, 500) * np.exp(-u * 30) * 0.5)
    write("pour", x, 0.19)


def signal():
    seed("signal")
    t = span(0.6)
    x = np.zeros(len(t))
    # Two chirps, then a burst of data, inside the decode's 0.5 s.
    for at, f0, f1 in ((0.0, 1400, 2200), (0.07, 1400, 2200)):
        u = span(0.05)
        add(x, at, np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * u / u[-1]) / RATE) * np.clip(np.sin(np.pi * u / u[-1]), 0, 1) * 0.6)
    for k in range(26):
        at = 0.15 + k * 0.012
        u = span(0.011)
        hz = (900, 1300, 1700, 2100, 2500)[int(rng.random() * 5)]
        add(x, at, np.sin(2 * np.pi * hz * u) * np.clip(np.sin(np.pi * u / u[-1]), 0, 1) * 0.35)
    # Static that clears.
    x += air(t, 1500, 8000) * bump(t, 0.2, 0.05, 0.15) * 0.2
    write("signal", x, 0.15)


def burn():
    seed("burn")
    t = span(0.7)
    # It catches: air drawn in, then the flare over the first tenth of the char.
    x = air(t, 160, 2400) * bump(t, 0.10, 0.05, 0.20) * 0.9
    x += air(t, 2200, 9000) * bump(t, 0.14, 0.05, 0.16) * 0.22
    # A low thump as it goes up.
    u = span(0.3)
    add(x, 0.05, np.sin(2 * np.pi * (50 + 42 * np.exp(-u * 24)) * u) * np.exp(-u * 15) * 0.9)
    # The embers crackle while the page burns through (0.45 s at turnPace 2).
    for _ in range(80):
        add(x, abs(rng.normal(0.28, 0.13)), grain(1400, 0.4 + rng.random()))
    write("burn", x, 0.16)


ALL = (page, splash, bell, rot, pour, signal, burn)

if __name__ == "__main__":
    import sys
    want = set(sys.argv[1:])
    for f in ALL:
        if not want or f.__name__ in want:
            f()

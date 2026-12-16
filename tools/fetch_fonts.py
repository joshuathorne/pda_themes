"""Download the typefaces make_grimoire.py and make_fonts.py draw from, from github.com/google/fonts.

Run: python tools/fetch_fonts.py
Writes to PDA_THEMES_FONTS (default tools/fonts, which git ignores). All are SIL OFL 1.1 (credits.txt).
make_grimoire.py also draws its icons from Font Awesome 6 Free Solid: put "Font Awesome 6 Free-Solid-900.otf" (from
fontawesome.com or the fontawesomefree package) in the same folder.
"""
import os
import urllib.request

OUT = os.environ.get("PDA_THEMES_FONTS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"))
BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {
    "Texturina.ttf": "texturina/Texturina%5Bopsz,wght%5D.ttf",
    "ManufacturingConsent-Regular.ttf": "manufacturingconsent/ManufacturingConsent-Regular.ttf",
    "Voltaire-Regular.ttf": "voltaire/Voltaire-Regular.ttf",
    "NotoSansSymbols.ttf": "notosanssymbols/NotoSansSymbols%5Bwght%5D.ttf",
    "VT323-Regular.ttf": "vt323/VT323-Regular.ttf",
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, path in FONTS.items():
        urllib.request.urlretrieve(BASE + path, os.path.join(OUT, name))
        print(name)

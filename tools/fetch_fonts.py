"""Download the typefaces make_grimoire.py and make_fonts.py draw from, from github.com/google/fonts.

Run: python tools/fetch_fonts.py
Writes to PDA_THEMES_FONTS (default E:/tmp/grim/fonts). All are SIL OFL 1.1 (credits.txt).
"""
import os
import urllib.request

OUT = os.environ.get("PDA_THEMES_FONTS", "E:/tmp/grim/fonts")
BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {
    "Texturina.ttf": "texturina/Texturina%5Bopsz,wght%5D.ttf",
    "ManufacturingConsent-Regular.ttf": "manufacturingconsent/ManufacturingConsent-Regular.ttf",
    "Grenze.ttf": "grenze/Grenze%5Bwght%5D.ttf",
    "Jacquard24-Regular.ttf": "jacquard24/Jacquard24-Regular.ttf",
    "PirataOne-Regular.ttf": "pirataone/PirataOne-Regular.ttf",
    "Voltaire-Regular.ttf": "voltaire/Voltaire-Regular.ttf",
    "NotoSansSymbols.ttf": "notosanssymbols/NotoSansSymbols%5Bwght%5D.ttf",
    "VT323-Regular.ttf": "vt323/VT323-Regular.ttf",
    "Saira.ttf": "saira/Saira%5Bwdth,wght%5D.ttf",
    "Michroma-Regular.ttf": "michroma/Michroma-Regular.ttf",
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, path in FONTS.items():
        urllib.request.urlretrieve(BASE + path, os.path.join(OUT, name))
        print(name)

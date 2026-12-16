# PDA Themes

Themes for the PDA (`pda.pk3`), for Heretic, Hexen, BlooM, Doom, Brutal Wolfenstein, Ashes, Doom 64: Unseen Evil, Siren, Total Chaos and the Doom 4 conversions, and the guide for mods that add themes, tabs or SKILLS pages of their own: [DEVELOPING.md](DEVELOPING.md).

Everything here is a `Service` answer, or an image, font or sound of this mod's own. No file names a PDA class, so the mod loads with the PDA or without it, before it or after it.

## Contents

| File | Requests | Contributes |
|---|---|---|
| `pda_themes/grimoire.zs` | `skin.*` | the GRIMOIRE theme: colors, typefaces, page art, sound, its wheel, rail and bar |
| `pda_themes/charnel.zs` | `skin.*` | the CHARNEL theme, for BlooM |
| `pda_themes/sanctum.zs` | `skin.*` | THE DARK SANCTUM theme, for Doom |
| `pda_themes/castle.zs` | `skin.*` | the CASTLE theme, for Brutal Wolfenstein |
| `pda_themes/wasteland.zs` | `skin.*` | the WASTELAND theme, for Ashes |
| `pda_themes/praetor.zs` | `skin.*` | the PRAETOR theme, for the Doom 4 conversions |
| `pda_themes/facet.zs` | `skin.*` | the FACET theme, for Siren |
| `pda_themes/map.zs` | `map.*` | the TORCHLIGHT map style, and marks for puzzle items and weapon pieces |
| `pda_themes/relics.zs` | `pda.*`, `PANEL` | RELICS, in Heretic and Hexen: keys, puzzle items and weapon pieces, and whether this map needs them |
| `pda_themes/chronicle.zs` | `pda.*`, `LIST`, `>path` | CHRONICLE: the story texts of Heretic and Hexen |
| `pda_themes/skills.zs` | `guide.*` | SKILLS pages for the game being played |
| `pda_themes/demo.zs` | `pda.*`, every layout | DEMO: an example of everything a tab can do |
| `pda_themes/demoskills.zs` | `guide.*`, every block | SKILLS DEMO: an example of everything a SKILLS page can show |
| `pda_themes/handler.zs` | | puts on the theme made for the game once, and uses a puzzle item for RELICS (`event:`) |

| In | The mod shows |
|---|---|
| Heretic | everything, with headings and selections in green; a leaf turns between pages |
| Hexen | everything, with headings and selections in red; blood runs between pages |
| BlooM | the themes and the map style. Charnel goes on first |
| Brutal Wolfenstein, Ashes | the same. Castle or Wasteland goes on first |
| The Doom 4 conversions | the same. Praetor goes on first |
| Doom and others | the same, and the theme stays as it is |

## Use

Load `pda_themes.pk3` with `pda.pk3`. The first time, Grimoire goes on in Heretic and Hexen, Charnel in BlooM, and each total conversion's theme in its game.

| Setting | Place |
|---|---|
| Theme | Settings, The PDA, Theme |
| Each theme's menu, rail or wheel | UI, Navigation; or Settings, The PDA, Navigation |
| Where the menu or the rail stands | UI, Position; or Settings, The PDA, Position |
| A rail's icons alone or with names | UI, Rail Shows; or Settings, The PDA, Rail Shows |
| Map style | MAP, STYLE |

DEMO and SKILLS DEMO show after `pda_dev 1` in the console, until the game closes.

## Building

| Command | Writes |
|---|---|
| `python tools/fetch_fonts.py` | the source typefaces, into `PDA_THEMES_FONTS` (default `E:/tmp/grim/fonts`) |
| `python tools/make_grimoire.py [name...]` | `graphics/grimoire/`: its rail (`index`), bar (`strip`) and wheel; and the icons in `graphics/pdaicon/` |
| `python tools/make_charnel.py [name...]` | `graphics/charnel/` |
| `python tools/make_sanctum.py [name...]` | `graphics/sanctum/`: its rail (`board`, `slot`) and bar (`cornice`, `seat`); and its icons. Needs scipy |
| `python tools/make_conversions.py [theme...]` | `graphics/castle/`, `wasteland/` |
| `python tools/make_praetor.py [part...]` | `graphics/praetor/` |
| `python tools/make_wheels.py [theme...]` | the wheels of Charnel and Wasteland, into `graphics/<theme>/wheel*.png`. Needs VT323 |
| `python tools/make_bars.py [theme...]` | the bars of Charnel and Castle, and Wasteland's menu, into `graphics/<theme>/` |
| `python tools/make_fonts.py [FONT...]` | `graphics/themefont/`, `fontdefs.txt`; named faces alone write their glyphs |
| `python tools/make_sound.py` | `sounds/pda_themes/` |
| `python ../pda/tools/make_clip.py VIDEO -o clips` | `clips/charnel.ivf`, the SKILLS DEMO clip |
| `python ../pda/tools/pack.py . ../../GAMEPLAY/pda_themes.pk3` | the pk3 |

The generators need numpy, Pillow and fontTools.

Two more checks, from the pda directory:

```
python ../joshs_arcade_doom/tools/audit_dependencies.py ../pda_themes
python tools/engine_matrix.py --after ../pda_themes
```

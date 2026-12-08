# PDA Grimoire

A worked example for mod authors: themes for the PDA, for Heretic, Hexen, BlooM and Doom, made only of `Service` answers and this mod's own images, fonts and sound. No file names a PDA class, so the mod loads with the PDA or without it, before it or after it.

The request formats are in the PDA's `DEVELOPING.md`.

## Contents

| File | Requests | Contributes |
|---|---|---|
| `grimoire/skin.zs` | `skin.*` | the GRIMOIRE theme: colours, typefaces, page art, sound and the wheel |
| `grimoire/charnel.zs` | `skin.*` | the CHARNEL theme, for BlooM |
| `grimoire/sanctum.zs` | `skin.*` | the THE DARK SANCTUM theme, for Doom |
| `grimoire/map.zs` | `map.*` | the TORCHLIGHT map style, and marks for puzzle items and weapon pieces |
| `grimoire/relics.zs` | `pda.*`, `PANEL` | RELICS: keys, puzzle items and weapon pieces, and whether this map needs them |
| `grimoire/chronicle.zs` | `pda.*`, `LIST`, `>path` | CHRONICLE: the story texts of Heretic and Hexen |
| `grimoire/skills.zs` | `guide.*`, `VIDEO` | SKILLS pages: the themes, with a clip of each, and the game being played |
| `grimoire/handler.zs` | | puts on the theme made for the game once, and uses a puzzle item for RELICS (`event:`) |

| In | The mod shows |
|---|---|
| Heretic | everything, with headings and selections in green; a leaf turns between pages |
| Hexen | everything, with headings and selections in red; blood runs between pages |
| BlooM | the themes, their SKILLS pages, the map style and RELICS. Charnel goes on first |
| Doom and others | the same, and the theme stays as it is |

## Use

Load `pda_grimoire.pk3` with `pda.pk3`. The first time, Grimoire goes on in Heretic and Hexen, and Charnel in BlooM.

| Setting | Place |
|---|---|
| Theme | Settings, The PDA, Theme |
| Wheel or rail | Settings, The PDA, Navigation |
| Map style | MAP, STYLE |

## Making your own

1. Copy the files you need and rename every `Grim_` class and `grimoire/` path.
2. Change the answers.
3. Enter `pda_dev 1` in the console. Opening the PDA prints each answer it refused and why.
4. Try colours and art without reloading: `set pda_skin_roles "accent=40ff80|navEdge=right"`.

An icon of your own for a PDA destination goes in your archive at the PDA's path with your `iconSuffix`, such as `graphics/pdaicon/pda_tab_map_g.png`. A destination without one keeps the PDA's icon.

## Building

| Command | Writes |
|---|---|
| `python tools/fetch_fonts.py` | the source typefaces, into `GRIM_FONTS` (default `E:/tmp/grim/fonts`) |
| `python tools/make_art.py [name...]` | `graphics/grimoire/`, and the icons in `graphics/pdaicon/` |
| `python tools/make_charnel.py [name...]` | `graphics/charnel/` |
| `python tools/make_sanctum.py [name...]` | `graphics/sanctum/`, and its icons. Needs scipy |
| `python tools/make_fonts.py` | `graphics/grimfont/`, `fontdefs.txt` |
| `python tools/make_sound.py` | `sounds/grimoire/` |
| `python ../pda/tools/make_clip.py VIDEO -o clips` | `clips/`, from a recording named `grimoire_heretic`, `grimoire_hexen`, `charnel` or `sanctum` |
| `python ../pda/tools/pack.py . ../../GAMEPLAY/pda_grimoire.pk3` | the pk3 |

The generators need numpy, Pillow and fontTools.

Two more checks, from the pda directory:

```
python ../joshs_arcade_doom/tools/audit_dependencies.py ../pda_grimoire
python tools/engine_matrix.py --after ../pda_grimoire
```

## Design sources

Grimoire:

| Element | After |
|---|---|
| leather, silver corners | Heretic's title screen |
| small blackletter letters for capitals, green or red | the games' menu font, `FONTB` |
| silver pointer with a red gem | the games' menu cursor |
| gem on a chain, at the player's health | both games' status bars |
| stone ring and red glass | Hexen's round portal seal |
| the wheel | the volvelle, a paper calculating wheel bound into medieval books |
| dark page, silver text, gold headings | the Black Hours (Morgan Library MS M.493) |
| the circle behind each page | the pentacles of the Key of Solomon: names written round inside a double circle |

Charnel:

| Element | After |
|---|---|
| a steel wall, eaten away to meat and pipes between pages | BlooM's animated walls |
| tall lettering, low crossbars | BlooM's menu, and the Glasgow School it comes from |
| grey names, the open one red behind a skull | BlooM's menu |
| the smear behind it, the splash behind the page | BlooM's class screen |
| pewter bar with red figures | the status bar of Blood |

The Dark Sanctum:

| Element | After |
|---|---|
| green marble, a horned face carved in it, a pentagram scrawled over that | Doom's hell |
| the hanged | the bodies on chains in Doom's hell |
| the wheel, and the window that breaks between pages | the rose windows of Gothic cathedrals |
| blackletter drawn in pixels | Jacquard 24 |

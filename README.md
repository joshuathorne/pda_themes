# PDA Themes

For Players: 4 Additional themes for Heretic, Bloom, Ashes 2063, and Wolfenstein.

For Developers: Code examples to define custom PDA themes, tabs, skill entries (tutorials), and map themes.


## Requirements

- The PDA (`pda.pk3`), loaded before or after this mod.
- GZDoom 4.12.2 or later, VKDoom or UZDoom.

## Use

The first time the mod loads in one of these games, the PDA switches to that game's theme.

| Theme | Game | Between pages | Navigation |
|---|---|---|---|
| GRIMOIRE | Heretic, Hexen | A page turns (Heretic) or blood runs (Hexen) | Wheel |
| CHARNEL | BlooM | A steel plate rots to meat | Menu |
| CASTLE | Brutal Wolfenstein | Blood runs down the screen | Menu |
| WASTELAND | Ashes 2063, Ashes: Afterglow | Text decodes from figures to letters | Wheel |

- Pick a theme, navigation and position on the UI tab or in Options > PDA Settings.
- The TORCHLIGHT map style draws the automap in gold ink and marks puzzle items and weapon pieces. Pick it with MAP's STYLE button.

In Heretic and Hexen:

- RELICS lists keys, puzzle items and weapon pieces, and which ones this map needs. Enter on a carried puzzle item uses it.
- CHRONICLE holds the game's story texts, chapter by chapter.
- SKILLS gains HERETIC and HEXEN pages.

With Gun Bonsai loaded, SKILLS gains GUN BONSAI pages: how weapons earn XP and level up, the upgrade kinds, and its keys. Its figures follow Gun Bonsai Options.

## Developers

Mods add themes, map styles, tabs, SKILLS pages and ARMORY pages as Services, which load with or without the PDA.

- [DEVELOPING.md](DEVELOPING.md): start, Services, load order, troubleshooting, this module's files and build.
- [docs/](docs/): a guide per protocol: themes (with their own menu sounds and page transitions), tabs, SKILLS pages, ARMORY pages, map styles, classes and widgets.
- Options > PDA Themes > Demo Tab and Pages adds the DEMO tab, the SKILLS DEMO pages and the SHUTTER theme: an example of each tab layout and SKILLS block, and a transition a theme draws.

## Credits

- Typefaces, SIL OFL 1.1 (`OFL.txt`): Texturina, Manufacturing Consent, Voltaire, VT323, Noto Sans Symbols. BLOCK is drawn for this mod.
- Icons: Font Awesome 6 Free Solid, CC BY 4.0, https://fontawesome.com.
- `credits.txt` lists each source.

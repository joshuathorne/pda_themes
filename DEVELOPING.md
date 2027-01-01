# Developer guide

For authors of mods that add to the PDA (`pda.pk3`). This module is the example: each guide points to the file here that does what it describes.

## Start

1. Make this your mod's `zscript.txt`, under a class name of your own. It adds a theme, a tab and a SKILLS page:

```zscript
version "4.12"

class MyMod_PDA : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		// A theme
		if (request == "skin.name")  return "MY MOD RED";
		if (request == "skin.base")  return "plain";
		if (request == "skin.roles") return "accent=ff4040|rule=802020";

		// A tab
		if (request == "pda.tab")    return "MY MOD;75";
		if (request == "pda.layout") return "PANEL";
		if (request == "pda.head")   return "1|MONSTER";
		if (request == "pda.row")    return "DoomImp;IMP;FIREBALLS";
		if (request == "pda.card")   return "IMP|60 health";

		// A SKILLS page
		if (request == "guide.entries") return "MY MOD;mm";
		if (request == "guide.page" && s == "mm")
			return "HEAD;MY MOD|TEXT;How to play it.|KEYS;USE=+use";

		return "";
	}

	override int GetIntUI(String request, String s, int i, double d,
						  Object o, Name n)
	{
		return request == "pda.rows" ? 1 : 0;
	}
}
```

2. Load your mod with `pda.pk3`, in any order.
3. Load this module too, and turn on Options > PDA Themes > Demo Tab and Pages (`pda_themes_demo`) for the DEMO tab, the SKILLS DEMO pages and the SHUTTER theme. Enter `pda_dev 1` in the console, and opening the PDA prints each answer it refused, and why.

## Guides

| To add | Guide | Examples |
|---|---|---|
| a theme: colors, typefaces, art, sound, navigation, a transition of your own | [Themes](docs/themes.md) | [grimoire.zs](pda_themes/grimoire.zs), [charnel.zs](pda_themes/charnel.zs), [castle.zs](pda_themes/castle.zs), [demoturn.zs](pda_themes/demoturn.zs) |
| a tab | [Tabs](docs/tabs.md) | [demo.zs](pda_themes/demo.zs), [relics.zs](pda_themes/relics.zs), [chronicle.zs](pda_themes/chronicle.zs) |
| SKILLS pages | [SKILLS pages](docs/skills.md) | [demoskills.zs](pda_themes/demoskills.zs), [skills.zs](pda_themes/skills.zs) |
| a map style, and icons or colors for actors on the map | [Map styles](docs/maps.md) | [map.zs](pda_themes/map.zs) |
| HUD elements and picture settings for LAYOUT | [LAYOUT](docs/layout.md) | [layout.zs](pda_themes/layout.zs) |
| a weapon's modes, card lines, clip pages and loadout upgrades for ARMORY and LOADOUT | [ARMORY and LOADOUT](docs/armory.md) | |
| a tab you draw yourself, an end-of-level page | [Classes](docs/classes.md), [Widgets](docs/widgets.md) | |

All but the last row are Services, which need nothing of the PDA's: the mod loads with it or without it. The last row subclasses the PDA's classes, and such a mod fails to load without `pda.pk3`.

The guides cite the PDA's sources as `pda_classes/`. They are inside `pda.pk3`, which opens as a zip file.

## This module

Every file is a Service answer, or an image, font or sound of this mod's own. No file names a PDA class, so the mod loads with the PDA or without it, before it or after it.

| File | Requests | Contributes |
|---|---|---|
| [grimoire.zs](pda_themes/grimoire.zs) | `skin.*` | GRIMOIRE: colors, typefaces, page art, menu sounds of its own (`soundSet`), its wheel, rail and bar |
| [charnel.zs](pda_themes/charnel.zs) | `skin.*` | CHARNEL, for BlooM |
| [castle.zs](pda_themes/castle.zs) | `skin.*` | CASTLE, for Brutal Wolfenstein |
| [wasteland.zs](pda_themes/wasteland.zs) | `skin.*` | WASTELAND, for Ashes |
| [map.zs](pda_themes/map.zs) | `map.*` | TORCHLIGHT, and marks for puzzle items and weapon pieces |
| [relics.zs](pda_themes/relics.zs) | `pda.*`, `PANEL` | RELICS, in Heretic and Hexen: keys, puzzle items and weapon pieces, and whether this map needs them |
| [chronicle.zs](pda_themes/chronicle.zs) | `pda.*`, `LIST`, `>path` | CHRONICLE: the story texts of Heretic and Hexen |
| [skills.zs](pda_themes/skills.zs) | `guide.*` | SKILLS pages for the game being played |
| [layout.zs](pda_themes/layout.zs) | `layout.*` | LAYOUT's HUD elements, picture settings and settings felt in play, for public mods that answer none themselves |
| [demo.zs](pda_themes/demo.zs) | `pda.*`, every layout | DEMO: an example of everything a tab can do, while `pda_themes_demo` is on |
| [demoskills.zs](pda_themes/demoskills.zs) | `guide.*`, every block | SKILLS DEMO: an example of everything a SKILLS page can show, while `pda_themes_demo` is on; its LINK opens this mod's options |
| [demoturn.zs](pda_themes/demoturn.zs) | `skin.*`, `skin.turn` | SHUTTER: a transition its Service draws from an image and fills, listed while `pda_themes_demo` is on |
| [MENUDEF.txt](MENUDEF.txt) | | Options > PDA Themes: Demo Tab and Pages |
| [sndinfo.txt](sndinfo.txt) | | Each theme's `cue`, and GRIMOIRE's menu sounds with their `$rumble` lines |
| [handler.zs](pda_themes/handler.zs) | | Puts on the theme made for the game, once (`pda_themes_worn`); uses a puzzle item for RELICS (`event:`) |

## Services

`Service` is an engine class (`wadsrc/static/zscript/engine/service.zs`). Subclass it and override:

| Method | Returns |
|---|---|
| `String GetStringUI(String request, String s, int i, double d, Object o, Name n)` | string answers |
| `int GetIntUI(String request, String s, int i, double d, Object o, Name n)` | counts and indices |

Both are `virtual ui`. `request` is the verb, such as `"pda.row"`. The PDA passes a path or key in `s` and a row index in `i`. Return `""` or `0` for any request you do not answer.

ARMORY and LOADOUT ask through `String GetStringData(...)`, the same with `virtual clearscope`, since LOADOUT also asks in play ([ARMORY and LOADOUT](docs/armory.md)).

- Discovery: the PDA walks every Service with `ServiceIterator.Find("")`. A Service needs no registration. Register an `EventHandler` in your mod with `AddEventHandlers` in MAPINFO GameInfo.
- Scope: answers run in ui scope. A ui override may write a mod cvar and call `EventHandler.SendNetworkEvent`.
- Caching: a field takes its class's scope and `Service` has none, so a Service field is plain data and writable from `GetStringUI` when the mod's root ZSCRIPT lump declares `version "2.4"` or later (`zcc_compile.cpp:1498-1516`). An `#include`d file inherits the root lump's version (`zcc_parser.cpp:323`), so a `version` line anywhere else changes nothing; below 2.4, every field is play. One instance lives for the session, so a field caches across opens.
- Class lookup: resolve an optional class through a `Name` or `String` variable. A Name literal in a `class<T>` cast binds at compile time.

### Separators

Protocols nest separators, outer to inner:

| Separator | Splits |
|---|---|
| `\|` | records |
| `;` | fields of a record |
| `,` | items inside a field |
| `=` | a caption from its value (CHAINS, guide `KEYS`) |
| `/` | paces of one move (CHAINS) |

A nested list must use a different separator from its parent; the parent's split consumes it. `String.Split` appends to its array, so clear the array before each split.

### Diagnostics

Set `pda_dev 1` in the console. Each protocol then prints every rejected answer as

```
PDA  <ServiceClass>  <request> -> "<raw answer>"
```

with the reason, and each discovery pass prints a tally: `destinations (pda.*)`, `skins (skin.*)`, `map styles (map.*)`, `guide entries for <role>`, `layout elements (layout.hud)`, `picture settings (layout.picture)`, `settings felt in play (layout.play)`, `weapon modes (armory.modes)`, `card lines (armory.notes)`, `clip pages (armory.pages)`, `loadout upgrades (loadout.upgrades)`. `0 of 0` means no Service answered; `0 of N` means answers arrived and were refused.

## Load order

| Mod type | Order |
|---|---|
| Service only | any |
| subclasses or types a `PDA_` class | after pda.pk3 |

| Load error | Cause |
|---|---|
| `Class <x> has unknown base class PDA_<y>` | a subclass, with pda.pk3 missing or loaded after your mod |
| `Unable to resolve PDA_<x> as a type.` | a `PDA_` typed field or variable, with pda.pk3 missing or loaded after your mod |
| `Class name PDA_<x> already exists` | your mod ships a copy of a PDA class (`zcc_compile.cpp:882`) |

## Cvars

The PDA publishes these for any mod to read; they are `nosave noarchive`.

| Cvar | Value |
|---|---|
| `pda_map_pack` | the mapset's name |
| `pda_map_title` | the map's own name, or `""` |
| `pda_sound_set` | the worn theme's `soundSet`, or `""` ([Sounds](docs/themes.md#sounds)) |

### Save notes

`pda_save_notes` is a public cvar. To annotate a save in the LOAD list, append a `KEY>NOTE` claim to it, after a `|` when the cvar is not empty.

- KEY is the save's file name without directory, such as `auto01.zds`. A note cannot contain `|` or `>`.
- Append the claim as you request the save, or within a second of its write. The PDA binds it to that write and drops a claim no save answers within 3 seconds of play without a menu (`pda_classes/screens/savestamp.txt`, `CLAIM_SLACK` and `CLAIM_TICS`).
- The note goes when its file is overwritten or deleted.

## Practice maps

A Service that answers `GetIntData("practice.map", mapName)` with 1 marks that map as practice: the PDA records no finds there and never autosaves on it (`pda_classes/shell/bridge.txt`, `PDA_Bridge.Practice`). `mapName` is the lump name, such as `MAP01`.

## Troubleshooting

Turn on `pda_dev 1` first. A theme's troubles are in [Themes](docs/themes.md#checks).

| Symptom | Cause | Fix |
|---|---|---|
| Service destination missing, tally `0 of 0` | Service not loaded, or the request string is misspelled | check the pk3 is in the stack and the verb is `pda.tab` |
| tally `0 of N` | answer refused | read the reason line above the tally |
| `PDA_SharedTab` subclass missing | `Label()` is `""`, `Contexts()` excludes the current context, or `Listed()` is false | fix the override |
| `PDA_Tab` subclass missing | direct `PDA_Tab` subclass | extend `PDA_SharedTab` |
| wrong or blank icon | bare lump name | full path with extension |
| fields land in the wrong place | a nested list reuses its parent's separator | use `\|`, `;`, `,` in that order |
| `Expression must be a modifiable value` on a field write in `GetStringUI` | the field or its class is declared `play`, or the mod's root ZSCRIPT lump has no `version` line (parses as 2.3) | drop `play`, or add `version "2.4"` or later to the root ZSCRIPT lump |
| `event:` does nothing at an intermission | network events need a level or title map | write a cvar from `pda.open` instead |
| guide child at top level | PARENT key not in your entries, or child listed before parent | fix the key or the order |
| tint has no effect | `Color(r, g, b)` has alpha 0 | `Color(a, r, g, b)` or `AARRGGBB` |
| Enter acts on what the mouse rests on | `Activate()` reads hover state for both inputs | choose with `ActTarget` |
| `Attempt to redefine` | two members differ only in case | rename one |
| EventHandler never runs | not registered | add it to `AddEventHandlers` in your MAPINFO |

## Checks

Compile your mod against the PDA without starting a game:

```
uzdoom.exe -iwad DOOM2.WAD -file pda.pk3 -file <your mod> -norun -nosound -stdout
```

Exit 57 (1337 in PowerShell) is clean; 127 is script errors. Read the output for `Script error`, `Execution could not continue`, `unknown base class`, `Unable to resolve` and `Attempt to override non-existent virtual function`.

The PDA loads on GZDoom 4.12.2 and newer, UZDoom and VKDoom. `PDA_EngineCaps` (`pda_classes/engine/caps.txt`) answers for episodes, skills, archives and option rows on every supported engine. Call it in place of `AllEpisodes`, `AllSkills`, `Wads.GetLumpContainer`, `Wads.GetContainerName` and `Font.GetChar`, which an older engine fails to compile.

## Building this module

Run from this folder. The generators need numpy, Pillow and fontTools.

| Command | Writes |
|---|---|
| `python tools/fetch_fonts.py` | The source typefaces, into `PDA_THEMES_FONTS` (default `tools/fonts`). Add Font Awesome 6 Free Solid there for `make_grimoire.py` |
| `python tools/make_grimoire.py [name...]` | `graphics/grimoire/`: its rail (`index9`), bar (`strip9`) and wheel; and the icons in `graphics/pdaicon/` |
| `python tools/make_charnel.py [name...]` | `graphics/charnel/` |
| `python tools/make_conversions.py [theme...]` | `graphics/castle/`, `graphics/wasteland/` |
| `python tools/make_wheels.py [theme...]` | The wheel of Wasteland, `graphics/wasteland/wheel*.png`, and the palettes `make_bars.py` draws with. Needs VT323 |
| `python tools/make_bars.py [theme...]` | Charnel's and Castle's bars and Wasteland's channel list, into `graphics/<theme>/` |
| `python tools/make_fonts.py [FONT...]` | `graphics/themefont/` and `fontdefs.txt`; named faces alone write their glyphs |
| `python tools/make_faceink.py .` | `pda_faceink.txt`; rerun when a face changes |
| `python tools/make_sound.py [name...]` | `sounds/pda_themes/`; `grimoire` makes GRIMOIRE's menu sounds alone, into `sounds/pda_themes/grimoire/` |
| `python tools/pack.py . pda_themes.pk3` | The pk3 |

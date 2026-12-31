# Tabs

A Service that answers `pda.tab` gets a tab, which the PDA's source calls a destination. The PDA draws it; the Service supplies data.

| Example | Shows |
|---|---|
| [demo.zs](../pda_themes/demo.zs) | every layout, every `pda.open` answer, rows that change, pictures and animated actors. Turn on Options > PDA Themes > Demo Tab and Pages and open DEMO |
| [relics.zs](../pda_themes/relics.zs) | `PANEL`: a tab that only some games have, rows built from the engine's classes, and an event |
| [chronicle.zs](../pda_themes/chronicle.zs) | `LIST`: pages inside a tab, and text cached in the Service |

## Verbs

| Call | `s` | `i` | Answer |
|---|---|---|---|
| `GetStringUI("pda.tab")` | | | `"LABEL;ORDER;CONTEXTS;ICON"`; `""` opts out |
| `GetStringUI("pda.layout", path)` | path | | `"LIST"`, `"PANEL"`, anything else is a grid |
| `GetStringUI("pda.head", path)` | path | | one heading line, or `"FIGURE\|SUBLINE"` |
| `GetIntUI("pda.rows", path)` | path | | row count |
| `GetStringUI("pda.row", path, n)` | path | row | `"CLASS;NAME;SUB;CHAINS"` |
| `GetStringUI("pda.card", path, n)` | path | row | `"TITLE\|LINE\|LINE..."` |
| `GetStringUI("pda.art", path, n)` | path | row | `"path\|path..."`, or `""` |
| `GetStringUI("pda.open", path, n)` | path | row | action on Enter; see below |

## pda.tab fields

| Field | Required | Value |
|---|---|---|
| LABEL | yes | rail text |
| ORDER | no | rail position, ascending; default 100 |
| CONTEXTS | no | bitmask; default 7; 0 also means 7 |
| ICON | no | texture path with extension inside your pk3; the page's `IconFor(tab)` wins over it |

An icon is a 72 pixel square. A theme with `iconSuffix` tries that file first: BARE-ASS IN HELL, with `iconSuffix=_r`, shows `demo_r.png` for `demo.png`.

| Context | Bit |
|---|---|
| intermission (`PDA_Page.CTX_INTERMISSION`) | 1 |
| in a level (`CTX_LEVEL`) | 2 |
| title screen (`CTX_TITLE`) | 4 |
| all (`CTX_ALL`) | 7 |

Write the number in a Service. Naming `PDA_Page` makes pda.pk3 a compile-time dependency.

Rail orders in use (ties sort by label, then class name):

| Order | Destination |
|---|---|
| 5, 6 | NEW GAME, LOADOUT |
| 10-50 | THIS MAP, PROGRESS, MAP, BESTIARY, ARMORY, EQUIPMENT, SKILLS |
| 57, 58, 59 | RELICS, CHRONICLE, DEMO (this module) |
| 71-76 | other mods |
| 790, 800, 801, 805, 810, 900-990 | CARDS, SETTINGS, a mod's settings from the game's main menu, the game's help pages, LAYOUT, SAVE, LOAD, UI, QUIT |

Pick an order that no other mod uses: 60 to 799 for a Service, 60 to 990 for a [tab you draw yourself](classes.md). The rail shows 17 labeled rows (`TAB_H` 62 in a 1080 design height) or 31 with the skin role `railIconsOnly` at full height; with more, every row shrinks to fit (`pda_classes/widgets/tabs.txt`, `Layout`).

## Rows

| Field | Value |
|---|---|
| CLASS | actor class name, animated live in the cell; empty draws the row's first `pda.art` texture |
| NAME | caption |
| SUB | second line |
| CHAINS | optional comma list of state labels, replacing Spawn/See/Missile/Melee |

A CHAINS entry is one of:

| Form | Effect |
|---|---|
| `Label` | plays that state chain |
| `CAPTION=Label` | plays it under a caption |
| `CAPTION=A/B/C` | one move at several durations, shown as a PACE control |
| `CAPTION=!Label` | plays once, then returns to the interrupted chain |

## Layouts

| `pda.layout` | Shape | Use for |
|---|---|---|
| `GRID` (default) | cells above, card below | pictures with short cards |
| `LIST` | one full-width line per row | long lists |
| `PANEL` | subject, facts, shelf; one picture size for every row | a roster of things: creatures, weapons, people |

## pda.open

| Answer | Effect |
|---|---|
| `""` | Enter pages the row's pictures |
| `">SUBPATH"` | navigates to SUBPATH; Esc returns with the cursor kept |
| `"map:LUMP"` | starts that map after a yes/no prompt; refused on screen in a netgame or when no loaded archive has the map |
| `"event:NAME,a,b,c"` | `SendNetworkEvent(NAME, a, b, c)`; delivered only in a level or a title map (`events.cpp:383`) |
| `"tab:CLASS,ARG"` | focuses the first destination of CLASS and calls its `Handoff(ARG)` |

A click on an unselected cell selects it; a click on the selected cell runs `pda.open`.

## Handoff

NEW GAME (`PDA_TabNewGame.Handoff`, `pda_classes/screens/tabnewgame.txt`) takes one argument:

| Argument | Effect |
|---|---|
| `SET=<name>\|PICK=<lump>\|<lump>;<title>\|...` | replaces the map column with that set and picks `PICK` |

## Paths

`path` is a string your Service defines. `""` is the root. The PDA passes back whatever `">SUBPATH"` you last returned. Answers may read state. The PDA reads `pda.layout` when a path opens, and a row's CLASS on that row's first draw, keeping its animation until the path opens again. It reads `pda.head`, `pda.rows`, `pda.row`, `pda.card` and `pda.art` every frame, so rows may come and go while a path is open, and it keeps cursor and scroll state itself. `pda.open` runs once per activation (`PDA_ModuleTab.Activate`) and may act.

## Sample

```zscript
class MyMod_RelicService : Service
{
	static const String ROWS[] =
	{
		"DoomImp;IMP;throws fireballs",
		"Demon;PINKY;melee only"
	};

	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "pda.tab")    return "RELICS;75;7;graphics/mymod/relics.png";
		if (request == "pda.layout") return "PANEL";
		if (request == "pda.head")   return "" .. ROWS.Size() .. "|RELICS FOUND";
		if (request == "pda.row")    return (i >= 0 && i < ROWS.Size()) ? ROWS[i] : "";
		if (request == "pda.card")   return "RELIC " .. i .. "|Found on MAP01.";
		if (request == "pda.open")   return "event:mymod_relic," .. i;
		return "";
	}

	override int GetIntUI(String request, String s, int i, double d,
						  Object o, Name n)
	{
		return request == "pda.rows" ? ROWS.Size() : 0;
	}
}
```

## Cache

```zscript
class MyMod_CatalogService : Service
{
	ui Array<String> rows;

	override int GetIntUI(String request, String s, int i, double d,
						  Object o, Name n)
	{
		if (request != "pda.rows") return 0;
		if (rows.Size() == 0) Fill();
		return rows.Size();
	}

	ui void Fill()
	{
		rows.Clear();
		Wads.ReadLump(Wads.CheckNumForFullName("mymod_catalog.txt")).Split(rows, "\n");
	}
}
```

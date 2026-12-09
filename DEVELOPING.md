# Theme guide

For authors of themes and map styles for the PDA (`pda.pk3`). This module is the worked example: its themes are made only of `Service` answers, images, fonts and sounds.

What else a mod can add, such as destinations and SKILLS pages, is in `DEVELOPING.md` inside `pda.pk3`, which opens as a zip file. The sources this guide cites are there too, under `pda_classes/`.

## Start

1. Make this your mod's `zscript.txt`, under a class name of your own:

```zscript
version "4.12"

class MyMod_SkinService : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "skin.name")  return "MY MOD RED";
		if (request == "skin.base")  return "station";
		if (request == "skin.roles") return "accent=ff4040|rule=802020|dim=0.9";
		return "";
	}
}
```

2. Load your mod with `pda.pk3`, in any order, and choose the theme on REPLACE UI.
3. Tune it live, without reloading, then paste the same string into `skin.roles`:

```
set pda_skin_roles "accent=ff4040|rule=802020|dim=0.9"
```

4. Enter `pda_dev 1` in the console. Opening the PDA then prints each answer it refused, and why.

Then, in the order that changes a theme most:

| Step | Roles | Section |
|---|---|---|
| Colours | `ground`, `glass`, `accent`, `select`, `rule`, `ink` | [Roles](#roles) |
| Typefaces | `face`, `headFace`, `textScale`, `goldText` | [Typeface](#typeface) |
| Navigation | `nav`, `navEdge`, and the wheel's art | [Roles](#roles), [Art roles](#art-roles) |
| The page | `groundArt`, `panelArt`, `emblem` | [Art roles](#art-roles) |
| Between pages | one of `bleedArt`, `meltArt`, `rotArt`, `shatterArt`, `leafArt`, `decode`; and `cue` | [Transitions](#transitions) |
| The map | `skin.map` | [Map styles](#map-styles) |

This module's themes:

| Theme | File | Shows |
|---|---|---|
| GRIMOIRE | `pda_themes/grimoire.zs` | a wheel dressed in art; roles that change with the game being played |
| CHARNEL | `pda_themes/charnel.zs` | a list, a status bar along the foot, and the rot |
| THE DARK SANCTUM | `pda_themes/sanctum.zs` | a wheel, a heading face in pixels, and the shatter |

Put one class in a file for each theme. A theme needs its own `skin.name`, since the player's choice is kept by name.

## Services

`Service` is an engine class. The PDA asks every Service loaded, and needs no registering: a class that overrides these two is found.

| Method | Returns |
|---|---|
| `String GetStringUI(String request, String s, int i, double d, Object o, Name n)` | text |
| `int GetIntUI(String request, String s, int i, double d, Object o, Name n)` | numbers |

`request` says what is wanted, such as `"skin.roles"`. Return `""` or `0` for anything else. Answers run in ui scope, and are asked again when the player changes theme, so they may depend on the game being played. Records are joined by `|`, and a role from its value by `=`.

## Themes

A theme, which the protocol calls a skin, is a set of named roles on `PDA_Skin`. Every PDA screen, including screens from other mods, draws through the roles.

### Built-in skins

| `pda_palette` | Constructor | `skin.base` |
|---|---|---|
| | `PDA_Skin.Default()` | `""` or `"default"`: the base of the others, which no player chooses |
| 2 | `PDA_Skin.Plain()` | `"plain"` |
| 3 (default) | `PDA_Skin.Station()` | `"station"` |

`PDA_Skin.ByIndex(i)` returns the constructor for index i.

### Resolution order

1. `pda_skin`: a contributed skin chosen by name.
2. Otherwise the page's `MakeSkin()`, which returns `ByIndex(pda_palette)`.
3. `pda_skin_roles` applies on top of either.

### Requests

| Call | Answer |
|---|---|
| `GetStringUI("skin.name")` | display name, 24 characters or fewer; `""` opts out |
| `GetStringUI("skin.for")` | the game it is made for, shown after its name: `"Hexen"` reads `GRIMOIRE (Hexen)`; `""` shows none |
| `GetStringUI("skin.base")` | base skin; an unknown value uses Default |
| `GetStringUI("skin.roles")` | `"role=value\|role=value"` |
| `GetStringUI("skin.map")` | map roles that apply while this skin is in use, as `map.roles` ([Map styles](#map-styles)) |

Unset roles keep the base skin's value. Later roles win. The player selects the skin at REPLACE UI, at Settings, The PDA, Theme, or with `pda_skin "NAME"`; `pda_skin ""` returns to the page's own.

`pda_skin_roles` applies at once and overrides every other skin (`pda_classes/shell/page.txt`, `Ticker`; `pda_classes/shell/skinservice.txt`, `Resolve`).

### Value formats

| Type | Format |
|---|---|
| Color | `RRGGBB` (opaque) or `AARRGGBB` hex, `#` prefix optional |
| double | decimal, `0.72` |
| int | whole number |
| bool | `1`, `0`, `true`, `false`, `yes`, `no`, any case |
| String | as written |

`inkHover` and `headerInk` read the packed alpha as a tint amount; `AARRGGBB` with alpha `00` applies no tint. In ZScript, `Color(r, g, b)` has alpha 0, so write these two with four arguments (`pda_classes/shell/skin.txt`, `inkHover`).

### Roles

| Group | Roles |
|---|---|
| ground and panels | `ground`, `chassis`, `glass`, `glassEdge`, `well`, `dim` |
| structure | `rule`, `divider`, `scan`, `scanAlpha`, `ruleWeight` |
| selection | `accent`, `accentDim`, `select`, `hover`, `cursor` |
| ink | `ink`, `inkDim`, `inkHover`, `absent` |
| transitions | `glow`, `seek`, `flash`, `flare` |
| graticule | `grid`, `gridAlpha`, `gridDiv`, `gridMajor`, `gridSquare`, `regMarks` |
| wash | `wash`, `washAlpha`, `washFromTop` |
| header | `header` (0 removes the bar), `headerInk`, `headerSplit`, `markInk`, `deviceName` |
| status legend | `statusText`, `statusInk`, `statusLive`, `statusLiveInk` (live shows in a level) |
| panel shape | `panelFill` (0 = outline), `panelScan` (scanlines over it; 0 is none), `cornerCut`, `edgeGround` |
| frame | `frameRules` (0 removes the side rules, corner brackets and the rules around the content) |
| navigation | `nav` (`rail`, `wheel`, or `list`: a name to a line, like a game's menu), `navEdge` (`left`, `right`, `top` or `bottom`; the wheel and the list take a side), `wheelShows` (the most destinations on the wheel at once; 0 is all), `railIconsOnly`, `iconSuffix` |
| type | `face`, `headFace`: FONTDEFS names ([Typeface](#typeface)); `textScale`, the size of all text, and `wheelText`, the navigation's names over that (0.75 to 2); `whiteText`, `grayText`, `dimText`, `goldText`, TEXTCOLO names for the white, grey, dark grey and gold that text is written in; `restText`, one for the navigation's names but the open one, in `headFace`; `typeOn`, headings type themselves out; `textPixel`, font units to one pixel of a face drawn in pixels; `smallCaps`, headings and the navigation as "New Game", for a `headFace` that is hard to read in capitals; `ringScale` |
| sound | `cue`: the SNDINFO name played on a destination change |
| wireframe | `wireAlpha` (0 is off), `wire`: the explored map, turning behind the page |
| bar | `barStats`: the player's face, health and armor on `barArt`, under a list |
| decode | `decode`: between destinations, figures clear off the page in `seek`, and its text turns from figures into letters |
| emblem | `emblemAlpha`, `emblemFrac`, `emblemBiasX`, `emblemSpin` (degrees a second) |

`nav` is the skin's preference. The player's Settings, The PDA, Navigation overrides it. Wheel art is drawn for the left edge and mirrored for the right. With `wheelShows`, the mouse wheel turns the wheel while the pointer is on it.

### Art roles

An art role takes a full image path inside your pk3. An image that does not resolve is reported under `pda_dev 1` and leaves the role empty.

| Role | Draws |
|---|---|
| `groundArt` | the whole screen, cropped to its shape |
| `cornerArt` | the top-left corner, mirrored into the other three: of the screen with the wheel, of the page with a rail |
| `emblem` | a mark washed under the page. It resets `emblemAlpha`, `emblemFrac` and `emblemBiasX`, so set those after it |
| `panelArt`, `plateArt` | nine-slice for each panel's border and the header plate, as `path,left,top,right,bottom` with insets in image pixels |
| `footArt` | repeated along the rule above the footer |
| `lifeArt` | rides `footArt` at the player's health; hidden outside a run |
| `bleedArt` | between destinations: a sheet that runs down the screen and off it. As wide as the screen and 2.6 times its height, opaque from 22% to 74% of the way down |
| `leafArt` | between destinations: the underside of a page that lifts and turns over, its free edge on the left and its fold on the right. `groundArt` is the page's face |
| `meltArt` | between destinations: a sheet as large as the screen, whose columns slide off it as Doom's screen does |
| `shatterArt` | between destinations: a window as large as the screen that lights, cracks from one point, `seek` showing in the cracks, and falls in pieces |
| `rotArt`, `rotArt2` | between destinations: a plate as large as the screen that is eaten through in patches, and what shows under it before that goes too |
| `barArt` | repeated along the foot of the screen, behind the hints and the button: 124 pixels tall |
| `gaugeArt`, `gaugeArt2` | with `barStats`: health and armor as gauges, filled from the left, in place of percentages |
| `faceArt` | the frame of the face beside the gauges |
| `buttonArt`, `buttonOnArt` | nine-slice for a button, and for one that is chosen |
| `rowArt` | nine-slice under the open name of a list |
| `cursorArt`, `cursorArt2` | beside that name; it blinks between the two |

Except for `groundArt`, `emblem`, `bleedArt`, `leafArt`, `meltArt`, `shatterArt`, `rotArt`, the gauges, `faceArt`, the cursors and the nine-slices, an image pixel is a design unit.

| Wheel role | Draws |
|---|---|
| `wheelArt` | the wheel's still part: left edge at the screen's, centred vertically |
| `wheelHubArt`, `wheelRimArt` | parts that turn with the open destination, centred on the wheel |
| `seatArt`, `seatOnArt` | under each icon, and under the open destination's |
| `pointerArt` | at the open destination, centred 214 units from the wheel's centre |

The wheel's centre is 170 units left of the screen, its names run from 262 to 486 units out, its icons sit at 532 and its rim at 580 (`pda_classes/widgets/wheel.txt`). A skin with no wheel art gets the PDA's own, in `well`, `rule`, `select` and `accent`.

Rail and wheel icons take `iconSuffix`: the PDA tries `<stem><suffix><ext>` first, then the declared icon. To redraw the PDA's icons, ship yours at its paths, such as `graphics/pdaicon/pda_tab_map_g.png` for `iconSuffix=_g`.

```zscript
class MyMod_ArtSkin : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "skin.name")  return "MY MOD STONE";
		if (request == "skin.base")  return "plain";
		if (request == "skin.roles")
			return "nav=wheel|face=MYFACE|headFace=MYTITLES"
				.. "|groundArt=graphics/mymod/ground.png"
				.. "|panelArt=graphics/mymod/panel9.png,28,28,28,28";
		return "";
	}
}
```

### Nine-slice art

`PDA_NineSlice` draws corners at fixed size, stretches edges along one axis and the centre along both.

- An edge cell must be constant along the axis it stretches; put detail in the corners.
- Leave 1-3 px between each inset and the art's geometry; filtering bleeds across the seam.
- Bake opacity into the PNG. A transparent centre is supported.
- For a bar with a diagonal end, set top and bottom insets to half the height each.
- Verify by drawing the same art at two sizes and measuring a corner.
- Keep art outside six units of a panel's edge; text starts there.
- The PDA's `tools/make_ui_slices.py` prints `SetPanelArt`/`SetPlateArt` calls with matching insets.

### Typeface

The page draws with `skin.face` when set, otherwise `PDAFACE` (65 units tall), falling back to `BigFont`. Text drawn through `page.PText` is scaled by `PageFont height / face height`, so any height works; include in it the space to leave between two lines, since prose sets one line against the next. `headFace` draws headings and the navigation's names, at `face`'s scale. A taller `headFace` makes larger headings. White and grey headings keep its glyphs' own colours. It needs `face` set. With `textPixel`, sizes round so that each pixel of the letters covers whole screen pixels, and an outline is one of those pixels (`PDA_Text.Snap`); draw both faces at one pixel size. Destination names are capitals, so map A-Z to readable forms. A PNG font with flat white glyphs needs `MinLuminosity 0` and `MaxLuminosity 255` in FONTDEFS; without them `CR_` colours render dark (the PDA's `fontdefs.txt`, `UACTEXT`).

## Map styles

A map style sets how the MAP tab and the automap overlay draw. The player picks one with the STYLE button, M on the MAP tab, or the Map: Style key.

### Map requests

| Call | Answer |
|---|---|
| `GetStringUI("map.name")` | display name, 24 characters or fewer, unique; `""` opts out |
| `GetStringUI("map.base")` | `"lights"`, `"diorama"` or `"classic"`; any other value is Lights |
| `GetStringUI("map.roles")` | `"role=value\|role=value"`; an unset role keeps the base's value |

```zscript
class MyMod_MapService : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "map.name")  return "NIGHT VISION";
		if (request == "map.base")  return "lights";
		if (request == "map.roles") return "wall=2f7f4f|awake=f0ff60|asleep=2fbf5f|you=90ffb0";
		return "";
	}
}
```

Select it from the console with `pda_map_style 3` and `pda_map_theme "NIGHT VISION"`. Tune live, then paste the same string into `map.roles`:

```
set pda_map_roles "awake=f0ff60|glow=1.2"
```

Roles apply in this order: the skin's `skin.map`, the style's `map.roles`, then `pda_map_roles`.

### Map roles

Colours are `RRGGBB`. A number outside its range takes the nearest limit.

| Role | Value | Sets |
|---|---|---|
| `wall`, `edge` | colour | walls and inner edges; unset, the skin's `rule` and `inkDim` |
| `secret`, `missed` | colour | found and missed secrets |
| `key` | colour | a key or lock that LOCKDEFS gives no colour |
| `awake`, `asleep` | colour | monsters; Classic draws both in `asleep` |
| `friend` | colour | friendly monsters; unset, the skin's `accent` |
| `item` | colour | items |
| `you` | colour | the player, their light and view cone |
| `cone` | 0 to 0.95 | view cone opacity at the player; 0 hides it. Lights and Diorama |
| `coneReach` | 0 to 2048 map units | view cone length |
| `dark` | 0 to 1 | opacity of an unlit wall over a lit one. Lights |
| `lampReach` | 0 to 2048 map units | the player's light on walls. Lights |
| `awakeReach`, `asleepReach` | 0 to 512 map units | a monster's light on walls. Lights |
| `keyReach` | 0 to 2048 map units | a key's light on walls. Lights |
| `pulse` | 0 to 1 | depth of an awake monster's pulse. Lights |
| `glow` | 0.25 to 4 | glow size over the standard. Lights |
| `glowArt`, `baseArt` | image path | the glow (Lights) and the round base (Diorama): white, square, shaped by alpha |

### Actor marks

A Service can change how an actor class shows, in every style.

| Call | Answer |
|---|---|
| `GetIntUI("map.marks")` | 1 to be asked for marks |
| `GetStringUI("map.mark", className)` | `"field=value\|field=value"`, or `""` for no change |

| Field | Value |
|---|---|
| `name` | 24 characters or fewer, in the map's legend; `art` needs one |
| `color` | `RRGGBB`: its mark, and its light in Lights |
| `art` | image path: an icon in place of its figure or marker, and over its glow in Lights |
| `hide` | `1` leaves it off the map |

The map shows monsters, items and keys; a mark adds no other actor. It asks once for each class, the chosen style's Service first, and takes the first answer. The legend lists up to 4 names; give one name to several classes to share an entry.

## Drawing a theme

Text:

- Text sits on everything. Keep `groundArt` darkest where the page is read, about 0.6 of the way across, and give the foot of it no bright detail: hints are read there.
- `CR_` colours come from a glyph's luminance. Shade text glyphs from light at the head to grey at the foot; flat white turns gold text lemon.
- White and grey headings keep the glyphs' own colours, so paint `headFace` as it should look at rest. A `TEXTCOLO` colour for `goldText` sets how the chosen name and the figures look.
- Blackletter in capitals cannot be read: map A-Z to small letters, or set `smallCaps`.
- Names on the wheel and the list are the largest text: try `wheelText` at 1.5 to 2, and `wheelShows` at 9.

Images:

- The player may draw 2D without filtering or mipmaps (`gl_texture_filter 0`). Draw art at the size it shows on a 1080 screen, or twice that, and look at it at 2560 by 1440.
- A photograph or a painting goes in as `.jpg`; anything with transparency as `.png`.
- `cornerArt` is mirrored into the other corners, so nothing in it can have a right way up.

Draw every image and sound yourself, or use one whose licence allows it, and credit it. Show a game's own art by naming its texture, so that the player's copy supplies it.

## Transitions

A theme takes one. The order they win in: `decode`, `bleedArt`, `meltArt`, `rotArt`, `shatterArt`, `leafArt`; with none, the PDA's seeker lines.

| Role | Length | The new page |
|---|---|---|
| `decode` | 0.5 s | shows through figures as they clear |
| `meltArt` | 0.7 s | is under the sheet that melts off it |
| `leafArt` | 0.9 s | is under the leaf that turns |
| `rotArt`, `rotArt2` | 0.9 s | is under the plate, and under what the plate covered |
| `shatterArt` | 1.0 s | is behind the window; `seek` is the colour of the cracks |
| `bleedArt` | 1.1 s | waits until the sheet covers the screen |

`cue` plays as it starts. The window breaks 0.2 s in, and the sheet covers the screen at 0.5 s, so a sound can meet them.

## Checks

Compile your mod against the PDA without starting a game:

```
uzdoom.exe -iwad DOOM2.WAD -file pda.pk3 -file <your mod> -norun -nosound -stdout
```

Exit 57 (1337 in PowerShell) is clean; 127 is script errors.

| Symptom | Cause | Fix |
|---|---|---|
| the theme is not listed | the Service is not loaded, or the name is over 24 characters | `pda_dev 1` prints the reason |
| a role does nothing | it is misspelt, or a later role replaces it: `emblem` resets `emblemAlpha`, `emblemFrac` and `emblemBiasX` | `pda_dev 1`; set them after `emblem` |
| an image is missing | a bare lump name, or no extension | the full path inside the pk3 |
| text is dark in every colour | a flat white face without luminosity | `MinLuminosity 0` and `MaxLuminosity 255` in FONTDEFS |
| a panel's border runs through its text | `panelArt` reaches more than six units in | keep it outside that |

Look at every destination at 16:9, 21:9 and 4:3, in a level and from the title, with the navigation on each edge the theme allows.

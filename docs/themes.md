# Themes

A theme, which the protocol calls a skin, is a set of named roles on `PDA_Skin`. Every PDA screen, including screens from other mods, draws through the roles.

## Start

1. Answer three requests:

```zscript
version "4.12"

class MyMod_SkinService : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "skin.name")  return "MY MOD RED";
		if (request == "skin.base")  return "plain";
		if (request == "skin.roles") return "accent=ff4040|rule=802020|dim=0.9";
		return "";
	}
}
```

2. Choose the theme on UI.
3. Tune it live, without reloading, then paste the same string into `skin.roles`:

```
set pda_skin_roles "accent=ff4040|rule=802020|dim=0.9"
```

In the order that changes a theme most:

| Step | Roles | Section |
|---|---|---|
| Colors | `ground`, `glass`, `accent`, `select`, `rule`, `ink` | [Roles](#roles) |
| Typefaces | `face`, `headFace`, `textScale`, `goldText` | [Typeface](#typeface) |
| Navigation | `nav`, `menuEdge`, `railEdge`, and the menu's, rail's and wheel's art | [Roles](#roles), [Art roles](#art-roles) |
| The page | `groundArt`, `panelArt`, `emblem` | [Art roles](#art-roles) |
| Between pages | one of `bleedArt`, `meltArt`, `rotArt`, `shatterArt`, `leafArt`, `decode`, or your own drawing (`turnDraw`); `turnPace`; and `cue` | [Transitions](#transitions) |
| Menu sounds | `soundSet` | [Sounds](#sounds) |
| The map | `skin.map` | [Map styles](maps.md) |

Examples:

| Theme | File | Shows |
|---|---|---|
| GRIMOIRE | [grimoire.zs](../pda_themes/grimoire.zs) | a wheel dressed in art; a rail of tabs in a frame (`railCellArt`); a bar of seats on a strip (`barStripArt`); roles that change with the game being played; menu sounds of its own for six of the PDA's, the game's for the rest (`soundSet`) |
| CHARNEL | [charnel.zs](../pda_themes/charnel.zs) | a list, a bar whose cells run through its seats (`barCellArt`), a status bar along the foot, and the rot |
| SHUTTER | [demoturn.zs](../pda_themes/demoturn.zs) | a transition its Service draws (`turnDraw`, `skin.turn`): an image cut into slats that shut over the page and open on the next, lit edges as fills, colors kept once as roles; listed while Demo Tab and Pages is on |
| CASTLE | [castle.zs](../pda_themes/castle.zs) | a list with framed icons, a bar of cells that hang from its strip, its own status legend, and the bleed |
| PRAETOR | `pda_classes/shell/praetor.txt`, in pda.pk3 | a list boxed by `rowArt` with a blinking `cursorArt`; panels that carry their own glass (`panelFill=0`), so their cut corners stay cut; a `groundArt` with transparency over the dimmed game; the rot drawn as a burn |
| FACET | `pda_classes/shell/facet.txt`, in pda.pk3 | a `groundArt` of triangles on solid navy (`dim=1.0`), blue in the top-right corner and copper along the foot; the explored level turning behind the page as a wireframe (`wire`); panels cut at the top-right and bottom-left corners (`panelFill=0`); a list marked by `rowArt` alone; copper kept to `statusLiveInk` and the map's keys; the seeker lines make one pass from a corner (`seekPass`), lighting a lattice of triangles behind them |
| EMPLOYEE DATA DEVICE | `pda_classes/shell/edd.txt`, in pda.pk3 | a header across the screen above the navigation (`headerFull`), laid out as Doom 3's (`headerFlip`): the status beside the badge, the device's name with `deviceTag` under it at the right end; a side rail of pills with no icons (`railIcons=0`), a lamp in each cell's art, the names back from the far end (`railNamesEnd`), rows 52 tall centered down the edge (`railRowH`, `railCentered`); panels with folder tabs (`panelTabArt`) over glass darkening toward the foot, every page's lists and grids in them (`filePanels`); controls in their own art: lamp-slot chips, key caps (`keyArt`), a switch's groove and knob (`switchArt`, `knobArt`); beeps for its menu sounds (`soundSet`); in a level the explored map turning behind the page (`wire`), through panel glass light enough to show it |

Put one class in a file for each theme. A theme needs its own `skin.name`, since the player's choice is kept by name.

## The parent

Every theme is built on one parent, `"plain"` (`PDA_Skin.Plain()`): plain grays and the device's behavior, which no player chooses. Any role you leave unset falls back to the parent. The PDA's own themes, BARE-ASS IN HELL, EMPLOYEE DATA DEVICE, FACET, GHOST and PRAETOR, are built on it as yours is.

An empty `pda_skin`, or one naming a theme no loaded mod offers, wears BARE-ASS IN HELL, the PDA's default theme, in the engine's own fonts: NewSmallFont, and the big font of `fonts/bigfont` (`OriginalBigFont`), which a game's FONTDEFS `BigFont` leaves as it is. The name stays in `pda_skin`, so the theme comes back when its mod loads again.

## Resolution order

1. `pda_skin`: a theme chosen by name, the PDA's own or a contributed one.
2. Otherwise the page's `MakeSkin()`; it returns null unless a page overrides it.
3. Otherwise DEFAULT.
4. `pda_skin_roles` applies on top of any of them.

## Requests

| Call | Answer |
|---|---|
| `GetStringUI("skin.name")` | display name, 24 characters or fewer, other than `BARE-ASS IN HELL`; lists show it in capital case (`MY MOD RED` reads `My Mod Red`); `""` opts out |
| `GetStringUI("skin.for")` | the game it is made for, shown after its name: `"Hexen"` reads `Grimoire (Hexen)`; `""` shows none |
| `GetStringUI("skin.base")` | `"plain"`, the parent; any other value is reported under `pda_dev 1` and builds on the parent too |
| `GetStringUI("skin.roles")` | `"role=value\|role=value"` |
| `GetStringUI("skin.turn")` | with `turnDraw`, asked each frame of a transition: draw it ([Drawing a transition](#drawing-a-transition)); the answer is ignored |
| `GetStringUI("skin.map")` | map roles that apply while this skin is in use, as `map.roles` ([Map styles](maps.md)) |

Unset roles keep the parent's value. Later roles win. The player selects the skin at UI, at Settings, The PDA, Theme, or with `pda_skin "NAME"`; `pda_skin ""` returns to the page's own.

`pda_skin_roles` applies at once and overrides every other skin (`pda_classes/shell/page.txt`, `Ticker`; `pda_classes/shell/skinservice.txt`, `Resolve`).

## Value formats

| Type | Format |
|---|---|
| Color | `RRGGBB` (opaque) or `AARRGGBB` hex, `#` prefix optional |
| double | decimal, `0.72` |
| int | whole number |
| bool | `1`, `0`, `true`, `false`, `yes`, `no`, any case |
| String | as written |

`inkHover` and `headerInk` read the packed alpha as a tint amount; `AARRGGBB` with alpha `00` applies no tint. In ZScript, `Color(r, g, b)` has alpha 0, so write these two with four arguments (`pda_classes/shell/skin.txt`, `inkHover`).

## Roles

| Group | Roles |
|---|---|
| ground and panels | `ground`, `chassis`, `glass`, `glassEdge`, `well`, `dim` |
| structure | `rule`, `divider`, `scan`, `scanAlpha`, `ruleWeight` |
| selection | `accent`, `accentDim`, `select`, `hover`, `cursor` |
| ink | `ink`, `inkDim`, `inkHover`, `absent` |
| transitions | colors `glow`, `seek`, `flash`, `flare`; `turnPace`; `turnDraw`, `turnTime`, `turnVeil` for one the theme draws ([Transitions](#transitions)) |
| seeker lines | `seekPass` (the lines make one pass from a corner to the opposite one, another corner at each change, finishing at 0.85 of the change), `seekWake` (a glow behind each line, a share of the span, 0 to 0.5), `seekFacet` (the width of `seekFacetArt`'s triangles in design units, 16 to 400) |
| graticule | `grid`, `gridAlpha`, `gridDiv`, `gridMajor`, `gridSquare`, `regMarks` |
| wash | `wash`, `washAlpha`, `washFromTop` |
| header | `header` (0 removes the bar), `headerInk`, `headerSplit`, `markInk`, `deviceName`; `headerFull` (1: the bar spans the screen above the navigation, which stands below it); `headerFlip` (1: the device's name at the bar's right end with `deviceTag` under it, the status legend beside the badge with no box, the context after it while it clears the name) |
| status legend | `statusText` (STANDING BY), `statusInk`, `statusLive` (CRISIS IN PROGRESS), `statusLiveInk`: live shows in a level. Every theme shows it, in the header bar or, with `header=0`, beside the map line above the button; an empty `statusText` hides it |
| panel shape | `panelFill` (0 = outline), `panelScan` (scanlines over it; 0 is none), `cornerCut`, `edgeGround`; `filePanels` (1: each page stands its lists and grids in file panels: SETTINGS' categories and options, NEW GAME whole, LOADOUT's sets and contents, SKILLS' topics, the shelves and rosters of BESTIARY, ARMORY, EQUIPMENT and a module's PANEL, and the UI page's columns) |
| frame | `frameRules` (0 removes the side rules, corner brackets and the rules around the content) |
| controls | `controlForm`: the shape of switches, chips, slider handles, radio marks, segments and key caps where no `chipArt` dresses them. `flat`, square, the default; `cut`, chamfered as `cornerCut` cuts panels; `pixel`, every corner notched by a pixel step; `bevel`, lit from above in their edge color and shaded below in `well`, a chosen chip pressed in. The state of a switch shows in its knob's side and fill, in every form. Art dresses them where a theme gives it: `chipArt` and `chipOnArt`, and over those `keyArt`, `switchArt` and `knobArt` ([Art roles](#art-roles)) |
| navigation | Every theme has a menu and a rail; a theme that dresses a wheel (`wheelArt`) has the wheel as well. The menu is the destinations' names, as a game's menu: down a side a list, a line each, as wide as its widest name; along the top or bottom a bar of names set in `headFace` when they fit. The rail is icons, with their names unless it shows icons alone: down a side rows, along the top or bottom a bar of icons over names. The wheel stands on the left. The player's UI, Navigation shows one (Menu, Rail, Wheel), or the one `nav` names on Auto; Position puts the menu or the rail on any edge, or on Auto at `menuEdge` or `railEdge`; Rail Shows gives the rail its icons alone or with names, or on Auto `railIconsOnly`. `railFrame` (0: a side rail stands without `navArt`, which then backs the list alone). `railHead` (1: a side rail's names in `headFace`). `railIcons` (0: a side rail's rows with names draw no icons, the names standing between the cell art's left and right bands); `railNamesEnd` (1: the names stand back from the row's far end); `railRowH` (a side rail's row height, design units; 0 keeps 62); `railCentered` (1: a side rail's rows stand centered down its edge). `nav` (`menu`, `rail` or `wheel`), `menuEdge` and `railEdge` (`left`, `right`, `top` or `bottom`, the left when unset), `railIconsOnly`; `iconInk` and `iconInkOn` (colors: the rail's, bar's and wheel's icons drawn as stencils in `iconInk`, the open destination's in `iconInkOn`, for icons that vanish on the theme's seats); `wheelShows` (the most destinations on the wheel at once; 0 is all), `iconSuffix`, `listIcons` (1: a list puts each destination's icon in a frame before its name, in the cursor's place), `railText` (a list's and a side rail's names over their size; unset follows `wheelText`); `barText` (the names' size along the top or bottom, and the resting ones lifted to gray). Bar cells are as wide as each other while every name fits; else each as wide as its name |
| type | `face`, `headFace`: FONTDEFS names ([Typeface](#typeface)); `textScale`, the size of all text, and `wheelText`, the navigation's names over that (0.75 to 2); `whiteText`, `grayText`, `dimText`, `goldText`, TEXTCOLO names for the white, gray, dark gray and gold that text is written in; `warnText`, `badText`, `goodText`, TEXTCOLO names for a save's state on SAVE and LOAD: a save made under other mods and the mods that changed, a save the engine refuses and what is wrong with one, and what a save was made for (unset, the engine's orange, red and green); `restText`, one for the navigation's names but the open one, in `headFace`; `headText`, the color `headFace` is drawn in where it otherwise shows its own colors (headings, the open name, figures), for an engine face such as `OriginalBigFont` whose own colors come from the game's fonts; `typeOn`, headings type themselves out; `textPixel`, font units to one pixel of a face drawn in pixels; `textHalf`, such a face also stands at half steps (2.5 screen pixels to one of its own), for a size between two whole steps; `textPairAt`, the screen size (its shorter side, pixels) from which such a face stands at 2 screen pixels to one of its own at the least, 1 below it (900 when unset), for a face whose cell is too tall to fit a page at 2 on a smaller screen; `headLeast`, the raw scale under which headings are set in `face`, for a `headFace` that cannot be read small (column headings are 0.26, page titles 0.41); `smallCaps`, headings and the navigation as "New Game", for a `headFace` that is hard to read in capitals; `ringScale` |
| sound | `cue`: the SNDINFO name played on a destination change ([Transitions](#transitions)). `soundSet`: the stem of the theme's own menu sounds ([Sounds](#sounds)) |
| wireframe | `wireAlpha` (0 is off), `wire`: the explored map, turning behind the page |
| bar | `barStats`: the player's face, health and armor on `barArt`, under a list |
| decode | `decode`: between destinations, figures clear off the page in `seek`, and its text turns from figures into letters |
| emblem | `emblemAlpha`, `emblemFrac`, `emblemBiasX`, `emblemSpin` (degrees a second) |

`nav` is the skin's preference. The player's Navigation overrides it, Position overrides `menuEdge` and `railEdge`, and Rail Shows `railIconsOnly`; UI shows only the rows the navigation in use takes. A list's and a side rail's art is drawn for the left edge and mirrored for the right: a rail's frame, cells and row art, and its rows' icons and names, a list's names and cursor too. A menu and a rail along the top or bottom draw with the bar roles. With `wheelShows`, the mouse wheel turns the wheel while the pointer is on it.

A side rail is as wide as its longest name needs to stand whole, and at least its usual width at `railText`; a name with a note shrinks into its row instead. Only a rail that stands in `navArt` (`railFrame`) takes the frame's room and rows.

With more destinations than fit: a list shows as many as fit, with a chevron above and below; the bar first closes up its names and shrinks them a little, then shows as many as fit between two arrows; both keep the open destination in view, and the mouse wheel scrolls them round from the end to the start. A side rail draws its rows closer together, and its cell art with them.

## Art roles

An art role takes a full image path inside your pk3. An image that does not resolve is reported under `pda_dev 1` and leaves the role empty.

| Role | Draws |
|---|---|
| `groundArt` | the whole screen, cropped to its shape. On the title screen and at an intermission the player's Opening and Intermission Backdrop settings can show the game's own screen there instead: the ground then dims to let it through, and `groundArt`, `washArt` and `wire` stay off |
| `cornerArt` | the top-left corner, mirrored into the other three: of the screen with the wheel, of the page with a rail |
| `emblem` | a mark washed under the page. It resets `emblemAlpha`, `emblemFrac` and `emblemBiasX`, so set those after it |
| `panelArt`, `plateArt` | nine-slice for each panel's border and the header plate, as `path,left,top,right,bottom` with insets in image pixels |
| `panelTabArt` | a folder tab standing on the top edge of each panel 160 design units tall or more, 40 in from its left; its foot sinks 6 under the edge, so draw the tab 6 deeper than it shows |
| `footArt` | repeated along the rule above the footer |
| `lifeArt` | rides `footArt` at the player's health; hidden outside a run |
| `bleedArt` | between destinations: a sheet that runs down the screen and off it. As wide as the screen and 2.6 times its height, opaque from 22% to 74% of the way down |
| `leafArt` | between destinations: the underside of a page that lifts and turns over, its free edge on the left and its fold on the right. `groundArt` is the page's face |
| `meltArt` | between destinations: a sheet as large as the screen, whose columns slide off it as Doom's screen does |
| `seekFacetArt` | white art of an upright triangle, edge and body in its alpha: with `seekPass`, laid as a lattice of triangles up and down in turn, tinted in `seek`, lit behind the lines and faintly at the cut |
| `seekNodeArt` | where the seeker lines cross, centered, in place of the square; drawn in its own colors |
| `shatterArt` | between destinations: a window as large as the screen that lights, cracks from one point, `seek` showing in the cracks, and falls in pieces |
| `rotArt`, `rotArt2` | between destinations: a plate as large as the screen that is eaten through in patches, and what shows under it before that goes too |
| `barArt` | repeated along the foot of the screen, behind the hints and the button: 124 pixels tall |
| `gaugeArt`, `gaugeArt2` | with `barStats`: health and armor as gauges, filled from the left, in place of percentages |
| `faceArt` | the frame of the face beside the gauges |
| `buttonArt`, `buttonOnArt` | nine-slice for a button, and for one that is chosen |
| `chipArt`, `chipOnArt` | nine-slice for a chip, a key cap and a switch's track, and for the chosen chip and a switch's knob. The knob is `chipOnArt` at the track's height, flush to the end it stands at and dimmed when off, so a slanted or framed end lies on the track's. A key cap's label clears the art's wider end inset. Drawn at a chip's height, 34 design pixels; a theme with button art can name the same images |
| `keyArt` | nine-slice for a key cap, in place of `chipArt`; a cap's label clears its wider end inset |
| `switchArt`, `knobArt` | nine-slice for a switch's track and its knob, in place of `chipArt` and `chipOnArt`; drawn as those are |
| `padArt` | smooth controller buttons in place of the block-drawn ones, the same for every Controller Buttons style. The value is a path stem with nine images beside it, `<stem>24.png`, `28`, `32`, `40`, `48`, `56`, `64`, `80` and `96`: each one row of 29 square cells that size, so a button shows pixel for pixel. Cells, from the left: blank round face; Xbox A, B, X, Y; PlayStation cross, circle, square, triangle; Menu, View, plus, minus; D-pad, its lit arms up, down, left, right; stick at rest; pushed stick, its marks up, down, left, right; plate for any other button; left and right bumper; left and right trigger. Labels are set in `face`. A plate stretches between two ends 0.4 of its height wide |
| `rowArt` | nine-slice under the open name of a list. Without `cursorArt` it alone marks the open name: the list draws no chevron and its names start nearer the edge |
| `navArt` | nine-slice behind the whole list, or framing a side rail where `railFrame` is unset or 1: its rows stand centered on the edge between its top and bottom bands, inside its side bands, and the rail is as wide as its rows and those bands |
| `railCellArt`, `railCellOnArt`, `railCellHotArt` | nine-slice for each row of a side rail, for the open one's, and for the one under the pointer; without `railCellHotArt`, half of the open one shows under the pointer |
| `barStripArt` | nine-slice along the whole bar (a menu or a rail along the top or bottom), drawn for the top edge and mirrored at the bottom. Its top and bottom bands, and 5 units more, are the room the bar keeps clear of its icons and names, so keep them thin; its destinations stand between its left and right bands. Drawn at the bar's height, its ends keep their pictures |
| `barCellArt`, `barCellOnArt` | nine-slice for each destination of the bar, the bar's height, and for the open one's; mirrored at the bottom with the bar, whose icons then stand nearest the screen's edge, so a picture lined up with the icons stays lined up. A menu's bar is shorter than a rail's: art whose top and bottom insets meet stretches its two bands to fill |
| `iconRingArt` | behind each icon of the bar, half as large again as the icon; full when open, faint at rest. The bar keeps room for it between the icon and the name |
| `washArt`, `washes` | a light over `groundArt`: the image's alpha, in a color to each destination in turn (`washes` is `rrggbb,rrggbb,...`); it fades to the next destination's color in a third of a second |
| `iconFrameArt` | nine-slice round each icon of a list with `listIcons`; without it, `well` edged in `rule`, and in `cursor` when open |
| `cursorArt`, `cursorArt2` | beside that name; it blinks between the two. With `cursorMark` set (1), Project Brutality's turning UAC badge stands there in `markInk` while PB is loaded, and these show without it |

Except for `groundArt`, `emblem`, `bleedArt`, `leafArt`, `meltArt`, `shatterArt`, `rotArt`, `seekFacetArt`, the gauges, `faceArt`, the cursors and the nine-slices, an image pixel is a design unit.

| Wheel role | Draws |
|---|---|
| `wheelArt` | the wheel's still part: left edge at the screen's, centered vertically |
| `wheelHubArt`, `wheelRimArt` | parts that turn with the open destination, centered on the wheel |
| `seatArt`, `seatOnArt` | on the wheel, at their own size: under each icon, and under the open destination's |
| `barSeatArt`, `barSeatOnArt` | on the bar, at 1.6 times the icon: under each icon, and under the open destination's, which marks it in place of a fill |
| `pointerArt` | at the open destination, centered 214 units from the wheel's center |

The wheel's center is 170 units left of the screen, its names run from 262 to 486 units out, its icons sit at 532 and its rim at 580 (`pda_classes/widgets/wheel.txt`). Without `wheelArt` a theme offers no wheel.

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

## Nine-slice art

`PDA_NineSlice` draws corners at fixed size, stretches edges along one axis and the center along both.

- An edge cell must be constant along the axis it stretches; put detail in the corners.
- Leave 1-3 px between each inset and the art's geometry; filtering bleeds across the seam.
- Bake opacity into the PNG. A transparent center is supported.
- For a bar with a diagonal end, set top and bottom insets to half the height each.
- Verify by drawing the same art at two sizes and measuring a corner.
- Keep art outside six units of a panel's edge; text starts there.

## Typeface

The page draws with `skin.face` when set, otherwise `PDAFACE` (65 units tall), falling back to `BigFont`. Text drawn through `page.PText` is scaled by `PageFont height / face height`, so any height works; include in it the space to leave between two lines, since prose sets one line against the next. `headFace` draws headings and the navigation's names, at `face`'s scale. A taller `headFace` makes larger headings. White and gray headings keep its glyphs' own colors. It needs `face` set. With `textPixel`, sizes round so that each pixel of the letters covers whole screen pixels, and an outline is one of those pixels (`PDA_Text.Snap`); draw both faces at one pixel size. Destination names are capitals, so map A-Z to readable forms. A PNG font with flat white glyphs needs `MinLuminosity 0` and `MaxLuminosity 255` in FONTDEFS; without them `CR_` colors render dark (the PDA's `fontdefs.txt`, `GHOTEXT`).

The PDA centers the text of buttons, key caps, chips and rows on a face's capitals. A FONTDEFS face reports its full cell to the engine, so list your faces in a `pda_faceink.txt` at your archive's root: `tools/make_faceink.py <your mod dir>` measures the capitals in the glyph images and writes it (Pillow). Rerun it when a face changes. A FONTDEFS face it does not list centers its whole line, which sets capitals high by the depth of the room under them; an engine patch face (BigFont, SmallFont, OriginalBigFont) centers on its E as the engine draws it.

## Drawing a theme

Text:

- Text sits on everything. Keep `groundArt` darkest where the page is read, about 0.6 of the way across, and give the foot of it no bright detail: hints are read there.
- `CR_` colors come from a glyph's luminance. Shade text glyphs from light at the head to gray at the foot; flat white turns gold text lemon.
- White and gray headings keep the glyphs' own colors, so paint `headFace` as it should look at rest. A `TEXTCOLO` color for `goldText` sets how the chosen name and the figures look.
- Blackletter in capitals cannot be read: map A-Z to small letters, or set `smallCaps`.
- Names on the wheel and the list are the largest text: try `wheelText` at 1.5 to 2, and `wheelShows` at 9.

Images:

- The player may draw 2D without filtering or mipmaps (`gl_texture_filter 0`). Draw art at the size it shows on a 1080 screen, or twice that, and look at it at 2560 by 1440.
- A photograph or a painting goes in as `.jpg`; anything with transparency as `.png`.
- `cornerArt` is mirrored into the other corners, so nothing in it can have a right way up.

Draw every image and sound yourself, or use one whose license allows it, and credit it. Show a game's own art by naming its texture, so that the player's copy supplies it.

## Transitions

A theme takes one. The order they win in: `turnDraw`, `decode`, `bleedArt`, `meltArt`, `rotArt`, `shatterArt`, `leafArt`; with none, the PDA's seeker lines.

| Role | Length | The new page |
|---|---|---|
| `turnDraw` | `turnTime`, 0.2 to 3 s; unset is 1 | waits for the first `turnVeil` of the time (0 to 1; unset is 0), then draws under your picture ([Drawing a transition](#drawing-a-transition)) |
| `decode` | 0.5 s | shows through figures as they clear |
| `meltArt` | 0.7 s | is under the sheet that melts off it |
| `leafArt` | 0.9 s | is under the leaf that turns |
| `rotArt`, `rotArt2` | 0.9 s | is under the plate, and under what the plate covered |
| `shatterArt` | 1.0 s | is behind the window; `seek` is the color of the cracks |
| `bleedArt` | 1.1 s | waits until the sheet covers the screen |

`turnPace` plays any of them faster or slower: 2 takes half the time, 0.5 twice the time (0.5 to 2.5; unset is 1).

`cue` plays as it starts. The window breaks 0.2 s in, and the sheet covers the screen at 0.5 s, so a sound can meet them. A `cue` that names an engine sound, such as `menu/change`, plays the theme's own under `soundSet` ([Sounds](#sounds)).

### Drawing a transition

With `turnDraw=1` the theme's Service draws the transition itself. Each frame while it runs, the PDA asks that Service `GetStringUI("skin.turn", box, seed, p)`:

| Argument | Value |
|---|---|
| `stringArg` | the box to draw in, `"x,y,w,h"` in screen pixels: the page under the navigation. The PDA clips to it |
| `intArg` | a seed that changes from one destination change to the next |
| `doubleArg` | how far through the transition it is, 0 to 1, after `turnPace` |

- Draw with `Screen`: `DrawTexture`, `DrawShape`, `Dim`, `DrawText`. The call runs inside the PDA's drawing, and the navigation draws over the box after it.
- Return `""`; the PDA ignores the answer.
- Cover the page by `turnVeil` of the way through: the new destination draws from then on, under your picture.
- Keep `Screen.Dim` inside the box, since it draws past the clip's right and bottom edges (`pda_classes/widgets/layout.txt`, `PDA_Clip.Fill`).
- Keep state between frames in a field of the Service ([Services](../DEVELOPING.md#services), Caching), or derive everything from the seed and `doubleArg`.
- Keep each color once, as a role of the theme, and draw with the same value: `"chassis=" .. STEEL` in `skin.roles`; in the drawing `String hex = STEEL;` then `hex.ToInt(16)`. Read the constant through a local: a method called on a constant fails the JIT at load.

SHUTTER, in [demoturn.zs](../pda_themes/demoturn.zs), closes slats over the page by halfway and opens them on the new destination:

```zscript
class MyMod_ShutterSkin : Service
{
	const STEEL = "0e0c0a";

	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "skin.name")  return "MY MOD SHUTTER";
		if (request == "skin.base")  return "plain";
		if (request == "skin.roles")
			return "chassis=" .. STEEL .. "|turnDraw=1|turnTime=0.7|turnVeil=0.5";
		if (request == "skin.turn")  Shutter(s, d);
		return "";
	}

	private ui static void Shutter(String box, double p)
	{
		Array<String> b;
		box.Split(b, ",");
		if (b.Size() < 4) return;

		int x = b[0].ToInt(), y = b[1].ToInt(), w = b[2].ToInt(), h = b[3].ToInt();
		String hex = STEEL;
		int steel = hex.ToInt(16);

		// Shut by halfway, open by the end.
		double shut = p < 0.5 ? p * 2 : 2 - p * 2;
		double slat = h / 12.0;

		for (int k = 0; k < 12; k++)
		{
			int top = y + int(k * slat);
			int tall = min(int(ceil(slat * shut)), y + h - top);
			if (tall > 0) Screen.Dim(steel, 1.0, x, top, w, tall);
		}
	}
}
```

An image draws the same way. The demo cuts one picture across the box into slats with the engine's clip tags, which the PDA's clip narrows further:

```zscript
TextureID tex = TexMan.CheckForTexture("graphics/mymod/sheet.png", TexMan.Type_Any);
if (tex.IsValid())
	Screen.DrawTexture(tex, false, x, y, DTA_DestWidth, w, DTA_DestHeight, h,
					   DTA_ClipTop, top, DTA_ClipBottom, top + tall);
```

The demo adds a lag from slat to slat, a lit edge on each, and turns the direction with the seed. Turn on Options > PDA Themes > Demo Tab and Pages to wear it, and slow it down to study it with `set pda_skin_roles "turnTime=3|turnPace=0.5"`.

## Sounds

`soundSet` names a stem. For each engine sound the PDA plays, it plays the sound of the same last name under the stem, and the engine's where the stem has none. With `soundSet=pda_themes/grimoire/`, `menu/choose` plays `pda_themes/grimoire/choose`.

| Under the stem | In place of | Plays | Rumble |
|---|---|---|---|
| `tick` | `intermission/tick` | at each step through a tab's grid, pages and views, and as an end-of-level page counts: the PDA's most frequent sound | LIGHT |
| `cursor` | `menu/cursor` | as the cursor moves in SETTINGS and UI | LIGHT |
| `change` | `menu/change` | as a setting changes | LIGHT |
| `choose` | `menu/choose` | as a category, a submenu, a field or a theme opens | HEAVY |
| `advance` | `menu/advance` | as the PDA opens another mod's screen | HEAVY |
| `backup` | `menu/backup` | as a page steps back: a column left, the volume closed | MEDIUM |
| `clear` | `menu/clear` | as a key's binding clears | MEDIUM |
| `invalid` | `menu/invalid` | as the PDA refuses an action | MEDIUM |
| `paststats` | `intermission/paststats` | as an end-of-level page closes | MEDIUM |
| `nextstage` | `intermission/nextstage` | as the arcade's end-of-level page finishes counting, and at its page changes for a theme with no `cue` | MEDIUM |

The engine's are the game's: Doom plays its pistol for `menu/choose`, `menu/advance` and `intermission/tick`; Heretic plays a door closing for `menu/choose` and nothing for `intermission/tick`.

1. Add the role: `soundSet=mymod/`.
2. Define a sound under the stem for each one to replace, in your SNDINFO, with a `$rumble` line for each at the top of the file, above every sound definition:

```
$rumble mymod/choose HEAVY
$rumble mymod/tick   LIGHT

mymod/choose "sounds/mymod/choose.wav"
mymod/tick   "sounds/mymod/tick.wav"
```

3. Wear the theme and walk SETTINGS and a tab's grid.

UZDoom 5 rumbles a menu sound by its name, at the level in the table. Below UZDoom 5 the engine skips the word `$rumble` and reads the rest of the line as a sound definition, the level as its file: the sound's own line further down replaces it, and a `$rumble` line below the sound's definition silences the sound.

A menu sound plays at every step, so keep it short and quiet. Measure the loudest tenth of a second: GRIMOIRE's run from -26 dBFS (`tick`) to -18 (`choose`), against -9.4 for Doom's pistol and -6.2 for Heretic's door. Trim the silence from each file's head: 45 ms of it puts the sound more than a tic after the input.

GRIMOIRE replaces six and leaves `clear`, `invalid` and the two end-of-level sounds to the game ([sndinfo.txt](../sndinfo.txt), [grimoire.zs](../pda_themes/grimoire.zs), `tools/make_sound.py`). The worn theme's stem is published in `pda_sound_set`, `""` for a theme with none.

## Checks

| Symptom | Cause | Fix |
|---|---|---|
| the theme is not listed | the Service is not loaded, or the name is over 24 characters or is `DEFAULT` | `pda_dev 1` prints the reason |
| the device wears BARE-ASS IN HELL, not the theme chosen | `pda_skin` names a theme no loaded mod offers: its mod is not loaded, or the name is spelled differently | `pda_dev 1` prints the name it looked for |
| a role does nothing | it is misspelled, or a later role replaces it: `emblem` resets `emblemAlpha`, `emblemFrac` and `emblemBiasX` | `pda_dev 1`; set them after `emblem` |
| an image is missing | a bare lump name, or no extension | the full path inside the pk3 |
| text is dark in every color | a flat white face without luminosity | `MinLuminosity 0` and `MaxLuminosity 255` in FONTDEFS |
| a panel's border runs through its text | `panelArt` reaches more than six units in | keep it outside that |
| a menu sound plays the engine's | the sound under the stem is misspelled or missing from SNDINFO, or the stem lacks its closing `/` | `soundSet` is the whole prefix: `mymod/`, with `mymod/choose` defined |
| a menu sound is silent below UZDoom 5 | a `$rumble` line below the sound's definition | move every `$rumble` line to the top of SNDINFO |
| a drawn transition shows the page, or nothing | the Service answers no `skin.turn`, or draws outside the clip; `turnDraw` from `pda_skin_roles` asks the worn theme's Service, which may draw none | draw in the box `stringArg` gives, from the Service that answers `skin.name` |
| the new destination shows before the picture covers the page | `turnVeil` is unset or early | set `turnVeil` to the share of `turnTime` your picture takes to cover the box |
| a controller does not rumble on a menu sound | the sound has no `$rumble` line | add one at the level in [Sounds](#sounds) |
| SAVE and LOAD show orange, red and green that clash with the theme | `warnText`, `badText` and `goodText` are unset | declare three TEXTCOLO colors from the theme's own and set them (the PDA's and this mod's themes each do) |

Look at every tab at 16:9, 21:9 and 4:3, in a level and from the title, with the navigation on each edge the theme allows.

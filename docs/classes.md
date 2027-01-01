# Classes

What a mod can add by subclassing the PDA's classes. Such a mod fails to load without `pda.pk3`, and loads after it. A [tab made by a Service](tabs.md) needs neither.

## Drawn tabs

Subclass `PDA_SharedTab`. Declaring the class is enough; the page instantiates every candidate when it opens.

The device the player opens is `CSH_ResultsPage`. Its discovery keeps subclasses of its own tab base and of `PDA_SharedTab`; a direct `PDA_Tab` subclass compiles and never appears (`pda_classes/shell/page.txt`, `Discover`).

### Identity

| Virtual | Default | Purpose |
|---|---|---|
| `String Label()` | `""` | rail text; `""` keeps it off the rail |
| `String Icon()` | `""` | rail icon, full path with extension |
| `String Note()` | `""` | a small line under the name on the rail; the device uses it for MOD SETTINGS |
| `TextureID Picture()` | invalid | a picture of the game's own in place of `Icon()`, drawn in its own colors in every theme and animated (ANIMDEFS) while open or under the pointer; a mod's settings tab shows the main menu's cursor |
| `int Order()` | 100 | rail position; ties sort by label, then class name |
| `int Contexts()` | `CTX_ALL` | where it is offered |
| `bool Listed()` | true | false removes it; checked when the page opens |
| `String HeaderText()` | `""` | non-empty replaces the title bar line while open |
| `bool IsAction()` | false | true: a rail click runs `Activate()` without focusing |
| `bool LandsWhenDead()` | false | true: the device opens here while the player is dead |
| `bool IsTitleExit()` | false | true: at the title the footer names this tab and focuses it |
| `String FootButton()` / `void FootPress()` | `""` / nothing | a footer button in place of the page's while the tab is open, and what its press does |
| `PDA_Skin Sk()` | page skin | palette for this tab |
| `bool Bare()` | false | true hides the ground, rail, header and footer and gives the tab the whole screen; meanwhile the page sets the cvar `pda_watching`, which a mod whose overlays hide under a menu can read by name to draw them. The device never reopens on a bare tab; give it a way back to the device, such as a plate that steps `PDA_Input.viewSeq` |
| `double BareUnit(double W, double H, double u)` | `u` | A bare tab's unit: the page sizes text, picks faces and passes `u` to `Draw` by it. Return more than the device's `u` for a panel that should keep its proportions on a narrow screen |

Do not make a destination class abstract; discovery instantiates every candidate.

### Lifecycle and drawing

| Virtual | Called |
|---|---|
| `OnAttach()` | once, when the page adopts the tab; build widgets here |
| `OnEnter()` / `OnLeave()` | on focus change |
| `Tick()` | every tic for every tab, focused or not, including while the game is paused |
| `Draw(Font f, double left, double right, double top, double u)` | every frame |
| `Handoff(String arg)` | from `pda.open` `"tab:CLASS,ARG"` |

- The device is a menu, so the game is paused while it is open. Animate from `page.pageTic`, which counts page tics and advances while paused.
- The page calls `OnLeave()` on every tab when it closes.
- Take video frames from `PDA_ClipShelf`: call `Show(path)` each frame for the current one. The clip loops, and restarts once it has been off screen for a second.
- A clip with a same-named `.ogg`, `.flac`, `.mp3`, `.opus` or `.wav` beside it gets that file as a soundtrack, which stops the game music (`movieplayer.cpp:531-535`, `:915-917`). The shelf refuses such a clip; `Fault(path)` gives the text the guide shows in its place.

### Input

Input arrives as per-frame deltas.

| Virtual | Input |
|---|---|
| `Nav(int dx, int dy)` | arrows, d-pad |
| `Wheel(int step)` | mouse wheel |
| `Hover(double mx, double my, bool moved)` | pointer position |
| `Drag(double dx, double dy)` | drag delta; read position from `Hover` |
| `Press(bool down)` | button state each frame; default forwards to `NavGrid()` |
| `Activate()` | Enter, click; fires on button down |
| `Remove()` | Del |
| `Toggled()` | secondary action: Shift+Enter, or pad Y |
| `bool Back()` | Esc; true consumes it |
| `bool TypedChar(int ch)`, `bool TypedKey(int key)` | typed input; true consumes it |
| `bool HeldKey(int key, bool down)` | a keyboard key going down, repeating or coming up; true consumes it |
| `TextEntered(String s)`, `TextAborted()` | result of `page.OpenEntry` |
| `Confirmed()` | yes from `page.Confirm` |
| `bool Answered(int mkey, bool fromcontroller)` | `MKEY_Input` or `MKEY_Abort` from a key-capture menu the tab opened; true consumes it |
| `PDA_Grid NavGrid()` | the grid `Press` drives; default the `grid` field |

Enter and a click both call `Activate()`, and hover state stays live under a resting pointer. Choose what to act on by input source:

| Call | Returns |
|---|---|
| `ActTarget(hovered, cursor)` | `hovered` for a click, `cursor` for Enter; do nothing on -1, a click on nothing |
| `ByPointer()` | true inside a click's `Activate()`; test it before acting on a control only the pointer reaches |

In `Hover`, move a cursor only when `moved` is true, so a resting pointer leaves the arrow keys free.

Run a console command with `page.DeferCommand(cmd)`; the page runs it where the engine allows one. The last call before that wins.

Draw the destination's keys with `page.DrawLegend(f, what, keys, left)`: Action - Key pairs on the hint line under the page, ending before the footer button (`PDA_Legend`, widgets.md).

Ask text and yes/no questions through `page.OpenEntry(seed)` and `page.Confirm(question)`; both draw inside the device. An entry holds `PDA_Page.ENTRY_MAX` characters; pass a second argument for another limit, `PDA_Page.ENTRY_FREE` for none. An entry is modal; Esc, a click or a destination change aborts it with `TextAborted()`.

### Sizes

`u = min(H / 1080, W / 1920)`: the design canvas is 1920x1080. Write every size as `n * u`, pads included. Size text with `PDA_Text.Scale(f, designPx, u)` and draw it with `PDA_Text.Draw`. `Scale` never returns less than the `PDA_Text.MIN_TEXT_PX` screen-pixel floor, so measure the layout with the scale it returns. Derive a smaller or multiplied scale with `PDA_Text.Resize(f, scl, k)`, which keeps the floor; a room that holds text grows with the floored text.

`page.PText` takes a raw scale tuned to the 65-unit face and applies the face factor and the floor itself; do not pass it a `PDA_Text.Scale` result. Measure PText text with `page.PWidth(f, s, scl)` and `page.PHeight(f, scl)`, center it in a box with `page.PMidTop(f, scl, top, h)`, and hand `page.PScale(f, scl)` to anything that draws or fits with `PDA_Text` (`Fit`, `Segments`, `ValueWell`, `BreakLines` widths).

### Art paths

Reference art by full path with extension, such as `"Graphics/mymod/relics.png"`. A bare name is truncated to the 8-character lump name and can resolve to another mod's lump.

### Sounds

Play a menu sound with `PDA_Sound.Start("menu/choose")`: it plays the worn theme's own under its `soundSet` ([Sounds](themes.md#sounds)), and the engine's where the theme has none. For a cue played through `S_StartSound`, pass the name through `PDA_Sound.Of(name)` first. `Menu.MenuSound` plays the engine's sound whatever the theme.

### Sample

```zscript
class MyMod_TabRelics : PDA_SharedTab
{
	static const String NAMES[] = { "SKULL KEY", "SOUL SPHERE", "BERSERK" };

	override String Label()    { return "RELICS"; }
	override String Icon()     { return "Graphics/mymod/relics.png"; }
	override int    Order()    { return 120; }
	override int    Contexts() { return PDA_Page.CTX_LEVEL | PDA_Page.CTX_INTERMISSION; }

	override void OnAttach()
	{
		grid = PDA_Grid.CreateList(48);
	}

	override void Nav(int dx, int dy)
	{
		if (grid) grid.MoveCursor(dx, dy);
	}

	override void Hover(double mx, double my, bool moved)
	{
		if (grid) grid.hover = grid.CellAt(mx, my);
	}

	override void Activate()
	{
		if (!grid) return;

		int i = ActTarget(grid.hover, grid.cursor);
		if (i >= 0) grid.cursor = i;
	}

	override void Draw(Font f, double left, double right, double top, double u)
	{
		if (!page || !grid) return;

		double floorY = Screen.GetHeight() - 130 * u;
		grid.Layout(left, right, top, floorY, u, NAMES.Size());

		double scl = PDA_Text.Scale(f, 26, u);

		for (int i = grid.FirstVisible(); i < grid.LastVisible(); i++)
		{
			int col = (i == grid.cursor) ? Font.CR_GOLD : Font.CR_GRAY;
			PDA_Text.Draw(f, NAMES[i], grid.CellLeft(i) + 12 * u,
						  grid.CellTop(i), col, scl, false, 1.0);
		}
	}
}
```

Worked tabs, inside `pda.pk3`: `pda_classes/screens/` (BESTIARY, ARMORY, EQUIPMENT, SKILLS, QUIT and the rest) and `pda_classes/integrations/arcade/tabs/` (THIS MAP, PROGRESS, listed only with Arcade Doom).

### Stable members

A drawn destination can rely on these. Changing one is a breaking change.

| Class | Members |
|---|---|
| `PDA_SharedTab` | every virtual in Identity, Lifecycle and drawing, and Input; `page`, `ActTarget`, `ByPointer` |
| `PDA_Page` | `CTX_*`, `PAGE_TRAVEL` (a `Nav` dy this large is PgUp or PgDn), `TITLE_SCL`; `skin`, `cx`, `PText`, `PScale`, `PWidth`, `PHeight`, `PMidTop`, `DrawLegend` |
| `PDA_Skin` | `accent`, `glass`, `glassEdge`, `hover`, `ink`, `select`, `well` |
| `PDA_Chrome` | `RuleT`, `Edges`, `Panel`, `Plate` |
| `PDA_Input` | `Get()`, `live`, `curX`, `curY`: the pointer in screen pixels, valid while `live` |
| `PDA_Declared` | `Has(cvar)`, `Find(cvar)`: whether a loaded mod declares a numeric or color cvar |
| `PDA_Report` | `On()`, `Note(text)`: a console line under `pda_dev 1` |
| `PDA_Sound` | `Start(snd)`, `Of(snd)`: a menu sound through the worn theme's `soundSet` |
| `PDA_TitleQuiet` | `ShowAll()`: shows the HUDs the PDA hides on the title map, until the title map ends |

### Page hooks

A mod with its own `PDA_Page` subclass can override:

| Virtual | Purpose |
|---|---|
| `class<PDA_Tab> TabBase()` | which subclasses count as this page's destinations |
| `bool Accepts(PDA_Tab t)` | veto any destination, Service destinations included |
| `PDA_Skin MakeSkin()` | default skin, under a contributed one; null, the default, wears BARE-ASS IN HELL |
| `String IconFor(PDA_Tab t)` | rail icon for any tab; non-empty wins over the tab's `Icon()`, `Picture()` and `pda.tab` ICON |
| `PDA_Layout MakeLayout()` | region placement |
| `bool Chrome()` / `bool Animate()` | frame and count-up; default `pda_chrome_on` / `pda_reveal` |
| `bool Reveals()` | whether the page counts up on open; default true at an intermission |
| `double RevealSpeed()` | count-up speed; default `pda_reveal_speed` |
| `int ResolveContext()` | the context, resolved once into the `context` field |
| `PDA_Tabs MakeRail()` | a `PDA_Tabs` subclass as the rail |
| `String HeaderText()` | title bar line |
| `void FocusChanged()` | after a destination change, once the skin's `cue` has started |
| `String FooterLabel()` / `bool FooterAct()` | bottom-corner button; `""` draws none; false from `FooterAct` leaves the device |

## End-of-level page

Subclass `PDA_StatusScreen` (a `DoomStatusScreen`) and name the subclass in MAPINFO `GameInfo { statscreen_single = "MyMod_StatusScreen" }`. The last archive that sets the key wins.

| Virtual | Default | Purpose |
|---|---|---|
| `Name PageClassName()` | `'None'` | the page to open; must be a `GenericMenu` subclass |
| `int PageMode()` | 0 | 0 off, 1 instead of the tally, 2 after it, 3 before it |
| `bool Animate()` | true | false draws the settled state at once |
| `bool HasContent()` | true | false behaves as the stock screen |
| `Sound PageCue()` | `"intermission/paststats"` | sound played when the page closes, through the worn theme's `soundSet` |

Live reference, inside `pda.pk3`: `pda_classes/integrations/arcade/statscreen.txt` (`CSH_StatusScreen`).

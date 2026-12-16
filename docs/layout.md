# LAYOUT

The PDA's LAYOUT tab steps aside so the game shows, and lists four things in a panel:

- PICTURE: the engine's settings that change the frame (brightness, FOV, scaling and the like), and any whole-screen settings mods add.
- CONTROLLER: the engine's controller settings, a page per connected controller, and what each stick gives. In a level the look stick turns the view while the level holds still.
- HUD elements, once a level is fully entered. The player drags one on the game to move it and turns the wheel to size it; the rest of its option menu sits in the panel.
- IN PLAY: settings mods mark as felt in play, once a level is fully entered. The player pins one and steps it in the game with the Lower and Raise keys.

LAYOUT finds an element on its own when an option menu holds an X and a Y slider whose cvar names share a prefix (`mymod_meter_x`, `mymod_meter_y`). A Service answering `layout.*` names it properly, gives its box on screen, says when it is drawn, and fixes what the guess gets wrong. A Service may answer for another mod's settings: an adapter needs nothing from that mod.

| Example | Shows |
|---|---|
| [layout.zs](../pda_themes/layout.zs) | an adapter: elements and settings felt in play of public mods by their cvars and menus, and a mod that holds the level while an intro plays |

## Verbs

| Call | `s` | Answer |
|---|---|---|
| `GetStringUI("layout.hud")` | | `"NAME;X;Y;SIZE;MENU;WHEN;GROUP"` records joined by `\|` |
| `GetStringUI("layout.box", NAME)` | NAME | `"x,y,w,h"`, the element's box now in screen fractions, or `""` |
| `GetStringUI("layout.show", NAME)` | NAME or `""` | called when the player picks the element, and with `""` when the pick moves away; return `""` |
| `GetStringUI("layout.ready")` | | `""`, or a short reason the HUD cannot be laid out now, such as `the intro is playing` |
| `GetStringUI("layout.picture")` | | `CVAR` or `CVAR;HELP` joined by `\|`, added to PICTURE's Mods page under a heading of the mod and the title of the menu each shows in; HELP is a line under the row, for a setting the paused frame keeps from showing (`Applies once play resumes.`) |
| `GetStringUI("layout.play")` | | `"SETTING;LABEL;MIN,MAX;STEP"` records joined by `\|`, listed under IN PLAY |

## layout.hud fields

| Field | Required | Value |
|---|---|---|
| NAME | yes | the list's name; `layout.box` and `layout.show` receive it |
| X, Y | one of them | a cvar shown as a slider row in an option menu. `-` before it reverses the axis (the value grows left or up). `,SPAN` after it gives the units that cross the whole screen: `mymod_meter_x,1920`. `,MIN:MAX` gives the range a drag may reach in place of the slider's, for a setting whose code takes more than its menu offers: `mymod_meter_x,1920,0:1920` |
| SIZE | no | a cvar shown as a slider row; the wheel steps it |
| MENU | no | the option menu the panel shows for the element; default, the menu holding X's slider |
| WHEN | no | when the element is drawn, finishing "Shows ...": `while the weapon menu is open in play`. Empty means always |
| GROUP | no | the heading it lists under; default, the mod's own, where SETTINGS lists its menu |

- An element with the X slider, else the Y slider, of one LAYOUT found restates it.
- Without SPAN, a drag maps the slider's range onto the screen, never more units than the screen has pixels. A setting counted in screen pixels then follows the pointer.
- The setting's own menu row still keeps to the slider's range when the player changes it there.
- A record whose X and Y have no slider row is refused.
- LAYOUT asks each time it opens, so a SPAN may follow the screen's shape: the example's Gearbox wheel moves by a share of the width less the height.
- The player can edit an element in play when its X, Y and SIZE are cvars a CVARINFO declares; the engine takes a write to its own cvars only inside a menu.

## layout.play fields

| Field | Required | Value |
|---|---|---|
| SETTING | yes | a cvar a CVARINFO declares; the engine takes a write to its own cvars only inside a menu |
| LABEL | no | the list's and the in-play strip's name; default, the label of the setting's slider row |
| MIN,MAX | no | the range; default, the slider row's |
| STEP | no | one press of Lower or Raise; default, the slider row's step |

- A setting no option menu shows as a slider needs LABEL, MIN,MAX and STEP.
- Name a setting whose row label repeats in its menu (several "World Multiplier" rows) with LABEL.

## Drawing while picked

An open menu pauses the game, and some mods hide their HUD while one is open. LAYOUT sets the cvar `pda_watching` while it shows the game. A mod that hides its HUD under menus can read it by name and draw anyway. Answer `layout.show` to draw an element that is otherwise hidden, such as a sample of a meter that only shows in combat.

An element drawn only during play is still listed. Give it a WHEN so the player knows to look for it in play.

## Sample

```zscript
class MyMod_Layout : Service
{
	ui bool sample;

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if (request == "layout.hud")
			return "Dodge Meter;mymod_meter_x,1920;mymod_meter_y,1080;mymod_meter_scale;MyMod_HudMenu;";

		if (request == "layout.box" && s == "Dodge Meter")
			return MeterBox();

		if (request == "layout.show")
			sample = s == "Dodge Meter";

		return "";
	}

	// The meter's last drawn box, as fractions of the screen.
	ui String MeterBox()
	{
		return "0.40,0.90,0.20,0.04";
	}
}
```

Read the box from where your renderer last drew the element, so it is exact. A `ui` field of your Service is writable from `GetStringUI` when your root ZSCRIPT lump declares `version "2.4"` or later ([Services](../DEVELOPING.md#services)).

## Checks

Enter `pda_dev 1` and open LAYOUT. The console prints each refused answer with its reason, the tallies of `layout.hud`, `layout.picture` and `layout.play`, and each element with its sliders and the Service that declared it.

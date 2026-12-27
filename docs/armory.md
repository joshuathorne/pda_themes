# ARMORY and LOADOUT

ARMORY describes each weapon the player has found: the weapon on the floor and in hand, its controls, its modes and its upgrade. LOADOUT builds the sets a run starts with, each weapon with its upgrades under it. A mod that adds to a weapon (a mode, a move, an upgrade) answers `armory.*` and `loadout.upgrades`, and both tabs show it with the weapon's own.

## Verbs

| Call | Answer |
|---|---|
| `GetStringData("armory.modes")` | `WEAPON;NAME;ICON;GATE;AXIS;NEEDS` records joined by `\|` |
| `GetStringData("armory.notes")` | `WEAPON;AXIS;TEXT;MODE` records joined by `\|` |
| `GetStringData("armory.pages")` | `WEAPON;CAPTION;CLIP` records joined by `\|` |
| `GetStringData("loadout.upgrades")` | `WEAPON;CLASS;TAG;ICON;OPEN` records joined by `\|` |

- These are `GetStringData`, which is `clearscope`: LOADOUT's gate also runs in play as a run starts. Answer from what the player's own machine holds: `players[consoleplayer]`, its user cvars, its pawn's inventory.
- ARMORY asks each time it opens. LOADOUT asks each time it opens and as a run starts.
- WEAPON is a weapon's class name. Rows for a weapon the game does not have never show.
- No field may hold `|` or `;`.

## armory.modes fields

| Field | Required | Value |
|---|---|---|
| WEAPON | yes | the weapon's class |
| NAME | no | the row's name. Empty keeps the mode back: the row draws `???` with its icon as a gray silhouette, and stays shut while every entry is unlocked. Send the name once the player has found it |
| ICON | no | a texture path with extension, beside the name; a silhouette while the mode is shut |
| GATE | no | an inventory class the player's pawn must hold for the mode to be open, read as ARMORY draws; empty is always open |
| AXIS | yes | the card group it lists under: `FIRE`, `ALT`, `AKIMBO`, `PART`, `RELOAD` or `OTHER` |
| NEEDS | no | the line under a shut row: how to get it, such as `FOUND IN SECRETS` |

## armory.notes fields

| Field | Required | Value |
|---|---|---|
| WEAPON | yes | the weapon's class |
| AXIS | yes | `KEYS` (under the controls), `FIRE`, `ALT`, `AKIMBO`, `PART`, `RELOAD` or `OTHER` |
| TEXT | yes | one line: `Label: effect`. Write a button as `[command]`, such as `[+reload]`, and it draws as the player's key ([Keys in prose](skills.md#keys-in-prose)) |
| MODE | no | a mode's NAME: the line draws indented under that mode's row, dim while the mode is shut, its lines ordered by AXIS |

## armory.pages fields

| Field | Required | Value |
|---|---|---|
| WEAPON | yes | the weapon's class |
| CAPTION | yes | the page's name under the picture |
| CLIP | yes | an `.ivf` movie by full path, played letterboxed on the page; the format of a SKILLS clip ([Video](skills.md#video)) |

A clip page follows the weapon's own pages. A CLIP with no lump is refused.

## loadout.upgrades fields

| Field | Required | Value |
|---|---|---|
| WEAPON | yes | the weapon the row hangs under |
| CLASS | yes | an inventory class, no weapon, given as a run starts on a set that ticks it |
| TAG | no | the row's name. Empty keeps it back: `???` and a silhouette |
| ICON | no | a texture path with extension |
| OPEN | yes | `1` when the player may tick it; `0` draws it LOCKED |

- A set gives CLASS as its run starts, again after a death that restarts the level, and after a map that resets the inventory. NEW GAME's weapon upgrades grant gives every open row too.
- A Tag on CLASS names it in NEW GAME's summary of a set.
- Sets keep CLASS by name: a renamed class drops out of the player's saved sets.

## Example

```zscript
class MyMod_Armory : Service
{
	override String GetStringData(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "armory.modes")     return "Pistol;Ricochet;graphics/mymod/ricochet.png;MyMod_Ricochet;ALT;FOUND IN SECRETS";
		if(request == "armory.notes")     return "Pistol;ALT;Alt-fire: a shot that bounces twice;Ricochet";
		if(request == "armory.pages")     return "Pistol;RICOCHET;clips/mymod_ricochet.ivf";
		if(request == "loadout.upgrades") return "Pistol;MyMod_Ricochet;Ricochet;graphics/mymod/ricochet.png;1";
		return "";
	}
}
```

`pda_dev 1` prints each refused record and the tallies `weapon modes (armory.modes)`, `card lines (armory.notes)`, `clip pages (armory.pages)` and `loadout upgrades (loadout.upgrades)`.

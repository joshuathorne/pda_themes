# Map styles

A map style sets how the MAP tab and the automap overlay draw. The player picks one with the STYLE button, M on the MAP tab, or the Map: Style key.

Example: [map.zs](../pda_themes/map.zs), the TORCHLIGHT style and its marks. A theme sets the same roles in `skin.map`: [sanctum.zs](../pda_themes/sanctum.zs).

## Map requests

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

## Map roles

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

## Actor marks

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

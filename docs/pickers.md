# Pickers

`PDA_Picker` is a modal choose-one grid with an optional mode strip and a preview pane. Your mod owns the opener menu and the data; the PDA draws the screen.

## Verbs

The picker routes to the one Service whose `pick.for` equals the opener's class name.

| Call | Arguments | Answer |
|---|---|---|
| `GetStringUI("pick.for")` | | opener class name; `""` opts out |
| `GetStringUI("pick.head")` | | `"TITLE;SUBTITLE"` |
| `GetStringUI("pick.skin")` | | `""` for the device's skin, or `"station"`, `"plain"` |
| `GetStringUI("pick.rows")` | | `"REC\|REC\|..."`, the whole table |
| `GetIntUI("pick.start")` | | initially selected row |
| `GetStringUI("pick.modes")` | | `"LABEL;SUB\|..."`, up to 8 modes, or `""` for no strip |
| `GetIntUI("pick.mode")` | | initially selected mode |
| `GetStringUI("pick.pane")` | `i` = mode | `.ivf` clip or texture path |
| `GetStringUI("pick.choose")` | `i` = row, `d` = mode | commit; `""` keeps the picker open, anything else closes it |

`REC` is `"CLASS;CHAINS;NAME;ART;CARD,CARD,..."`. CLASS animates in the cell; ART is a texture path for a row without a class; the first CARD line is the title. Card lines wrap to the panel, and the first 7 wrapped lines show. A record may carry extra trailing fields; the picker ignores them.

Every row and mode index the picker sends (`pick.pane`, `pick.choose`) and every one it reads (`pick.start`, `pick.mode`) is the record's position in your own `pick.rows` or `pick.modes` answer. A record without a NAME (rows) or LABEL (modes) is refused and reported, and it keeps its number, so the indices after it still match your table.

## Opener

Ship a `ListMenu` as the MENUDEF target. It looks up `PDA_Picker` by name and hands over in its first `Ticker`.

- Hold the class as `class<GenericMenu>`. `Menu.Init` is not virtual (`menu.zs:156`); a Menu-typed `new` runs the base `Init` and the picker aborts on its first frame.
- The opener is activated after `Init` returns, so the handover runs in `Ticker`.
- Without pda.pk3 the lookup is null and your opener runs its own fallback.

```
ListMenu "MyModPicker"
{
	Class "MyMod_Picker"
}
```

```zscript
class MyMod_Picker : ListMenu
{
	private class<GenericMenu> picker;
	private bool handed;
	private bool returned;

	override void Init(Menu parent, ListMenuDescriptor desc)
	{
		Super.Init(parent, desc);
		Name want = 'PDA_Picker';
		picker = (class<GenericMenu>)(want);
	}

	override void OnReturn()
	{
		if (picker) returned = true;
	}

	override void Ticker()
	{
		Super.Ticker();

		if (returned) { returned = false; Close(); return; }
		if (!picker || handed) return;

		handed = true;
		let m = GenericMenu(new(picker));
		if (m) { m.Init(self); m.ActivateMenu(); }
		else Close();
	}
}

class MyMod_PickerService : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "pick.for")   return "MyMod_Picker";
		if (request == "pick.head")  return "PARTNER;WHO TO FIGHT";
		if (request == "pick.rows")  return "DoomImp;;IMP;;IMP,Throws fireballs.|Demon;;PINKY;;PINKY,Melee only.";
		if (request == "pick.choose")
		{
			let cv = CVar.FindCVar('mymod_partner');
			if (cv) cv.SetInt(i);
			return "ok";
		}
		return "";
	}
}
```

Open it with `openmenu MyModPicker`. A live reference, inside `pda.pk3`: `pda_classes/range/rangepicker.zs` and `rangeservice.zs`.

## Sparring modes

The training range picker collects practice modes from every Service (`pda_classes/range/rangeservice.zs`, `SparringModes`).

| Call | Answer |
|---|---|
| `GetStringUI("sparring.for")` | `"ParryRange"`, or `""` for any range |
| `GetStringUI("sparring.modes")` | `"LABEL;SUB;CLIP;TOKEN\|LABEL;SUB;CLIP;TOKEN"` |

| Field | Value |
|---|---|
| LABEL, SUB | tab name and the line under it |
| CLIP | `.ivf` or texture path for the preview pane |
| TOKEN | `parry` (partner fires from the line) or `cancel` (partner attacks in reach); any other value drops the record, and `cancel` is dropped without Arcade Doom |

With no valid record the picker shows no mode tabs and no preview pane.

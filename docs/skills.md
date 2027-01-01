# SKILLS pages

A Service that answers `guide.*` adds tutorial pages to the SKILLS tab. The tab rebuilds its list on each visit.

| Example | Shows |
|---|---|
| [demoskills.zs](../pda_themes/demoskills.zs) | a page for each kind of block. Turn on Options > PDA Themes > Demo Tab and Pages and open SKILLS, SKILLS DEMO |
| [skills.zs](../pda_themes/skills.zs) | groups, pages for the game being played, and numbers read from the engine's classes |

## Verbs

| Call | Answer |
|---|---|
| `GetStringUI("guide.for")` | a role: `"skills"`, or `""` for every host |
| `GetStringUI("guide.entries")` | `"TITLE;KEY\|TITLE;KEY;PARENT\|..."` |
| `GetStringUI("guide.page", KEY)` | the page for KEY, as blocks |

- KEY is your own string and comes back unchanged in `s`.
- Modules sort by the title of their first entry; your entries keep their order.
- PARENT is a KEY from your own entries. Children must follow their parent. A parent that does not resolve leaves the entry at the top level.
- A row with children is a group: activating it opens or closes it and selects the first child. A group may answer `guide.page` with an overview.

## Blocks

A page is `KIND;PAYLOAD` blocks joined by `|`. A payload cannot contain `|` or `;`.

| Block | Payload |
|---|---|
| `HEAD` | heading |
| `TEXT` | paragraph |
| `NOTE` | quieter paragraph |
| `IMAGE` | texture path with extension |
| `VIDEO` | `.ivf` path; loops ([Video](#video)) |
| `KEYS` | `LABEL=command,LABEL=command`; draws the player's binds for each console command, or UNBOUND |
| `MOVE` | `LABEL=chain`; one move's inputs in order ([Moves](#moves)) |
| `RULE` | divider; empty payload |
| `LINK` | `LABEL=menu`; a button that opens the MENUDEF option menu `menu` in SETTINGS, on a click or Enter. The menu must be a door of `OptionsMenu`, as a mod's `AddOptionMenu "OptionsMenu"` makes it. One per page |
| `MEDIA` | `LEFT` or `RIGHT`; puts the page's images and clips in a column on that side of the prose, 45% of the pane wide |

A page with `IMAGE` or `VIDEO` puts short prose over its media. Prose taller than 45% of the pane scrolls on the left instead, with the media on the right. A `MEDIA` block sets the side for any length of prose. Media stacks in block order. A page without media uses the full width. A child page does not inherit its group's media. Missing media draws the path it looked for. `TEXT` and `NOTE` draw in the skin face when it has lowercase, otherwise in `NewSmallFont`.

Read numbers in prose from your cvars at answer time so the page matches the settings.

## Keys in prose

Never write a key or a button's name as words in `TEXT` or `NOTE`. Mark the input and it draws in place:

```
TEXT;Hold [+altattack] to wind up, then press [+attack].
TEXT;Tap a move key with {Run} held.
```

| Mark | Draws |
|---|---|
| `[command]` | the player's first key for the console command on the device in use; unbound, the action's name and UNBOUND |
| `{word}` | a control, one word (see [Moves](#moves)) |

## Moves

Write every move that takes more than one input as a `MOVE` block, one move a block:

```
MOVE;Slide=Run + [+crouch]
MOVE;Super kick=Run + [+crouch] -> [+altattack]
```

| Part | Draws |
|---|---|
| `[command]` | the player's keys for the console command, as `KEYS` draws them; two keys with a slash between |
| a word | a control: an input with no key of its own, such as Run, which Always Run may hold. Words in a row are one control |
| `+` | held together |
| `->` | then |
| `,` | then the next press of a series |

Adjacent `KEYS` and `MOVE` blocks share one key column while every row stands whole beside the labels. When one row is wider than that, every row of the run stacks: the label, then its keys on the line under it. A chain wider than the pane wraps after a joiner. A block that does not parse is skipped and reported under `pda_dev 1`.

## Video

A clip is VP8 video in an `.ivf` file, without sound. Convert one with ffmpeg:

```
ffmpeg -i in.mp4 -an -vf "fps=30,scale=960:-2:out_color_matrix=bt601:out_range=tv,format=yuv420p" -c:v libvpx -b:v 1500k -crf 12 -auto-alt-ref 0 -lag-in-frames 0 -f ivf clip.ivf
```

Put no `.ogg`, `.flac`, `.mp3`, `.opus` or `.wav` of the same name beside it; the PDA refuses a clip that has a soundtrack.

## Sample

```zscript
class MyMod_GuideService : Service
{
	override String GetStringUI(String request, String s, int i, double d,
								Object o, Name n)
	{
		if (request == "guide.for")
			return "skills";

		if (request == "guide.entries")
			return "MY MOD;mm|DODGE;mm.dodge;mm|BLOCK;mm.block;mm";

		if (request == "guide.page")
		{
			if (s == "mm")
				return "HEAD;MY MOD|TEXT;Two moves. Pick one on the left.";

			if (s == "mm.dodge")
			{
				let cv = CVar.FindCVar('mymod_dodge_tics');
				int tics = cv ? cv.GetInt() : 0;
				return "HEAD;DODGE"
					.. "|TEXT;A dodge lasts " .. tics .. " tics."
					.. "|KEYS;DODGE=+user1"
					.. "|IMAGE;graphics/mymod/dodge.png";
			}

			if (s == "mm.block")
				return "HEAD;BLOCK|TEXT;Hold to block.|RULE;|KEYS;BLOCK=+user2";
		}

		return "";
	}
}
```

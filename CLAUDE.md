# PDA Themes maintainer instructions

Scope: this module (`Addons/CUSTOM/pda_themes`, shipped as `Addons/GAMEPLAY/pda_themes.pk3`). How a theme is made is in `DEVELOPING.md`; what the module holds, and how to build it, in `README.md`.

Follow `../pda/CLAUDE.md`: its gates, prohibitions and working principles apply here. In addition:

- No file names a PDA class. What a role cannot do becomes a new role in the PDA: a field, its default and its setter there (`../pda/CLAUDE.md`, Quick reference, Add a skin role), and its row in `DEVELOPING.md` here, in the same change.
- Every class begins `PDAThemes_`, and every include, sound and cvar `pda_themes`.
- Generated files have a generator in `tools/`. Edit that and run it.
- No git actions unless asked.

Unheard by ear: the sounds of `tools/make_sound.py`.

## Themes so far

| Theme | Verdict |
|---|---|
| UAC Station (the PDA's `PDA_Skin.Station`) | the default. "A bit dull and lifeless", then given a type pass; no complaint since |
| GHOST (the PDA's `shell/ghost.txt`) | asked for as "more project brutality, a little cleaner, more blues", with "ghost in the shell, rudimentary pda" |
| DOOM 1993 (the PDA's `shell/doom93.txt`) | "a very good attempt", "a little TOO true to 1994"; kept as an option |
| Grimoire (`pda_themes/grimoire.zs`) | "I love it". A module of its own: copying it into the PDA "will cause a conflict" |
| Charnel (`pda_themes/charnel.zs`) | for BlooM, after its walls that rot to meat and pipes. "That transition is AWESOME" |
| The Dark Sanctum (`pda_themes/sanctum.zs`) | asked for as "a more creepy kind of hell-church that would work as an alternate doom style skin", in place of Cybergoth. "The upside-down cross is a little much"; its glass darker, its cracks dark red |
| Cybergoth | neon and stained glass. "I love it but it doesn't fit", too near Bloodstained. Kept only at `E:/tmp/cybergoth_backup` |
| Console, Brutal | removed at the user's request. `PDA_Skin.Default` stays as the base of the others; a stored `pda_palette` of 0 or 1 is UAC Station |

| The user said | Apply |
|---|---|
| "focus put on type and text. readable, but lofi" | typefaces first; `textPixel` for pixel faces |
| text larger, wheel entries larger, larger still; fewer, roomier sections | `textScale`, `wheelText`, `wheelShows` |
| the sweep "doesn't make sense in the hexen universe" | a transition that belongs to the universe |
| the blood "needs more detail" | painted detail over repeated strips and gradients |
| a layout builder is "a lot to support"; "make the theme specify it" | skin roles; no player override, no arranging screens |
| "remove pda temporarily" | look at the game without the PDA first |
| "maybe save as an option and then build on it" | a variation is a new theme beside the old one |
| "After the corresponding theme names, display (Bloom) or (Hexen)" | `skin.for`: the game after the name, in lists only |
| "you aren't duplicating or copying existing resources that don't belong to us" | draw every image; compare with `E:/tmp/blood/own.py`, which hashes ours against the games and mods |

## Other modules

- `Addons/CUSTOM/pda_showcase`: the theming demo the user records, a self-playing tour with the profile `roms/PDA Theme Demo.zdl` and its own config. Compile it with the PDA when `PDA_Page`, `PDA_Skin` or a role it names changes.
- Session m-doom-22 works on the map files; message it before editing them.

## Harness

In `E:/tmp/grim` and `E:/tmp/d94`; forward slashes in paths:

| Script | Use |
|---|---|
| `grim/comp.sh IWAD mod...` | `-norun`; 57 is clean. A redefinition prints no "Script error": on 127 read the tail of `c.log` |
| `grim/run.ps1 -Out n -Iwad X.WAD -Map M -Files "a;b" -Want "MAP,SKILLS," -Cfg f.cfg [-Title] [-Exe engine]` | visits destinations and saves `shots/n/<LABEL>.png`. Labels in `-Want` each end in a comma; empty visits all |
| `d94/pb.ps1 -Out n -Cfg f.cfg [-Want ...]` | the same on the Project Brutality stack |
| `d94/gprun.ps1 ... -Want "wwwsdwws"` | SKILLS pages: w waits, d and u move, e opens, s shoots |
| `d94/spb.ps1 -Out show -Cfg E:/tmp/d94/sh.cfg -Extra E:/M.Doom/Addons/CUSTOM/pda_themes` | a shot of each moment of the demo |
| `grim/vrun.ps1 -Cfg seq0.cfg -Title`, or `seq1.cfg -Map M`, `seq2.cfg` | the game without the PDA: menus; play and intermission; a late moment of play |
| `grim/frun.ps1` with `fprobe/` | freezes a `PDA_Turn` at five ages, and a page mid-decode |
| `d94/film.sh what IWAD MAP files [-NoMon] [-Ini f]` | films a scene of `d94/rp/zscript.txt` into `d94/rec/f_<what>.mp4`, at about 27 frames a second; `rec.ps1` is the camera. Then the PDA's `tools/make_clip.py` |
| `d94/b.sh IWAD MAP cfg mod...` | REPLACE UI by keyboard and pointer, and the wireframe's cost |
| `d94/mont.py OUT COLS WIDTH files...` | a contact sheet |

`d94/u.cfg` wears UAC Station at 2560x1440 with the player's nearest filtering and finds; `g.cfg` GHOST; `a.cfg` DOOM 1993. `shots/u4` and `u2` are the present Station. `E:/tmp/blood/mp` is a probe for `rec.ps1` that films two changes of destination in each theme of `mp_skins`; `E:/tmp/d94/irun.ps1` photographs the device at an intermission in each theme of `-Want`.

Numpy, Pillow and fontTools: `C:/Users/e-bla/miniconda3/envs/computer/python.exe`. `tools/make_grimoire.py` has noise, relief lighting, metal, stone and leather; `make_fonts.py` and the PDA's `tools/make_fontuac.py` make faces from OFL sources.

Shipping: the user often has the game open. Check `tasklist` for an engine; pack to `.new`, back up to `E:/tmp`, rename. Backups: `E:/tmp/<name>.pk3.before-<change>`.

## Traps

- The Bash tool collapses backslashes in heredocs: write a script with Write when it holds any.
- ZScript reserves `in`, `let`, `play` and more as method names in any case, and a method and a constant that differ only in case collide.
- Window shape: `run.ps1` ignores `-W`/`-H`; put `win_w` and `win_h` in the cfg, or every aspect test is 16:9.
- A killed engine writes no ini: a probe that needs its cvars kept runs `quit` through `PDA_Page.DeferCommand`.
- `CR_` colours come from a glyph's luminance: flat white makes `CR_GOLD` lemon. `CR_BLACK` runs up to `#505050`; multiply by `PDA_Skin.OUTLINE` for black.
- Text starts six units inside a panel: keep `panelArt` outside that.
- A larger `textScale` overruns any room sized as `PX * u`; use `PDA_Text.Tall`.
- `PDA_NineSlice` clamps an inset to half the image.
- A warped image is one `Shape2D` mesh; slices of `DrawTexture` show steps. Each shape draws once a frame.
- What `DrawRail` draws at less than full opacity must draw once a frame; the transition redraws only a navigation that overlaps the page.
- A theme's change must not move another theme: diff `run.ps1` captures before and after.

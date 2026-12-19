# Widgets

All widgets are ui scope and take the skin or font as an argument. They require `pda.pk3` at compile time. [Drawn tabs](classes.md#drawn-tabs) use them.

## Text

| Call | Purpose |
|---|---|
| `PDA_Text.Scale(Font f, double px, double u)` | scale that draws f at px design units tall |
| `PDA_Text.Resize(Font f, double scl, double k)` | `scl * k`, never below the `MIN_TEXT_PX` floor; for shrink-to-fit and other derived scales |
| `PDA_Text.Fit(f, s, room, scl)` | `s` truncated with ".." to fit `room` pixels at `scl` |
| `page.PText(f, s, x, y, col, scl, center, alpha, tint = 0, head = false)` | outlined text at a raw scale tuned to the 65-unit face; `head` draws it as a heading |
| `page.PScale(f, scl)` | the draw scale PText uses for raw scale `scl` (face factor, floor) |
| `page.PWidth(f, s, scl, head = false)`, `page.PHeight(f, scl, head = false)` | width and line height as PText draws them |
| `page.PShrink(f, s, scl, room, head = false)` | `scl`, reduced until PText draws `s` inside `room` pixels or reaches the floor |
| `PDA_Text.Draw(f, s, x, y, int col, scl, bool center, alpha, Color tint = 0, double ringScl = 1.0)` | outlined text; `ringScl` 0 removes the outline |
| `PDA_Text.MidTop(f, scl, top, h)` | the `y` to draw a line of `f` at `scl` so its capitals center in a box from `top`, `h` tall: a button's or a row's label |
| `PDA_Text.Para(f, s, x, y, w, int col, scl, alpha, u)` | `s` wrapped to `w` pixels; returns the next paragraph's y |
| `PDA_Text.Ring(scl, glyphH = 0)` | outline width: `max(2, 2.5 / scl)`, capped at 10% of glyph height |
| `PDA_Page.ReadFace(Font f)` | f if it has lowercase, else `NewSmallFont` |

```zscript
double scl = PDA_Text.Scale(f, 19.5, u);
PDA_Text.Draw(f, "SOME TEXT", x, y, Font.CR_WHITE, scl, true, 1.0);
```

## Navigation

| Class | Methods | Purpose |
|---|---|---|
| `PDA_Grid` | `Create(cellW, cellH, barW, colsMax, stretch)`, `CreateList(rowH)`, `Layout(lx, rx, top, floorY, u, count)`, `FirstVisible()`, `LastVisible()` (exclusive), `CellLeft(i)`, `CellTop(i)`, `CellAt(mx, my)`, `MoveCursor(dx, dy)`, `ScrollView(step)`, `FollowCursor()`; fields `cursor`, `hover` | cell grid or one-column list |
| `PDA_Pager` | `Create(wrap)`, `SetCount(n)`, `Go(i)`, `Move(d)`, `Home()`, `Layout(cx, top, u)`, `PageAt(mx, my)`, `Draw(f, sk, alpha)` | one item at a time with pips |
| `PDA_Strip` | `Create()`, `Push(icon, label)`, `Go(i)`, `Move(d)`, `Layout(cx, top, u, maxW)`, `CellAt(mx, my)`, `Draw(f, sk, alpha, labelScl)`; fields `cursor`, `hover` (set it from `CellAt`) | a small row of icon choices |
| `PDA_Scroll` | `Create()`, `Begin(x, y, w, h)`, `End(bodyHeight)`, `WheelRows(notches, rowPx)` (a body without uniform rows passes `WHEEL_ROW * u`), `Reveal(y0, y1)`, `RevealScreen(sy0, sy1)`, `Inside(mx, my)`, `Draw(f, sk, u, alpha)` | clipped scrolling region |
| `PDA_Tabs` | `Push(label, icon, note = "")`, `SetPicture(i, pic)`, `Note(i)`, `Layout(lx, top, u, sk)`, `TabAt(mx, my)`, `Draw(f, sk, alpha)` | the rail; a subclass draws `Note(i)` under the name with `DrawNote`, and a destination's picture in place of its icon with `DrawPicture` |
| `PDA_Board` | `Rows()`, `Total()`, `Sync()`, `Layout(...)`, `Hover(mx, my)`, `Draw(f, sk, alpha)` | base class for a scrolling ranked board |

`Layout` runs every frame; it clamps `cursor` and keeps it visible. `MoveCursor` has no effect before the first `Layout`.

```zscript
grid = PDA_Grid.CreateList(rowH);
grid.Layout(left, right, top, floorY, u, count);

for (int i = grid.FirstVisible(); i < grid.LastVisible(); i++)
{
	double cx = grid.CellLeft(i), cy = grid.CellTop(i);
}
```

```zscript
scroll = PDA_Scroll.Create();
double y = scroll.Begin(x, top, w, h);
scroll.End(contentHeight);
scroll.Draw(f, sk, u);
if (scroll.Inside(mx, my)) { }
```

`Begin` returns the y of the body's top and pushes a clip; `End` records the body height and restores the clip. The clip affects drawing only, so test pointer hits with `Inside`. A `PDA_Grid` inside a `PDA_Scroll` must draw every row; the host keeps the cursor visible with `RevealScreen`.

## Chrome and controls

| Call | Purpose |
|---|---|
| `PDA_Chrome.Panel(x, y, w, h, u, sk, alpha = 1)` | sunken content panel |
| `PDA_Chrome.Meter(x, y, w, h, sk, frac, Color fill, alpha = 1)` | fill bar |
| `PDA_Stick.Draw(x, y, s, dx, dy, sk, u)` | a stick's output: a square `s` pixels a side with a center cross and a mark at `dx`, `dy`, each -1 to 1, y up |
| `PDA_Chrome.Header(f, x, y, w, u, context, sk, alpha = 1, textScl = 0, live = false)` | header bar; `live` selects the live status legend; returns its height |
| `PDA_Chrome.Plate(f, sk, label, x, y, w, h, u, hot, scl, alpha = 1)` | button plate; `scl` is the draw scale, from `PDA_Text.Scale` |
| `PDA_Chrome.Toggle(x, y, w, h, sk, on, gray, alpha = 1, u = 0)` | on/off switch; the knob's side and fill show the state, never a hue. Pass `u`; 0 takes it from the height |
| `PDA_Chrome.Radio(x, y, d, sk, on, gray, alpha = 1, u = 0)` | radio mark |
| `PDA_Chrome.Body(x, y, w, h, u, sk, Color fill, fillA, Color edge, edgeA, sunk = false, t = 0)` | a control's body in the theme's `controlForm`: `fill` at `fillA` (0 for none), edges `t` pixels thick (0 for one design unit); `sunk` for a track or a chosen state. Draw your own controls with it to wear the theme |
| `PDA_Chrome.Segments(f, x, y, w, h, sk, labels, active, gray, scl, u, alpha = 1)` | a few named values; `scl` is the draw scale `SegmentsFit` tested |
| `PDA_Chrome.SegmentAt(x, w, n, mx)` | segment under the pointer, -1 outside |
| `PDA_Chrome.ValueWell(f, x, y, w, h, sk, value, gray, scl, u, alpha = 1)` | one value from a long list |
| `PDA_Chrome.Chip(f, x, y, w, h, sk, label, on, gray, scl, u, alpha = 1)` | one value of a list that shows every value; the caller lays chips out and hit-tests them |
| `PDA_Chrome.XMark(x, y, d, Color col, alpha, u)` | an x as two strokes in a d by d box |
| `PDA_Chrome.Chevron(x, y, h, Color col, alpha, u, back, down = false)` | arrow mark |
| `PDA_Keycap.DrawCommand(f, sk, command, x, y, u, alpha = 1)` | the player's binds for a console command, on the device the player uses: the controller's buttons or the keyboard's keys (the Key Prompts setting); returns width |
| `PDA_Keycap.WidthForCommand(f, command, u, sk = null)` | width of the above; pass the `sk` you draw with, whose chip art can widen a cap |
| `PDA_Keycap.ShownFor(command, out names)` | the engine names of those binds, for a legend key |
| `PDA_Keycap.Draw(f, sk, key, x, y, u, alpha = 1)` | one key by its engine name; a controller key (`Pad_A`, `LTrigger`, `DPadUp`, `LStickUp`) draws as that button in the Controller Buttons style: Xbox, PlayStation or Nintendo; returns width |
| `PDA_Legend.Draw(f, sk, what, keys, x, y, right, u, alpha = 1)` | a key legend of Action - Key pairs; a key `"<>"` draws one cap with left and right chevrons, `"<"` and `">"` one chevron, `"Shift+Enter"` two caps, and a key name ending in `+` (`"KP+"`) one cap; pairs past `right` are left out; returns the width drawn. On a controller, `Enter`, `Esc`, `Del`, `Shift+Enter`, `PgUp/PgDn` and the arrow forms draw as the buttons the PDA reads for them; `"P|Pad_Y"` names a key and the controller button that does the same; any other key stays a keyboard key |
| `PDA_Legend.Width(f, what, keys, u, sk = null)`, `PDA_Legend.Height(u)` | the whole legend's width, for the `sk` you draw with; its band height |
| `PDA_Keycap.Blank(sk, x, y, w, u, alpha = 1)` | a key cap with no glyph, for a mark of your own |
| `PDA_Mark.Draw(cx, cy, size, Color ink, alpha = 1)` | the UAC badge from PB's frames; returns the width drawn, 0 without PB (draw a fallback on 0) |

Use `Toggle` for a bool cvar with generic labels (ON/OFF, YES/NO), and a row of `Chip`s showing every value for any other list, wrapped onto more lines when it overflows. `PDA_TabSettings.Switches` and `FlowChips` in `pda_classes/screens/tabsettings.txt` are the reference rules. `Segments` and `ValueWell` remain for screens that keep a fixed width.

```zscript
Array<String> labels;
labels.Push("LOW");
labels.Push("MID");
labels.Push("HIGH");
PDA_Chrome.Panel(x, y, w, h, u, sk);
PDA_Chrome.Toggle(x, y, w, h, sk, true, false);
PDA_Chrome.Segments(f, x, y, w, h, sk, labels, 1, false, scl, u);
PDA_Chrome.ValueWell(f, x, y, w, h, sk, "NIGHTMARE", false, scl, u);
int seg = PDA_Chrome.SegmentAt(x, w, labels.Size(), mx);
PDA_Keycap.DrawCommand(f, sk, "+use", x, y, u);
PDA_Chrome.Chip(f, x, y, w, h, sk, "HIGH", true, false, scl, u);
Array<String> what, keys;
what.Push("Change");
keys.Push("<>");
PDA_Legend.Draw(f, sk, what, keys, x, y, x + w, u);
```

## Geometry and clipping

| Call | Purpose |
|---|---|
| `PDA_Layout.Scale(W, H)` | `u` without a layout |
| `PDA_Rect.Make(x, y, w, h)` | rectangle |
| `r.SplitTop(h)`, `SplitBottom`, `SplitRight` | two rectangles |
| `r.Contains(px, py)` | hit test |
| `PDA_Clip.Push(x, y, w, h)` | intersects with the current clip; returns the previous one |
| `PDA_Clip.Pop(x, y, w, h)` | restores the clip `Push` returned |
| `PDA_Clip.Fill(Color col, alpha, x, y, w, h)` | solid rectangle cut to the clip |
| `PDA_Clip.Line(x1, y1, x2, y2, thickness, Color col, int alpha)` | thick line cut to the clip; `alpha` 0-255 |

Restore a clip with `Pop`. Do not call `Screen.ClearClipRect`; it also clears the clip of whatever contains your drawing. `Screen.Dim` draws past the clip's right and bottom edges; use `Fill`. `Screen.DrawThickLine` ignores the clip; use `Line`.

```zscript
PDA_Rect r = PDA_Rect.Make(x, y, w, h);
PDA_Rect head, body;
[head, body] = r.SplitTop(40 * u);

int ox, oy, ow, oh;
[ox, oy, ow, oh] = PDA_Clip.Push(body.x, body.y, body.w, body.h);
PDA_Clip.Pop(ox, oy, ow, oh);
```

## Sprites and art

| Call | Purpose |
|---|---|
| `PDA_SpriteView.Create()`, `Show(class<Actor>)`, `Tick()`, `Live()`, `FitHeight(w, h, rotation = 0)`, `Draw(x, y, w, h, alpha, rotation = 0)`, `PhaseName()` | a live animated actor, anchored center-bottom |
| `PDA_WeaponView.Create()`, `AddStep(def, label, hold, idle = "", sub = "", minTics = 0, frames = "", linger = 0, layers = "")`, `Tick()`, `Draw(PDA_Rect box, alpha, fill = -1)` | a weapon in the hand on a loop of state labels, each held `hold` tics or played once to `idle` and kept on its last frame `linger` tics; `frames` and `layers` replace the walk with generated frames, each drawn from its layers; drawn cropped, the camera still while a step plays |
| `PDA_LabelView.CreateLabels(spec)` | a view playing a CHAINS spec |
| `PDA_Viewport.DrawView(PDA_Rect box, view, PDA_Rect crop, alpha, rotation = 0)` | a view drawn cropped |
| `PDA_Viewport.DrawFitted(PDA_Rect box, tex, alpha, masked = true, anchor = 0)` | a texture fitted inside a box, centered unless `anchor` adds `FIT_TOP`, `FIT_BOTTOM` or `FIT_RIGHT` |
| `PDA_NineSlice.Make(path, l, t, r, b)`, `Draw(x, y, w, h, u, alpha = 1)` | nine-slice art |
| `PDA_SpriteFrame.FromClass(cls)`, `FromState(s)`, `Pickup(cls)`, `FromLive(mo)` | sprite name an actor draws (clearscope) |
| `PDA_Table.Parse(packed, columns, from = "")`, `Open(cvarName, columns)`, `Get(row, col)`, `ColOf(name)`, `Find(col, value)`, `PackRows()` | packed string tables |

`Show(null)` blanks a view; showing the same class again does nothing.

A tab may read a class's defaults and states with `GetDefaultByType` in ui scope. It takes a `class<Actor>`; a `String` or `Name` variable fails to compile (`codegen_doom.cpp:650-655`). Cast the name to `class<Actor>` first.

```zscript
view = PDA_SpriteView.Create();
view.Show(cls);
view.Tick();

if (view.Live())
{
	double h = view.FitHeight(w, maxH);
	view.Draw(x, y, w, h, 1.0);
}
```

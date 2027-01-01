// SHUTTER: a theme whose transition its Service draws, skin.turn (docs/themes.md, Drawing a transition). Offered
// while the DEMO tab is (PDAThemes_Demo.On).
class PDAThemes_DemoTurn : Service
{
	const NAME = "SHUTTER";
	const SLATS = 12;

	// How far the last slat trails the first, over each half.
	const LAG = 0.3;

	// The slats' steel and their lit edges: roles of the theme, drawn with the same values.
	const STEEL = "0e0c0a";
	const EDGE  = "e0c060";

	// The slats' picture: CHARNEL's steel plate, one image across the box, cut into slats. Any image in the
	// archive draws the same way.
	const PLATE = "graphics/charnel/plate.jpg";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(!PDAThemes_Demo.On()) return "";

		if(request == "skin.name")  return NAME;
		if(request == "skin.base")  return "plain";

		// Drawn here, 0.7 s; the new destination shows from halfway, once every slat is shut.
		if(request == "skin.roles")
			return "chassis=" .. STEEL .. "|accent=" .. EDGE .. "|seek=" .. EDGE
				.. "|select=3a3220|hover=241f16|rule=8a7a50"
				.. "|turnDraw=1|turnTime=0.7|turnVeil=0.5|cue=menu/change";

		// `s` is the box, "x,y,w,h"; `i` varies from one change to the next; `d` is 0 to 1 of the way through.
		if(request == "skin.turn") Shutter(s, i, d);

		return "";
	}

	// The slats shut over the old page by halfway, then open on the new one, each after the one before it: from
	// the top on an even change, from the foot on an odd one.
	private ui static void Shutter(String box, int seed, double p)
	{
		Array<String> b;
		box.Split(b, ",");
		if(b.Size() < 4) return;

		int x = b[0].ToInt(), y = b[1].ToInt(), w = b[2].ToInt(), h = b[3].ToInt();

		// A constant's methods fail the JIT (EmitPARAM), so each is read through a local.
		String hex = STEEL;
		int steel = hex.ToInt(16);
		hex = EDGE;
		int edge = hex.ToInt(16);

		TextureID plate = TexMan.CheckForTexture(PLATE, TexMan.Type_Any);
		bool art = plate.IsValid();

		double slat = h / double(SLATS);
		double half = p < 0.5 ? p * 2 : p * 2 - 1;

		for(int k = 0; k < SLATS; k++)
		{
			double t = clamp((half - LAG * k / (SLATS - 1)) / (1 - LAG), 0.0, 1.0);
			t = t * t * (3 - 2 * t);

			double shut = p < 0.5 ? t : 1 - t;
			if(shut <= 0) continue;

			int row = (seed & 1) ? SLATS - 1 - k : k;
			int top = y + int(row * slat);

			// Screen.Dim draws past the clip's right and foot, so the last slat stops at the box's.
			int tall = min(int(ceil(slat * shut)), y + h - top);

			// The slat: its band of the plate, cut by DTA_ClipTop and DTA_ClipBottom inside the PDA's clip, darkened
			// in the steel (solid steel without the image); then its lit edge.
			if(art)
				Screen.DrawTexture(plate, false, x, y, DTA_DestWidth, w, DTA_DestHeight, h,
								   DTA_ClipTop, top, DTA_ClipBottom, top + tall);
			Screen.Dim(steel, art ? 0.45 : 1.0, x, top, w, tall);
			if(tall > 2) Screen.Dim(edge, 0.8, x, top + tall - 2, w, 2);
		}
	}
}

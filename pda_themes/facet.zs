// FACET: skin.* (docs/themes.md). For Siren, after its own quiet interface and a cyberpunk HUD drawn in blue: navy
// glass cut at two corners, one blue for where you are, and a field of triangles over the dimmed game, blue falling
// from the top right and copper rising from the foot.
class PDAThemes_Facet : Service
{
	const NAME = "FACET";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Siren";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. List() .. Bar();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Told by classes only Siren declares, held by name.
	clearscope static bool Playing()
	{
		return Has('SirenItem') || Has('Si_WaterHandler');
	}

	private clearscope static bool Has(Name n)
	{
		class<Object> c = n;

		return c != null;
	}

	// The game shows through dark navy. Copper is kept for warnings; everything chosen is blue.
	private clearscope static String Colors()
	{
		return "ground=03070c|dim=0.82"
			.. "|chassis=0a1420|glass=08111c|glassEdge=2f5577|well=050a12"
			.. "|rule=2f5577|divider=1c3448|scan=12263a"
			.. "|accent=4fb3ff|accentDim=2a5c88|select=0f3456|hover=0a2238"
			.. "|glow=1a5c9a|seek=4fb3ff|flash=0a2238|flare=e0874a"
			.. "|ink=e6f3ff|inkDim=7d93a8|inkHover=ffffffff|cursor=4fb3ff|absent=2a3a4a"
			.. "|iconInk=9aaabb|iconInkOn=ffffff"
			.. "|panelFill=0|ringScale=0"
			.. "|statusInk=4fb3ff|statusLiveInk=e0874a";
	}

	private clearscope static String Type()
	{
		return "|face=FACTEXT|headFace=FACHEAD|textScale=1.0|railText=1.05"
			.. "|whiteText=FacetWhite|grayText=FacetGray|dimText=FacetDim|goldText=FacetBlue|restText=FacetGray";
	}

	// The panels carry their own glass (panelFill=0), so their cut corners stay cut (tools/make_facet.py).
	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/facet/ground.png"
			.. "|panelArt=graphics/facet/panel9.png,48,48,48,48"
			.. "|buttonArt=graphics/facet/button9.png,12,12,12,12"
			.. "|buttonOnArt=graphics/facet/button9_on.png,12,12,12,12"
			.. "|controlForm=cut|chipArt=graphics/facet/button9.png,12,12,12,12|chipOnArt=graphics/facet/button9_on.png,12,12,12,12"
			// Between pages the seeker lines make one pass from a corner, lighting the triangles behind them.
			.. "|seekPass=1|seekWake=0.12|seekFacet=96|seekFacetArt=graphics/facet/facet.png|seekNodeArt=graphics/facet/node.png";
	}

	// The list: the open name on a faint blue band with a solid bar down its left edge.
	private clearscope static String List()
	{
		return "|nav=menu|rowArt=graphics/facet/row9.png,8,6,8,6";
	}

	// Along the top or bottom: a strip of the glass, the open one underlined in blue.
	private clearscope static String Bar()
	{
		return "|barText=1.1"
			.. "|barStripArt=graphics/facet/strip9.png,12,5,12,5|barCellOnArt=graphics/facet/cell9_on.png,6,6,6,6";
	}

	// The automap in the page's blue: secrets in cyan, keys in copper, monsters awake in red and asleep in slate.
	private clearscope static String Map()
	{
		return "wall=4fb3ff|edge=2f5577|secret=5bd6fa|missed=2a4a66|key=e0874a"
			.. "|awake=ff6a4d|asleep=6f879c|friend=7cd6a0|item=c9d6e2|you=e6f3ff"
			.. "|dark=0.75|lampReach=600|awakeReach=220|asleepReach=80|pulse=0.5"
			.. "|cone=0.24|coneReach=540|glow=1.0";
	}
}

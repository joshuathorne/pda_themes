// CASTLE: skin.* (docs/themes.md). For Brutal Wolfenstein: its blue stone, the red marble plates and
// yellow lettering of its menus, and blood between pages.
class PDAThemes_Castle : Service
{
	const NAME = "CASTLE";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Wolfenstein";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. List() .. Bar() .. Wheel();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Told by the base of its weapons, held by name.
	clearscope static bool Playing()
	{
		Name n = "DefaultBWgun";
		class<Actor> c = n;

		return c != null;
	}

	private clearscope static String Colors()
	{
		return "ground=050818|dim=1.0"
			.. "|chassis=1a0606|glass=3a0806|glassEdge=c8a040|well=120202"
			.. "|rule=8a1a12|divider=5a120c|scan=5a120c"
			.. "|accent=ffd23c|accentDim=7a5a10|select=8c1410|hover=4a0a08"
			.. "|glow=6a0c08|seek=ffd23c|flash=3a0604|flare=fff090"
			.. "|ink=f4f0e8|inkDim=a8a4a0|inkHover=ffffffff"
			.. "|cursor=ffd23c|absent=5a5660"
			.. "|panelFill=0.86|ringScale=0.6";
	}

	private clearscope static String Type()
	{
		return "|face=CASTEXT|headFace=CASHEAD|textScale=0.9|wheelText=1.4|textPixel=3|smallCaps=1"
			.. "|whiteText=CastleChalk|grayText=CastleStone|dimText=CastleSlate|goldText=CastleGold";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|statusText=GATHERING INTEL|statusLive=GOING HARD"
			.. "|groundArt=graphics/castle/ground.jpg"
			.. "|panelArt=graphics/castle/panel9.png,32,32,32,32"
			.. "|buttonArt=graphics/castle/button9.png,10,10,10,10"
			.. "|buttonOnArt=graphics/castle/button9_on.png,10,10,10,10"
			.. "|controlForm=bevel|chipArt=graphics/castle/button9.png,10,10,10,10|chipOnArt=graphics/castle/button9_on.png,10,10,10,10"
			// Between pages blood runs down the screen.
			.. "|bleedArt=graphics/grimoire/blood.png|turnPace=1.8|cue=pda_themes/pour";
	}

	private clearscope static String List()
	{
		return "|nav=list|listIcons=1"
			.. "|navArt=graphics/castle/nav9.png,14,14,14,14"
			.. "|iconFrameArt=graphics/castle/icon9.png,6,6,6,6"
			.. "|rowArt=graphics/castle/row9.png,6,6,6,6";
	}

	// The bar: red banners hung from a lintel of blue stone, the open one let down its full length
	// (tools/make_bars.py, castle).
	private clearscope static String Bar()
	{
		return "|barText=1.0|barStripArt=graphics/castle/lintel9.png,40,10,40,10"
			.. "|barCellArt=graphics/castle/banner9.png,14,35,14,36|barCellOnArt=graphics/castle/banner9_on.png,14,35,14,36";
	}

	// The wheel, on the right: a war table: blue stone, an iron band with rivets that turn, shield seats, a sword (tools/make_wheels.py).
	private clearscope static String Wheel()
	{
		return "|wheelEdge=right|wheelShows=7|wheelArt=graphics/castle/wheel.png|wheelRimArt=graphics/castle/wheel_rim.png"
			.. "|seatArt=graphics/castle/wheel_seat.png|seatOnArt=graphics/castle/wheel_seat_on.png"
			.. "|pointerArt=graphics/castle/wheel_pointer.png";
	}

	private clearscope static String Map()
	{
		return "wall=6c84e0|edge=26306c|secret=ffd23c|missed=8a6a14"
			.. "|awake=ff3a24|asleep=8c2418|friend=88c0a0|item=e8d48c|you=fff4c0"
			.. "|dark=0.5|lampReach=600|awakeReach=220|asleepReach=80|pulse=0.6"
			.. "|cone=0.26|coneReach=540|glow=1.1";
	}
}

// CHARNEL: skin.* (docs/themes.md). For BlooM, where Doom meets Blood: its menu's
// lettering and skull, its status bar's pewter, and its steel walls that rot down to meat and pipes.
class PDAThemes_Charnel : Service
{
	const NAME = "CHARNEL";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "BlooM";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. List() .. Bar() .. Wheel();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Told by a class of its own, held by name.
	clearscope static bool Playing()
	{
		Name n = "BloodGargoyle";
		class<Actor> c = n;

		return c != null;
	}

	private clearscope static String Colors()
	{
		return "ground=080808|dim=1.0"
			.. "|chassis=1c1c1c|glass=080808|glassEdge=8e8e90|well=030303"
			.. "|rule=5c5a58|divider=3a3836|scan=3a3836"
			.. "|accent=d81810|accentDim=5a1410|select=5c0806|hover=300605"
			.. "|glow=4a0604|seek=ff4030|flash=2c0403|flare=ff5a40"
			.. "|ink=ece8e0|inkDim=8a867e|inkHover=ffffffff"
			.. "|cursor=ff3020|absent=44423e"
			.. "|panelFill=0.74|ringScale=0.6";
	}

	private clearscope static String Type()
	{
		return "|face=CHATEXT|headFace=CHAHEAD|textScale=1.2|wheelText=1.5"
			.. "|whiteText=CharnelChalk|grayText=CharnelSlate|dimText=CharnelCoal|goldText=CharnelGore|restText=CharnelLead";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/charnel/ground.jpg"
			.. "|panelArt=graphics/charnel/panel9.png,20,20,20,20"
			.. "|buttonArt=graphics/charnel/button9.png,20,20,20,20"
			.. "|buttonOnArt=graphics/charnel/button9_on.png,20,20,20,20"
			.. "|controlForm=bevel|chipArt=graphics/charnel/button9.png,20,20,20,20|chipOnArt=graphics/charnel/button9_on.png,20,20,20,20"
			.. "|barArt=graphics/charnel/bar.png|barStats=1"
			// Between pages the wall rots through, in half a second.
			.. "|rotArt=graphics/charnel/plate.jpg|rotArt2=graphics/charnel/flesh.jpg|turnPace=1.8|cue=pda_themes/rot"
			.. "|emblem=graphics/charnel/splat.png"
			.. "|emblemAlpha=0.30|emblemFrac=1.05|emblemBiasX=0.5";
	}

	private clearscope static String List()
	{
		// The 1-bit icons in the menu's red on the wheel's steel bolts and in the bar's dark spinal canals, and
		// bone on the blood-soaked open seat.
		return "|nav=list|iconSuffix=_r|iconInk=d81810|iconInkOn=ece8e0"
			.. "|rowArt=graphics/charnel/row9.png,90,10,130,10"
			.. "|cursorArt=graphics/charnel/skull1.png|cursorArt2=graphics/charnel/skull2.png";
	}

	// The bar: a spine, a vertebra for each destination on a cord of sinew in a rusted iron strip, the open one
	// soaked (tools/make_bars.py, charnel).
	private clearscope static String Bar()
	{
		return "|barText=1.15|barStripArt=graphics/charnel/strip9.png,64,9,64,9"
			.. "|barCellArt=graphics/charnel/cord9.png,8,44,8,44|barCellOnArt=graphics/charnel/cord9_on.png,8,44,8,44"
			.. "|barSeatArt=graphics/charnel/vertebra.png|barSeatOnArt=graphics/charnel/vertebra_on.png";
	}

	// The wheel, on the right: a flesh gear: a ring of meat in rusted plate, saw teeth that turn, bolt seats, a meat hook (tools/make_wheels.py).
	private clearscope static String Wheel()
	{
		return "|wheelEdge=right|wheelShows=9|wheelArt=graphics/charnel/wheel.png|wheelRimArt=graphics/charnel/wheel_rim.png"
			.. "|seatArt=graphics/charnel/wheel_seat.png|seatOnArt=graphics/charnel/wheel_seat_on.png"
			.. "|pointerArt=graphics/charnel/wheel_pointer.png";
	}

	private clearscope static String Map()
	{
		return "wall=b4b0a8|edge=4a4844|secret=d8a860|missed=7a5a30"
			.. "|awake=ff2a18|asleep=8a1c14|friend=78a0b8|item=c8b48c|you=f4ece0"
			.. "|dark=0.6|lampReach=560|awakeReach=220|asleepReach=80|pulse=0.6"
			.. "|cone=0.24|coneReach=520|glow=1.1";
	}
}

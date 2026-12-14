// THE DARK SANCTUM: skin.* (docs/themes.md). Doom's hell, in church: green marble, candles, and
// a rose window that breaks between pages.
class PDAThemes_Sanctum : Service
{
	const NAME = "THE DARK SANCTUM";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Doom";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. Wheel() .. Rail() .. Bar();
		if(request == "skin.map")   return Map();

		return "";
	}

	private clearscope static String Colors()
	{
		return "ground=060504|dim=1.0"
			.. "|chassis=1c1914|glass=080706|glassEdge=a89470|well=040303"
			.. "|rule=6a543a|divider=40342a|scan=40342a"
			.. "|accent=e0641c|accentDim=5a3018|select=4c120a|hover=2c100a"
			.. "|glow=4a1c08|seek=420a08|flash=2c1006|flare=ffb050"
			.. "|ink=e6dac0|inkDim=8e8268|inkHover=ffffffff"
			.. "|cursor=ff7a24|absent=48423a"
			.. "|panelFill=0.66|ringScale=0.6";
	}

	private clearscope static String Type()
	{
		return "|face=SANTEXT|headFace=SANHEAD|textScale=1.25|wheelText=2.0|smallCaps=1"
			.. "|whiteText=SanctumBone|grayText=SanctumAsh|dimText=SanctumSoot|goldText=SanctumEmber";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/sanctum/ground.jpg"
			.. "|cornerArt=graphics/sanctum/corner.png"
			.. "|panelArt=graphics/sanctum/panel9.png,18,18,18,18"
			.. "|controlForm=bevel"
			.. "|footArt=graphics/sanctum/beads.png"
			.. "|lifeArt=graphics/sanctum/skull.png"
			// Between pages a window breaks.
			.. "|shatterArt=graphics/sanctum/window.jpg|cue=pda_themes/bell"
			.. "|emblem=graphics/sanctum/emblem.png"
			.. "|emblemAlpha=0.16|emblemFrac=0.86|emblemBiasX=0.5";
	}

	private clearscope static String Wheel()
	{
		return "|nav=wheel|wheelShows=9|iconSuffix=_s"
			.. "|wheelArt=graphics/sanctum/wheel.png"
			.. "|wheelHubArt=graphics/sanctum/hub.png"
			.. "|wheelRimArt=graphics/sanctum/rim.png"
			.. "|seatArt=graphics/sanctum/seat.png"
			.. "|seatOnArt=graphics/sanctum/seat_on.png"
			.. "|pointerArt=graphics/sanctum/pointer.png";
	}

	// The rail, down the right: a hymn board of black marble, each destination in a slot between brass rails,
	// the open one's lit by candlelight (tools/make_sanctum.py, board, slot).
	private clearscope static String Rail()
	{
		return "|railEdge=right|railText=1.3"
			.. "|navArt=graphics/sanctum/board9.png,18,120,18,48"
			.. "|railCellArt=graphics/sanctum/slot9.png,14,35,14,35"
			.. "|railCellOnArt=graphics/sanctum/slot9_on.png,14,35,14,35";
	}

	// The bar: a cornice of green marble, each destination in the wheel's quatrefoil, the open one's alight
	// (tools/make_sanctum.py, cornice).
	private clearscope static String Bar()
	{
		return "|barText=1.15|barStripArt=graphics/sanctum/cornice9.png,44,10,44,12"
			.. "|barSeatArt=graphics/sanctum/seat.png|barSeatOnArt=graphics/sanctum/seat_on.png";
	}

	// Marble by candlelight.
	private clearscope static String Map()
	{
		return "wall=a8a880|edge=4c4a38|secret=d8a040|missed=80501c"
			.. "|awake=ff3a14|asleep=8c2410|friend=88a8a0|item=d0b47c|you=ffc878"
			.. "|dark=0.5|lampReach=600|awakeReach=210|asleepReach=80|pulse=0.6"
			.. "|cone=0.26|coneReach=540|glow=1.15";
	}
}

// WASTELAND: skin.* (docs/themes.md). For Ashes: green terminal text in pixels, names in orange, flat navy boxes, a
// radio tuner's wheel on the left, a rail along the top with each destination in a glowing ring, a dark that
// breaks into blocks, and pages that arrive as a signal.
class PDAThemes_Wasteland : Service
{
	const NAME = "WASTELAND";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Ashes";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. Rail() .. List() .. Wheel();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Told by its map item, which Ashes 2063 and Afterglow both declare, held by name.
	clearscope static bool Playing()
	{
		Name n = "Ashesmap";
		class<Actor> c = n;

		return c != null;
	}

	private clearscope static String Colors()
	{
		return "ground=060609|dim=1.0"
			.. "|chassis=18161f|glass=18161f|glassEdge=34324a|well=0c0b12"
			.. "|rule=34324a|divider=262436|scan=34324a|scanAlpha=0.05"
			.. "|accent=e89634|accentDim=6a4418|select=2e2638|hover=1e1a28"
			.. "|glow=3a3060|seek=60be56|flash=0c0b12|flare=e8402e"
			.. "|ink=70d064|inkDim=3c6a36|inkHover=ffffffff"
			.. "|cursor=e89634|absent=2a2834"
			.. "|panelFill=0.92|ringScale=0";
	}

	private clearscope static String Type()
	{
		// Both faces stand on VT323's dot grid, 2 units a dot: sizes snap to whole screen pixels a dot.
		return "|face=WASTEXT|warnText=WastelandAlert|badText=WastelandFlare|goodText=WastelandSignal|headFace=WASHEAD|textScale=1.15|textPixel=2|textPairAt=1200"
			.. "|whiteText=WastelandSignal|grayText=WastelandStatic|dimText=WastelandNoise|goldText=WastelandAlert";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/wasteland/ground.jpg"
			.. "|panelArt=graphics/wasteland/panel9.png,6,6,6,6"
			.. "|buttonArt=graphics/wasteland/button9.png,6,6,6,6"
			.. "|buttonOnArt=graphics/wasteland/button9_on.png,6,6,6,6"
			.. "|controlForm=cut|chipArt=graphics/wasteland/button9.png,6,6,6,6|chipOnArt=graphics/wasteland/button9_on.png,6,6,6,6"
			// Between pages the next one comes in as figures, then words.
			.. "|decode=1|cue=pda_themes/signal";
	}

	// The rail, along the top: each destination in a portrait's glowing ring.
	private clearscope static String Rail()
	{
		return "|railEdge=top|iconSuffix=_r|barText=1.3|railFrame=0"
			.. "|iconRingArt=graphics/wasteland/ring.png";
	}

	// The menu, down the right: a radio's channel list on an LCD panel, the open channel lit, a cursor blinking
	// at it (tools/make_bars.py, wasteland).
	private clearscope static String List()
	{
		return "|menuEdge=right|navArt=graphics/wasteland/lcd9.png,16,16,16,16"
			.. "|rowArt=graphics/wasteland/lcdrow9.png,6,3,3,3"
			.. "|cursorArt=graphics/wasteland/lcdcursor0.png|cursorArt2=graphics/wasteland/lcdcursor1.png";
	}

	// Its own: the wheel, a radio tuner: an LCD strip of seats, a frequency scale that turns, a needle (tools/make_wheels.py).
	private clearscope static String Wheel()
	{
		return "|nav=wheel|wheelShows=11|wheelArt=graphics/wasteland/wheel.png|wheelRimArt=graphics/wasteland/wheel_rim.png"
			.. "|seatArt=graphics/wasteland/wheel_seat.png|seatOnArt=graphics/wasteland/wheel_seat_on.png"
			.. "|pointerArt=graphics/wasteland/wheel_pointer.png";
	}

	private clearscope static String Map()
	{
		return "wall=6ec8f0|edge=24425e|secret=e8c040|missed=7a6a20"
			.. "|awake=ff4030|asleep=8a2018|friend=8ce0a0|item=cff5d6|you=ffffff"
			.. "|dark=0.6|lampReach=600|awakeReach=220|asleepReach=80|pulse=0.5"
			.. "|cone=0.24|coneReach=540|glow=1.0";
	}
}

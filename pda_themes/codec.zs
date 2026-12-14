// CODEC: skin.* (docs/themes.md). For Siren, set as its codec calls are: green terminal text in pixels, names
// in orange, flat navy boxes, the destinations along the top each in a portrait's glowing ring, a dark that
// breaks into blocks as its title does, and pages that arrive as a signal.
class PDAThemes_Codec : Service
{
	const NAME = "CODEC";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Siren";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. Bar() .. Rail() .. Wheel();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Told by its player class, held by name.
	clearscope static bool Playing()
	{
		Name n = "Siren_BasePlayer";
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
		return "|face=CODTEXT|headFace=CODHEAD|textScale=1.15"
			.. "|whiteText=CodecSignal|grayText=CodecStatic|dimText=CodecNoise|goldText=CodecAlert";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/codec/ground.jpg"
			.. "|panelArt=graphics/codec/panel9.png,6,6,6,6"
			.. "|buttonArt=graphics/codec/button9.png,6,6,6,6"
			.. "|buttonOnArt=graphics/codec/button9_on.png,6,6,6,6"
			.. "|controlForm=cut|chipArt=graphics/codec/button9.png,6,6,6,6|chipOnArt=graphics/codec/button9_on.png,6,6,6,6"
			// Between pages the next one comes in as figures, then words.
			.. "|decode=1|cue=pda_themes/signal";
	}

	// Its own: the bar, each destination in a portrait's glowing ring.
	private clearscope static String Bar()
	{
		return "|nav=bar|iconSuffix=_r|barText=1.3"
			.. "|iconRingArt=graphics/codec/ring.png";
	}

	// The rail, down the right: a radio's channel list on an LCD panel, the open channel lit, a cursor blinking
	// at it (tools/make_bars.py, codec).
	private clearscope static String Rail()
	{
		return "|rail=list|railEdge=right|navArt=graphics/codec/lcd9.png,16,16,16,16"
			.. "|rowArt=graphics/codec/lcdrow9.png,6,3,3,3"
			.. "|cursorArt=graphics/codec/lcdcursor0.png|cursorArt2=graphics/codec/lcdcursor1.png";
	}

	// The wheel, on the left: a radio tuner: an LCD strip of seats, a frequency scale that turns, a needle (tools/make_wheels.py).
	private clearscope static String Wheel()
	{
		return "|wheelEdge=left|wheelShows=11|wheelArt=graphics/codec/wheel.png|wheelRimArt=graphics/codec/wheel_rim.png"
			.. "|seatArt=graphics/codec/wheel_seat.png|seatOnArt=graphics/codec/wheel_seat_on.png"
			.. "|pointerArt=graphics/codec/wheel_pointer.png";
	}

	private clearscope static String Map()
	{
		return "wall=6ec8f0|edge=24425e|secret=e8c040|missed=7a6a20"
			.. "|awake=ff4030|asleep=8a2018|friend=8ce0a0|item=cff5d6|you=ffffff"
			.. "|dark=0.6|lampReach=600|awakeReach=220|asleepReach=80|pulse=0.5"
			.. "|cone=0.24|coneReach=540|glow=1.0";
	}
}

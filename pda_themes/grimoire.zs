// GRIMOIRE: skin.* (docs/themes.md). Every value is a role the PDA documents; the
// images, fonts and sounds are this mod's own files.
class PDAThemes_Grimoire : Service
{
	const NAME = "GRIMOIRE";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Hexen";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. Wheel() .. Rail() .. Bar() .. Sounds();

		// The map under this skin, in the same colors.
		if(request == "skin.map")   return PDAThemes_Map.Roles();

		return "";
	}

	// Hexen's menus are red, Heretic's green; any other game takes Heretic's.
	clearscope static bool Hexen() { return gameinfo.gametype & GAME_Hexen; }

	private clearscope static String Colors()
	{
		String own = Hexen() ? "select=4c130e|hover=2a1412" : "select=22401a|hover=1a2416";

		return own
			.. "|ground=0b0a0a|dim=1.0"
			.. "|chassis=1d1a18|glass=0a0909|glassEdge=a8acb0|well=050404"
			.. "|rule=9a8456|divider=6a5a3c|scan=6a5a3c"
			.. "|accent=d8a84a|accentDim=5c4a2c"
			.. "|glow=4a3210|seek=d8b070|flash=2a2010|flare=e0b860"
			.. "|ink=efe8d6|inkDim=8f8772|inkHover=ffffffff"
			.. "|cursor=d8281a|absent=4c463a"
			.. "|panelFill=0.66|ringScale=0.4";
	}

	private clearscope static String Type()
	{
		return "|face=GRIMTEXT|warnText=GrimoireEmber|badText=GrimoireBlood|goodText=GrimoireVerdigris|headFace=" .. (Hexen() ? "GRIMHEXN" : "GRIMHTIC")
			.. "|textScale=1.25|wheelText=2.0";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/grimoire/ground.png"
			.. "|cornerArt=graphics/grimoire/corner.png"
			.. "|panelArt=graphics/grimoire/panel9.png,16,16,16,16"
			.. "|controlForm=bevel"
			.. "|footArt=graphics/grimoire/chain.png"
			.. "|lifeArt=graphics/grimoire/gem.png"
			// Between pages: Hexen bleeds, and Heretic's book turns a leaf.
			.. (Hexen() ? "|bleedArt=graphics/grimoire/blood.png|cue=pda_themes/splash"
					   : "|leafArt=graphics/grimoire/leaf.png|cue=pda_themes/page")
			// emblem sets its own opacity, so emblemAlpha follows it.
			.. "|emblem=graphics/grimoire/seal.png"
			.. "|emblemAlpha=0.10|emblemFrac=0.8|emblemBiasX=0.5|emblemSpin=1.5";
	}

	// The rail: the bar's steel, gold and black leather stood on end, a leather tab for each destination; the
	// one under the pointer stands further out, the open one all the way (tools/make_grimoire.py, index).
	private clearscope static String Rail()
	{
		return "|railText=1.3"
			.. "|navArt=graphics/grimoire/index9.png,14,24,10,24"
			.. "|railCellArt=graphics/grimoire/tab9.png,46,39,76,40"
			.. "|railCellHotArt=graphics/grimoire/tab9_hot.png,46,39,76,40"
			.. "|railCellOnArt=graphics/grimoire/tab9_on.png,46,39,76,40";
	}

	// Menu sounds from the book: paper, a quill and a seal. The six under the stem are in sndinfo.txt; for the
	// PDA's other menu sounds the game's own play (tools/make_sound.py, grimoire).
	private clearscope static String Sounds()
	{
		return "|soundSet=pda_themes/grimoire/";
	}

	// Along the top or bottom: a strip of leather between iron straps, iron scrollwork and a gem at each end; each
	// destination in a socket, the open one's lit (tools/make_grimoire.py, strip).
	private clearscope static String Bar()
	{
		return "|barText=1.15"
			.. "|barStripArt=graphics/grimoire/strip9.png,112,13,112,13"
			.. "|barSeatArt=graphics/grimoire/socket.png"
			.. "|barSeatOnArt=graphics/grimoire/socket_on.png";
	}

	private clearscope static String Wheel()
	{
		return "|nav=wheel|wheelShows=9|iconSuffix=_g"
			.. "|wheelArt=graphics/grimoire/wheel.png"
			.. "|wheelHubArt=graphics/grimoire/glass.png"
			.. "|wheelRimArt=graphics/grimoire/rim.png"
			.. "|seatArt=graphics/grimoire/socket.png"
			.. "|seatOnArt=graphics/grimoire/socket_on.png"
			.. "|pointerArt=graphics/grimoire/arrow.png";
	}
}

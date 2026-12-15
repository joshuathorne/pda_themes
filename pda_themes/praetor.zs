// PRAETOR: skin.* (docs/themes.md). For the Doom 4 conversions, after Embers of Armageddon's menus: the game
// dimmed red behind wide white capitals, the open name boxed in red with two red chevrons before it, frosted
// glass plates as on the HUD, and pages that char and burn through to the next.
class PDAThemes_Praetor : Service
{
	const NAME = "PRAETOR";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Doom 4";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. List() .. Bar();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Told by a class only one of the games declares, held by name: D4D, Embers of Armageddon, Titan, Death
	// Foretold, Argent, Zion, Doom 4 Vanilla.
	clearscope static bool Playing()
	{
		return Has('D4ReplaceService') || Has('EOA_StaticEventHandler') || Has('Titan_Player')
			|| Has('Doom4PlayerDMWeps') || Has('ArgPlayer') || Has('Dumb4Player') || Has('D4V_Shotgun');
	}

	private clearscope static bool Has(Name n)
	{
		class<Object> c = n;

		return c != null;
	}

	// The game shows through dark red, as behind Embers' menus.
	private clearscope static String Colors()
	{
		return "ground=1e0403|dim=0.80"
			.. "|chassis=101317|glass=0b0d11|glassEdge=8aa0b4|well=050607"
			.. "|rule=56606c|divider=2a3038|scan=1a1e24"
			.. "|accent=e8352a|accentDim=6a1a14|select=5e0f0a|hover=2e0a08"
			.. "|glow=7a160c|seek=ff7a2a|flash=2a0604|flare=ffd890"
			.. "|ink=e8ecf0|inkDim=8a949e|inkHover=ffffffff|cursor=e8352a|absent=3a4048"
			.. "|iconInk=b4bec8|iconInkOn=ffffff"
			.. "|panelFill=0|ringScale=0"
			.. "|statusInk=46a0ff|statusLiveInk=e8352a";
	}

	private clearscope static String Type()
	{
		return "|face=PRATEXT|headFace=PRAHEAD|textScale=0.95|railText=1.05"
			.. "|whiteText=PraetorWhite|grayText=PraetorGray|dimText=PraetorDim|goldText=PraetorAmber|restText=PraetorGray";
	}

	// The panels carry their own glass (panelFill=0), so their cut corners stay cut.
	private clearscope static String Page()
	{
		return "|header=0|frameRules=0"
			.. "|groundArt=graphics/praetor/ground.png"
			.. "|panelArt=graphics/praetor/panel9.png,48,48,48,48"
			.. "|buttonArt=graphics/praetor/button9.png,12,12,12,12"
			.. "|buttonOnArt=graphics/praetor/button9_on.png,12,12,12,12"
			.. "|controlForm=cut|chipArt=graphics/praetor/button9.png,12,12,12,12|chipOnArt=graphics/praetor/button9_on.png,12,12,12,12"
			.. "|barArt=graphics/praetor/footband.png"
			// Between pages the page chars, and burns through to embers, and the embers to the next page.
			.. "|rotArt=graphics/praetor/char.jpg|rotArt2=graphics/praetor/embers.jpg|turnPace=2.0|cue=pda_themes/burn";
	}

	// The list: Embers' main menu, the open name boxed in red, two red chevrons blinking before it
	// (tools/make_praetor.py, list).
	private clearscope static String List()
	{
		return "|nav=menu|rowArt=graphics/praetor/row9.png,8,8,8,8"
			.. "|cursorArt=graphics/praetor/cursor0.png|cursorArt2=graphics/praetor/cursor1.png";
	}

	// Along the top or bottom: a strip of the HUD's glass, the open one boxed in red.
	private clearscope static String Bar()
	{
		return "|barText=1.1"
			.. "|barStripArt=graphics/praetor/strip9.png,12,5,12,5|barCellOnArt=graphics/praetor/row9.png,8,8,8,8";
	}

	// The automap as a hologram: walls in light blue.
	private clearscope static String Map()
	{
		return "wall=5ab4ff|edge=1c3c5e|secret=ffc040|missed=7a5a20"
			.. "|awake=ff3a2a|asleep=8a2018|friend=8ce0a0|item=d8ecff|you=ffffff"
			.. "|dark=0.6|lampReach=600|awakeReach=220|asleepReach=80|pulse=0.5"
			.. "|cone=0.24|coneReach=540|glow=1.0";
	}
}

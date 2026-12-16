// THE DARK SANCTUM: skin.* (docs/themes.md). Doom's hell, in church: a nave in near-darkness behind the page, one
// candle on its altar, headings in red as a missal's rubrics, and a shadow that passes down the screen between pages.
class PDAThemes_Sanctum : Service
{
	const NAME = "THE DARK SANCTUM";

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "skin.name")  return NAME;
		if(request == "skin.for")   return "Doom";
		if(request == "skin.base")  return "plain";
		if(request == "skin.roles") return Colors() .. Type() .. Page() .. Rail();
		if(request == "skin.map")   return Map();

		return "";
	}

	// Black, ash and bone; dried blood where a choice stands, candlelight only at the cursor.
	private clearscope static String Colors()
	{
		return "ground=030303|dim=1.0"
			.. "|chassis=0a0908|glass=060505|glassEdge=2e2a26|well=020202"
			.. "|rule=2a2622|divider=1a1816|scan=1a1816"
			.. "|accent=8a2a1c|accentDim=3a120c|select=2a0c08|hover=160806"
			.. "|glow=2a0c08|seek=3a0a06|flash=0a0404|flare=c8853a"
			.. "|ink=cfc6b4|inkDim=6e665a|inkHover=ffffffff"
			.. "|cursor=c8853a|absent=2a2622"
			.. "|panelFill=0.80|ringScale=0.6";
	}

	// An old hymnal's type: IM Fell for the text, its small capitals for headings, which stand in red.
	private clearscope static String Type()
	{
		return "|face=SANTEXT|headFace=SANHEAD|textScale=1.25|smallCaps=1"
			.. "|whiteText=SanctumBone|grayText=SanctumAsh|dimText=SanctumSoot|goldText=SanctumRubric";
	}

	private clearscope static String Page()
	{
		return "|header=0|frameRules=0|controlForm=bevel"
			.. "|groundArt=graphics/sanctum/ground.jpg"
			// Between pages a shadow passes down the screen, under a bell (tools/make_sanctum.py, shadow_sheet).
			.. "|bleedArt=graphics/sanctum/shadow.png|cue=pda_themes/bell";
	}

	// The rail, down the right, unframed.
	private clearscope static String Rail()
	{
		return "|nav=rail|railEdge=right|railText=1.3|iconSuffix=_s";
	}

	// Stone by one candle.
	private clearscope static String Map()
	{
		return "wall=8a8470|edge=3a382c|secret=b08a40|missed=60401c"
			.. "|awake=c8301a|asleep=6a1c10|friend=78908a|item=a8946a|you=d8b070"
			.. "|dark=0.62|lampReach=560|awakeReach=200|asleepReach=80|pulse=0.5"
			.. "|cone=0.24|coneReach=500|glow=0.9";
	}
}

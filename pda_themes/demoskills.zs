// The SKILLS DEMO pages: guide.* (docs/skills.md). One page for each kind of block. Shown with the
// DEMO tab (PDAThemes_Demo.On).
class PDAThemes_DemoSkills : Service
{
	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "guide.for") return "skills";

		// "TITLE;KEY;PARENT"
		if(request == "guide.entries")
			return PDAThemes_Demo.On() ? "SKILLS DEMO;d|TEXT;d.text;d|KEYS;d.keys;d|MOVE;d.move;d|IMAGE;d.image;d|VIDEO;d.video;d|MEDIA;d.media;d|LINK;d.link;d|LIVE;d.live;d" : "";

		if(request != "guide.page") return "";

		// Blocks, "KIND;PAYLOAD", joined by "|".
		if(s == "d")
			return "HEAD;SKILLS DEMO"
				.. "|TEXT;A page for each kind of block."
				.. "|NOTE;pda_themes/demoskills.zs";

		if(s == "d.text")
			return "HEAD;HEAD"
				.. "|TEXT;TEXT: a paragraph."
				.. "|NOTE;NOTE: a quieter one."
				.. "|RULE;"
				.. "|TEXT;RULE: the line above this.";

		if(s == "d.keys")
			return "HEAD;KEYS"
				.. "|TEXT;The player's own key for a console command."
				.. "|KEYS;FIRE=+attack,USE=+use,UNBOUND=pda_themes_unbound";

		// A word is a control; [command] is the player's keys for it.
		if(s == "d.move")
			return "HEAD;MOVE"
				.. "|TEXT;A move's inputs in order, beside a KEYS row."
				.. "|KEYS;FIRE=+attack"
				.. "|MOVE;SLIDE=Run + [+crouch]"
				.. "|MOVE;COMBO=[+attack] -> [+altattack], [+altattack]";

		if(s == "d.image")
			return "HEAD;IMAGE|TEXT;A picture, under the text.|IMAGE;graphics/charnel/flesh.jpg";

		if(s == "d.video")
			return "HEAD;VIDEO|TEXT;A clip, looping.|VIDEO;clips/charnel.ivf";

		if(s == "d.media")
			return "HEAD;MEDIA|TEXT;MEDIA LEFT: the clip in a column on the left of the text.|MEDIA;LEFT|VIDEO;clips/charnel.ivf";

		// This mod's MENUDEF adds PDAThemes_Options to OptionsMenu, so SETTINGS has it as a category.
		if(s == "d.link")
			return "HEAD;LINK|TEXT;A button that opens a mod's option menu in SETTINGS.|LINK;PDA Themes=PDAThemes_Options";

		// Read when the entry is chosen.
		if(s == "d.live")
			return "HEAD;LIVE|TEXT;A page can read the game: this map is " .. Level.MapName .. ".";

		return "";
	}
}

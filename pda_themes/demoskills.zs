// The SKILLS DEMO pages: guide.* (docs/skills.md). One page for each kind of block. Shown while
// pda_dev is 1.
class PDAThemes_DemoSkills : Service
{
	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "guide.for") return "skills";

		// "TITLE;KEY;PARENT"
		if(request == "guide.entries")
			return PDAThemes_Demo.On() ? "SKILLS DEMO;d|TEXT;d.text;d|KEYS;d.keys;d|IMAGE;d.image;d|VIDEO;d.video;d|LIVE;d.live;d" : "";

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

		if(s == "d.image")
			return "HEAD;IMAGE|TEXT;A picture, under the text.|IMAGE;graphics/sanctum/window.jpg";

		if(s == "d.video")
			return "HEAD;VIDEO|TEXT;A clip, looping.|VIDEO;clips/sanctum.ivf";

		// Read when the entry is chosen.
		if(s == "d.live")
			return "HEAD;LIVE|TEXT;A page can read the game: this map is " .. Level.MapName .. ".";

		return "";
	}
}

// The map style: map.* (DEVELOPING.md, Map styles).
class PDAThemes_Map : Service
{
	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "map.name")  return "TORCHLIGHT";
		if(request == "map.base")  return "lights";
		if(request == "map.roles") return Roles();
		if(request == "map.mark")  return Mark(s);

		return "";
	}

	override int GetIntUI(String request, String s, int i, double d, Object o, Name n)
	{
		return request == "map.marks" ? 1 : 0;
	}

	// Gold ink, lit by a torch.
	clearscope static String Roles()
	{
		return "wall=c8a262|edge=6a5838|secret=b478dc|missed=b03020"
			.. "|awake=ff5526|asleep=" .. (PDAThemes_Grimoire.Hexen() ? "8c2a20" : "4d8a3a")
			.. "|friend=68a4dc|item=dcbc74|you=ffc476"
			.. "|dark=0.5|lampReach=620|awakeReach=210|asleepReach=72|pulse=0.55"
			.. "|cone=0.30|coneReach=560|glow=1.15"
			.. "|glowArt=graphics/grimoire/map_glow.png"
			.. "|baseArt=graphics/grimoire/map_base.png";
	}

	// What a Hexen player walks past: puzzle pieces, and the parts of the class's fourth weapon.
	private clearscope static String Mark(String cls)
	{
		Name n = cls;
		class<Actor> c = n;

		if(!c) return "";

		if(c is "PuzzleItem")  return "name=PUZZLE ITEM|color=d070ff";
		if(c is "WeaponPiece") return "name=WEAPON PIECE|color=ffe070";

		return "";
	}
}

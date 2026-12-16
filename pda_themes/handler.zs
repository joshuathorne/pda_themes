// What a Service cannot do: put a theme on the first time the mod loads in its game, and act in play.
class PDAThemes_Handler : StaticEventHandler
{
	// Events PDAThemes_Demo has sent.
	int demos;

	override void OnRegister()
	{
		// By name, and null without the PDA.
		let cv = CVar.FindCVar('pda_skin');
		if(!cv || pda_themes_worn) return;

		String theme = Own();
		if(theme.Length() == 0) return;

		cv.SetString(theme);
		CVar.FindCVar('pda_themes_worn').SetBool(true);
	}

	// The theme made for the game being played; "" leaves the player's.
	private clearscope static String Own()
	{
		if(gameinfo.gametype & GAME_Raven) return PDAThemes_Grimoire.NAME;
		if(PDAThemes_Charnel.Playing()) return PDAThemes_Charnel.NAME;
		if(PDAThemes_Castle.Playing()) return PDAThemes_Castle.NAME;
		if(PDAThemes_Wasteland.Playing()) return PDAThemes_Wasteland.NAME;
		if(PDAThemes_Praetor.Playing()) return PDAThemes_Praetor.NAME;
		if(PDAThemes_Facet.Playing()) return PDAThemes_Facet.NAME;

		return "";
	}

	// pda.open answers "event:NAME,a,b,c" to send one here. "pda_themes_use,<number>" from PDAThemes_Relics:
	// the puzzle item of that number, used where its carrier stands.
	override void NetworkProcess(ConsoleEvent e)
	{
		if(e.Name == "pda_themes_demo") demos++;
		if(e.Name != "pda_themes_use" || e.Player < 0 || !playeringame[e.Player]) return;

		let mo = players[e.Player].mo;
		if(!mo || mo.health <= 0) return;

		for(let it = mo.Inv; it; it = it.Inv)
		{
			let p = PuzzleItem(it);

			if(p && p.PuzzleItemNumber == e.Args[0])
			{
				mo.UseInventory(p);
				return;
			}
		}
	}
}

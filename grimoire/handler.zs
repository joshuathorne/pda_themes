// What a Service cannot do: put a theme on the first time the mod loads in its game, and act in play.
class Grim_Handler : StaticEventHandler
{
	override void OnRegister()
	{
		// By name, and null without the PDA.
		let cv = CVar.FindCVar('pda_skin');
		if(!cv || grim_worn) return;

		String theme = Own();
		if(theme.Length() == 0) return;

		cv.SetString(theme);
		CVar.FindCVar('grim_worn').SetBool(true);
	}

	// The theme made for the game being played; "" leaves the player's.
	private clearscope static String Own()
	{
		if(gameinfo.gametype & GAME_Raven) return Grim_Skin.NAME;

		return Grim_Charnel.Playing() ? Grim_Charnel.NAME : "";
	}

	// "event:grim_use,<number>" from Grim_Relics: the puzzle item of that number, used where its
	// carrier stands.
	override void NetworkProcess(ConsoleEvent e)
	{
		if(e.Name != "grim_use" || e.Player < 0 || !playeringame[e.Player]) return;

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

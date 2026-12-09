// SKILLS pages: guide.* (pda DEVELOPING.md, SKILLS pages). One on each theme, with a clip of it, and
// a group for the game being played.
// Figures come from the engine's classes as the page is read.
class PDAThemes_Skills : Service
{
	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "guide.for") return "skills";

		bool htic = gameinfo.gametype & GAME_Heretic;

		if(request == "guide.entries")
		{
			// "TITLE;KEY" or "TITLE;KEY;PARENT".
			String own = "THEMES;t|GRIMOIRE;t.grimoire;t|CHARNEL;t.charnel;t|THE DARK SANCTUM;t.sanctum;t";

			if(htic)              own = own .. "|HERETIC;h|TOME OF POWER;h.tome;h|ARTIFACTS;h.arti;h";
			if(PDAThemes_Grimoire.Hexen()) own = own .. "|HEXEN;x|MANA;x.mana;x|FOURTH WEAPON;x.four;x|FLECHETTES;x.bag;x";

			return own;
		}

		if(request != "guide.page") return "";

		if(s == "t.grimoire")
			return Theme("GRIMOIRE", "A Heretic and Hexen theme for the PDA.|TEXT;Mouse wheel over the names: turns the wheel.",
						 PDAThemes_Grimoire.Hexen() ? "grimoire_hexen" : "grimoire_heretic");

		if(s == "t.charnel") return Theme("CHARNEL", "A BlooM theme for the PDA.", "charnel");
		if(s == "t.sanctum")  return Theme("THE DARK SANCTUM", "A Doom theme for the PDA.", "sanctum");

		if(s == "h" || s == "x") return "HEAD;ARTIFACTS" .. Keys();
		if(s == "h.tome") return Tome();
		if(s == "h.arti") return Artifacts();
		if(s == "x.mana") return Mana();
		if(s == "x.four") return Fourth();
		if(s == "x.bag")  return Bags();

		return "";
	}

	private clearscope static String Theme(String title, String text, String clip)
	{
		return "HEAD;" .. title .. "|TEXT;" .. text .. "|TEXT;REPLACE UI: changes the theme.|VIDEO;clips/" .. clip .. ".ivf";
	}

	private clearscope static String Keys()
	{
		return "|KEYS;USE=invuse,NEXT=invnext,PREVIOUS=invprev"
			.. "|RULE;|HEAD;FLYING|TEXT;Wings of Wrath last " .. Secs("PowerFlight") .. " seconds."
			.. "|KEYS;UP=+moveup,DOWN=+movedown,LAND=land";
	}

	// A power's length in seconds. Powerup.Duration is stored in tics, or in seconds below zero.
	private clearscope static int Secs(class<Powerup> c)
	{
		int t = GetDefaultByType(c).EffectTics;
		return t < 0 ? -t : t / TICRATE;
	}

	private clearscope static String Tome()
	{
		return "HEAD;TOME OF POWER"
			.. "|TEXT;Changes every weapon for " .. Secs("PowerWeaponLevel2") .. " seconds."
			.. "|TEXT;Staff - hits throw the target back."
			.. "|TEXT;Gauntlets - hits heal you, and reach further."
			.. "|TEXT;Dragon claw - fires an orb that bursts into spikes."
			.. "|TEXT;Hellstaff - calls down a rain of fire."
			.. "|TEXT;Phoenix rod - breathes flame."
			.. "|TEXT;Firemace - lobs a sphere that kills almost anything."
			.. "|RULE;|KEYS;USE=invuse,NEXT=invnext";
	}

	private clearscope static String Artifacts()
	{
		return "HEAD;ARTIFACTS"
			.. "|TEXT;Morph ovum - turns monsters into chickens."
			.. "|TEXT;Chaos device - returns you to the start of the map."
			.. "|TEXT;Time bomb - placed at your feet. Step away."
			.. "|TEXT;Shadowsphere - monsters miss you for " .. Secs("PowerGhost") .. " seconds."
			.. "|TEXT;Ring of invincibility - " .. Secs("PowerInvulnerable") .. " seconds."
			.. Keys();
	}

	private clearscope static String Mana()
	{
		return "HEAD;MANA"
			.. "|TEXT;Blue mana feeds the second weapon."
			.. "|TEXT;Green mana feeds the third."
			.. "|TEXT;The fourth burns both.";
	}

	private clearscope static String Fourth()
	{
		return "HEAD;FOURTH WEAPON"
			.. "|TEXT;Built from three pieces. Only your class's pieces can be taken."
			.. "|TEXT;RELICS shows the ones you hold."
			.. Cost("FIGHTER", "FWeapQuietus")
			.. Cost("CLERIC", "CWeapWraithverge")
			.. Cost("MAGE", "MWeapBloodscourge");
	}

	private clearscope static String Cost(String who, class<Weapon> c)
	{
		let w = GetDefaultByType(c);

		return "|RULE;|HEAD;" .. who .. "|TEXT;" .. w.GetTag() .. " - " .. w.AmmoUse1 .. " blue and "
			.. w.AmmoUse2 .. " green mana a shot.";
	}

	private clearscope static String Bags()
	{
		return "HEAD;FLECHETTES"
			.. "|TEXT;Fighter - thrown. Bounces, then bursts."
			.. "|TEXT;Cleric - leaves a poison cloud."
			.. "|TEXT;Mage - set down. Bursts after a moment."
			.. "|RULE;|KEYS;USE=invuse,NEXT=invnext";
	}
}

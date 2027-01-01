// The DEMO tab: pda.* (docs/tabs.md). One path for each layout, for what Enter can do, and for rows
// that change. Shown while pda_themes_demo is on (Options, PDA Themes).
class PDAThemes_Demo : Service
{
	// "PATH;NAME;SUB;CARD"
	static const String PAGES[] =
	{
		"grid;GRID;THEMES;Pictures, over a card.",
		"panel;PANEL;MONSTERS;One row large, beside the others.",
		"enter;ENTER;ACTIONS;What Enter can do.",
		"live;LIVE;THE LEVEL;Rows that change."
	};

	// "THEME;NAME;PICTURE". An empty THEME is the PDA's own.
	static const String THEMES[] =
	{
		";THE PDA'S OWN;graphics/pdaicon/pda_tab_replaceui.png",
		"GRIMOIRE;GRIMOIRE;graphics/grimoire/arrow.png",
		"CHARNEL;CHARNEL;graphics/charnel/skull1.png",
		"SHUTTER;SHUTTER;graphics/demo/demo.png"
	};

	// pda.row: "CLASS;NAME;SUB;CHAINS". "!" plays a chain once.
	static const String DOOM[] =
	{
		"DoomImp;IMP;FIREBALLS;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death",
		"Demon;PINKY;BITES;WALK=See,ATTACK=!Melee,PAIN=!Pain,DEATH=!Death",
		"Cacodemon;CACODEMON;FLIES;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death",
		"BaronOfHell;BARON;FIREBALLS;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death"
	};

	static const String HERETIC[] =
	{
		"HereticImp;GARGOYLE;FLIES;WALK=See,ATTACK=!Melee,PAIN=!Pain,DEATH=!Death",
		"Mummy;GOLEM;WALKS;WALK=See,ATTACK=!Melee,PAIN=!Pain,DEATH=!Death",
		"Wizard;DISCIPLE;FLIES;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death",
		"Knight;WARRIOR;THROWS AXES;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death"
	};

	static const String HEXEN[] =
	{
		"Ettin;ETTIN;MACE;WALK=See,ATTACK=!Melee,PAIN=!Pain,DEATH=!Death",
		"Centaur;CENTAUR;SHIELD;WALK=See,ATTACK=!Melee,PAIN=!Pain,DEATH=!Death",
		"Demon1;SERPENT;FIRE;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death",
		"Bishop;BISHOP;FLIES;WALK=See,ATTACK=!Missile,PAIN=!Pain,DEATH=!Death"
	};

	// "NAME;pda.open;CARD"
	static const String ACTIONS[] =
	{
		"A PAGE;>enter/inside;Opens a page of this tab.",
		"A TAB;tab:PDA_TabSkills;Opens another tab: SKILLS, with the SKILLS DEMO video.",
		"AN EVENT;event:pda_themes_demo;Reaches the mod's EventHandler.",
		"A MAP;map:;Starts a map, after asking."
	};

	// Also asked by PDAThemes_DemoSkills.
	clearscope static bool On()
	{
		return pda_themes_demo;
	}

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		// "LABEL;ORDER;CONTEXTS;ICON"
		if(request == "pda.tab") return On() ? "DEMO;59;7;graphics/demo/demo.png" : "";

		// `s` is the path, "" at first. Every other request with one is another protocol's.
		if(request.Left(4) != "pda.") return "";

		if(s == "grid")         return Theme(request, i);
		if(s == "panel")        return Monster(request, i);
		if(s == "enter")        return Enter(request, i);
		if(s == "enter/inside") return Inside(request);
		if(s == "live")         return Live(request, i);

		return Contents(request, i);
	}

	override int GetIntUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request != "pda.rows") return 0;

		if(s == "grid")         return THEMES.Size();
		if(s == "panel")        return Monsters();
		if(s == "enter")        return ACTIONS.Size();
		if(s == "enter/inside") return 1;
		if(s == "live")         return PDAThemes_Relics.Pawn() ? 4 : 1;

		return PAGES.Size();
	}

	// The first page: LIST.
	private ui String Contents(String request, int i)
	{
		if(request == "pda.layout") return "LIST";
		if(request == "pda.head")   return "DEMO|PDA_THEMES/DEMO.ZS";

		if(i < 0 || i >= PAGES.Size()) return "";

		Array<String> p;
		PAGES[i].Split(p, ";");

		// A list has no CLASS to draw.
		if(request == "pda.row")  return ";" .. p[1] .. ";" .. p[2];
		if(request == "pda.card") return p[1] .. "|" .. p[3] .. "|pda.open:  >" .. p[0];
		if(request == "pda.open") return ">" .. p[0];

		return "";
	}

	// GRID, of pictures. pda.open acts, and answers with nothing.
	private ui String Theme(String request, int i)
	{
		if(request == "pda.layout") return "GRID";
		if(request == "pda.head")   return "GRID|ENTER PUTS A THEME ON";

		if(i < 0 || i >= THEMES.Size()) return "";

		Array<String> p;
		THEMES[i].Split(p, ";");

		// The PDA's own theme is stored as "" or by its name, BARE-ASS IN HELL.
		let skin = CVar.FindCVar('pda_skin');
		String now = skin ? skin.GetString() : "";
		bool worn = skin && (now ~== p[0] || (p[0] == "" && now ~== "BARE-ASS IN HELL"));

		// With no CLASS the cell draws pda.art.
		if(request == "pda.row")  return ";" .. p[1] .. ";" .. (worn ? "ON" : "");
		if(request == "pda.art")  return p[2];
		if(request == "pda.card") return p[1] .. "|pda.art:  " .. p[2];

		if(request == "pda.open" && skin) skin.SetString(p[0]);

		return "";
	}

	// PANEL, of actors.
	private ui String Monster(String request, int i)
	{
		if(request == "pda.layout") return "PANEL";
		if(request == "pda.head")   return Monsters() .. "|MONSTERS";

		if(i < 0 || i >= Monsters()) return "";

		String row = MonsterAt(i);
		if(request == "pda.row") return row;

		Array<String> p;
		row.Split(p, ";");

		// Through a variable: a literal would be found as the mod loads, or fail it.
		Name cn = p[0];
		class<Actor> c = cn;

		if(request == "pda.card") return p[1] .. "|" .. (c ? GetDefaultByType(c).Health .. " health" : "") .. "|Class " .. p[0];

		return "";
	}

	private ui int Monsters() const
	{
		if(gameinfo.gametype & GAME_Heretic) return HERETIC.Size();
		if(gameinfo.gametype & GAME_Hexen)   return HEXEN.Size();

		return gameinfo.gametype & GAME_DoomChex ? DOOM.Size() : 0;
	}

	private ui String MonsterAt(int i) const
	{
		if(gameinfo.gametype & GAME_Heretic) return HERETIC[i];
		if(gameinfo.gametype & GAME_Hexen)   return HEXEN[i];

		return DOOM[i];
	}

	// LIST: one row for each answer pda.open takes.
	private ui String Enter(String request, int i)
	{
		if(request == "pda.layout") return "LIST";
		if(request == "pda.head")   return "ENTER|WHAT PDA.OPEN ANSWERS";

		if(i < 0 || i >= ACTIONS.Size()) return "";

		Array<String> p;
		ACTIONS[i].Split(p, ";");

		String go = p[1];
		if(go == "map:") go = go .. (LevelInfo.MapExists("MAP01") ? "MAP01" : "E1M1");

		if(request == "pda.row")  return ";" .. p[0] .. ";" .. (go.Left(6) == "event:" ? Sent() : "");
		if(request == "pda.card") return p[0] .. "|" .. p[2] .. "|pda.open:  " .. go;
		if(request == "pda.open") return go;

		return "";
	}

	// Counted in play, by PDAThemes_Handler.
	private ui String Sent() const
	{
		let h = PDAThemes_Handler(StaticEventHandler.Find("PDAThemes_Handler"));
		return h ? "RECEIVED " .. h.demos : "";
	}

	private ui String Inside(String request)
	{
		if(request == "pda.layout") return "LIST";
		if(request == "pda.head")   return "A PAGE";
		if(request == "pda.row")    return ";ENTER/INSIDE;";
		if(request == "pda.card")   return "ENTER/INSIDE|Esc goes back.";

		return "";
	}

	// LIST, read every frame. Out of a level it has another row.
	private ui String Live(String request, int i)
	{
		if(request == "pda.layout") return "LIST";
		if(request == "pda.head")   return "LIVE|READ EVERY FRAME";

		let mo = PDAThemes_Relics.Pawn();
		if(!mo) return request == "pda.row" ? ";NO LEVEL;" : request == "pda.card" ? "NO LEVEL|Its rows come with one." : "";

		String label, value;

		switch(i)
		{
			case 0: label = "HEALTH";  value = "" .. mo.Health; break;
			case 1: label = "KILLS";   value = Level.killed_monsters .. " / " .. Level.total_monsters; break;
			case 2: label = "ITEMS";   value = Level.found_items .. " / " .. Level.total_items; break;
			case 3: label = "SECRETS"; value = Level.found_secrets .. " / " .. Level.total_secrets; break;
			default: return "";
		}

		if(request == "pda.row")  return ";" .. label .. ";" .. value;
		if(request == "pda.card") return label .. "|" .. value;

		return "";
	}
}

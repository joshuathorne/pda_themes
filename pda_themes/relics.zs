// A destination: pda.* (pda DEVELOPING.md, Destinations), in the PANEL layout. RELICS lists the
// game's keys, puzzle items and weapon pieces, whether each is carried, and what it opens here.
class PDAThemes_Relics : Service
{
	const CTX_LEVEL = 2;

	// Specials that take a lock or a puzzle item (VkDoom actionspecials.h).
	const LS_DOOR_LOCKED   =  13;
	const LS_DOOR_ANIMATED =  14;
	const LS_ACS_LOCKED    =  83;
	const LS_ACS_LOCKED2   =  85;
	const LS_PUZZLE        = 129;
	const LS_GENERIC_DOOR  = 202;

	// Whether the map has a use for a relic. Another mod's key opens locks this mod does not know.
	enum ENeed { NEED_NO, NEED_YES, NEED_UNKNOWN }

	// The relics of the game and of the player's class, by class; and what the map wants each for.
	private Array<String> found;
	private Array<int> needed;
	private String seenMap;

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		// Asked each time the device opens.
		if(request == "pda.tab")
		{
			Fill(true);
			return found.Size() > 0 ? "RELICS;57;" .. CTX_LEVEL .. ";graphics/grimoire/relics.png" : "";
		}

		if(request == "pda.layout") return "PANEL";
		if(request == "pda.head")   return Carried() .. " / " .. found.Size() .. "|RELICS CARRIED";

		class<Inventory> c = At(i);
		if(!c) return "";

		if(request == "pda.row")  return c.GetClassName() .. ";" .. Tag(c) .. ";" .. State(c);
		if(request == "pda.card") return Card(c, i);

		// Enter uses a puzzle item, where the player stands.
		if(request == "pda.open" && c is "PuzzleItem" && Has(c)) return "event:pda_themes_use," .. Puzzle(c);

		return "";
	}

	override int GetIntUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request != "pda.rows") return 0;

		Fill();
		return found.Size();
	}

	private ui class<Inventory> At(int i) const
	{
		if(i < 0 || i >= found.Size()) return null;

		Name n = found[i];
		class<Inventory> c = n;

		return c;
	}

	clearscope static PlayerPawn Pawn()
	{
		return playeringame[consoleplayer] ? players[consoleplayer].mo : null;
	}

	private clearscope static bool Has(class<Inventory> c)
	{
		let mo = Pawn();
		if(!mo) return false;

		if(mo.FindInventory(c)) return true;

		// A taken piece becomes a bit in the WeaponHolder for its weapon (weaponpiece.zs).
		if(!(c is "WeaponPiece")) return false;

		class<WeaponPiece> pc = (class<WeaponPiece>)(c);
		let def = GetDefaultByType(pc);

		if(def.WeaponClass && mo.FindInventory(def.WeaponClass)) return true;

		for(let it = mo.Inv; it; it = it.Inv)
		{
			let h = WeaponHolder(it);
			if(h && h.PieceWeapon == def.WeaponClass && (h.PieceMask & (1 << (def.PieceValue - 1)))) return true;
		}

		return false;
	}

	private ui int Carried() const
	{
		int k = 0;
		for(int i = 0; i < found.Size(); i++) if(Has(At(i))) k++;

		return k;
	}

	// A weapon piece has no tag: it takes its weapon's and its number. Before UZDoom 5 Hexen's
	// keys have none, and GetTag answers with the class: KeySteel.
	private clearscope static String Tag(class<Inventory> c)
	{
		String t = GetDefaultByType(c).GetTag();
		String cn = c.GetClassName();

		if(c is "Key" && t == cn && t.Left(3) == "Key") t = t.Mid(3) .. " key";

		class<WeaponPiece> p = (class<WeaponPiece>)(c);

		if(p && GetDefaultByType(p).WeaponClass)
			t = GetDefaultByType(GetDefaultByType(p).WeaponClass).GetTag() .. " " .. GetDefaultByType(p).PieceValue;

		return t.MakeUpper();
	}

	private clearscope static String State(class<Inventory> c) { return Has(c) ? "CARRIED" : "NOT FOUND"; }

	private ui String Card(class<Inventory> c, int i) const
	{
		String card = Tag(c) .. "|" .. State(c);

		if(c is "WeaponPiece")
		{
			let w = GetDefaultByType((class<WeaponPiece>)(c)).WeaponClass;

			if(w) card = card .. "|Part of " .. GetDefaultByType(w).GetTag() .. ".";
			return card;
		}

		if(needed[i] == NEED_NO)       card = card .. "|Nothing on this map needs it.";
		else if(needed[i] == NEED_YES) card = card .. (c is "Key" ? "|A lock on this map needs it." : "|A place on this map needs it.");

		if(c is "PuzzleItem" && Has(c)) card = card .. "|Enter uses it where you stand.";

		return card;
	}

	// Gathering

	private ui void Fill(bool again = false)
	{
		if(!again && found.Size() > 0 && seenMap == Level.MapName) return;

		seenMap = Level.MapName;
		found.Clear();
		needed.Clear();

		Gather("Key");
		Gather("PuzzleItem");
		Gather("WeaponPiece");

		FindNeeds();
	}

	// Every kind of `base` with art in this game: the engine declares every game's classes.
	private ui void Gather(class<Inventory> base)
	{
		for(int i = 0; i < AllActorClasses.Size(); i++)
		{
			class<Inventory> c = (class<Inventory>)(AllActorClasses[i]);

			if(!c || !(c is base) || c == base) continue;
			if(c is "WeaponPiece" && !MyPiece(c)) continue;

			// Chex Quest's cards are Doom's under other classes.
			if(c is "DoomKey" && (c.GetClassName() .. "").Left(4) == "Chex" != !!(gameinfo.gametype & GAME_Chex)) continue;

			if(!Drawn(GetDefaultByType(c).SpawnState)) continue;

			String cn = c.GetClassName();

			// Keys in the order of the locks they open.
			int at = found.Size();
			int lk = LockFor(cn);

			while(lk > 0 && at > 0 && LockFor(found[at - 1]) > lk) at--;

			found.Insert(at, cn);
		}
	}

	private clearscope static bool Drawn(State st)
	{
		if(!st) return false;

		TextureID t = st.GetSpriteTexture(0);
		if(!t.IsValid()) return false;

		// A missing sprite's frame is a valid, empty texture.
		Vector2 sz = TexMan.GetScaledSize(t);

		return sz.x > 1 && sz.y > 1;
	}

	// A piece the player's class can take.
	private clearscope static bool MyPiece(class<Inventory> c)
	{
		let mo = Pawn();
		if(!mo) return false;

		if(c is "FighterWeaponPiece") return mo is "FighterPlayer";
		if(c is "ClericWeaponPiece")  return mo is "ClericPlayer";
		if(c is "MageWeaponPiece")    return mo is "MagePlayer";

		return true;
	}

	// The lock a key opens (LOCKDEFS), 0 for another.
	private clearscope static int LockFor(Name cn)
	{
		switch(cn)
		{
			case 'KeyGreen':   return 1;
			case 'KeyBlue':    return 2;
			case 'KeyYellow':  return 3;

			case 'KeySteel':   return 1;
			case 'KeyCave':    return 2;
			case 'KeyAxe':     return 3;
			case 'KeyFire':    return 4;
			case 'KeyEmerald': return 5;
			case 'KeyDungeon': return 6;
			case 'KeySilver':  return 7;
			case 'KeyRusted':  return 8;
			case 'KeyHorn':    return 9;
			case 'KeySwamp':   return 10;
			case 'KeyCastle':  return 11;

			case 'RedCard':     return 1;
			case 'BlueCard':    return 2;
			case 'YellowCard':  return 3;
			case 'RedSkull':    return 4;
			case 'BlueSkull':   return 5;
			case 'YellowSkull': return 6;
		}

		return 0;
	}

	private clearscope static int LockOn(Line l)
	{
		if(l.locknumber != 0) return l.locknumber;

		switch(l.special)
		{
			case LS_DOOR_LOCKED:
			case LS_DOOR_ANIMATED:	return l.args[3];

			case LS_ACS_LOCKED:
			case LS_ACS_LOCKED2:
			case LS_GENERIC_DOOR:	return l.args[4];
		}

		return 0;
	}

	// Locks 129 to 134 are a colour's, and take either Doom key of it, or Heretic's; 100, 101, 228 and
	// 229 take any key, or all of them (LOCKDEFS).
	private clearscope static bool Opens(int key, int lock)
	{
		if(lock == 100 || lock == 101 || lock == 228 || lock == 229) return true;
		if(lock >= 129 && lock <= 134) return (key - 1) % 3 == (lock - 129) % 3;

		return key == lock;
	}

	// The item's PuzzleItem.Number, -1 for another item.
	private clearscope static int Puzzle(class<Inventory> c)
	{
		class<PuzzleItem> p = (class<PuzzleItem>)(c);

		return p ? GetDefaultByType(p).PuzzleItemNumber : -1;
	}

	private ui void FindNeeds()
	{
		// What the map's lines and things ask for.
		Array<int> locks, puzzles;

		for(int k = 0; k < Level.Lines.Size(); k++)
		{
			let l = Level.Lines[k];
			int lock = LockOn(l);

			if(lock > 0 && locks.Find(lock) == locks.Size()) locks.Push(lock);
			if(l.special == LS_PUZZLE) puzzles.Push(l.args[0]);
		}

		// A puzzle item may go to a thing, such as a statue.
		let it = ThinkerIterator.Create("Actor", Thinker.STAT_DEFAULT);
		Actor a;

		while(a = Actor(it.Next()))
			if(a.special == LS_PUZZLE) puzzles.Push(a.args[0]);

		for(int i = 0; i < found.Size(); i++)
		{
			int key = LockFor(found[i]), puzzle = Puzzle(At(i));
			int need = puzzle < 0 && key <= 0 ? NEED_UNKNOWN : NEED_NO;

			if(puzzle >= 0 && puzzles.Find(puzzle) < puzzles.Size()) need = NEED_YES;

			for(int k = 0; key > 0 && k < locks.Size(); k++)
				if(Opens(key, locks[k])) need = NEED_YES;

			needed.Push(need);
		}
	}
}

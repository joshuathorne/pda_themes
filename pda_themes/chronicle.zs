// A destination with pages inside it: pda.* in the LIST layout, with ">path" to open a chapter
// (pda DEVELOPING.md, Paths). CHRONICLE rereads the story texts of Heretic and Hexen, which are
// the engine's strings and the IWAD's lumps.
class PDAThemes_Chronicle : Service
{
	// "TITLE;SOURCE": a string's key after "$", or a lump.
	static const String HERETIC[] =
	{
		"CITY OF THE DAMNED;$HE1TEXT",
		"HELL'S MAW;$HE2TEXT",
		"THE DOME OF D'SPARIL;$HE3TEXT",
		"THE OSSUARY;$HE4TEXT",
		"THE STAGNANT DEMESNE;$HE5TEXT"
	};

	static const String HEXEN[] =
	{
		"SEVEN PORTALS;CLUS1MSG",
		"SHADOW WOOD;CLUS2MSG",
		"HERESIARCH'S SEMINARY;CLUS3MSG",
		"CASTLE OF GRIEF;CLUS4MSG",
		"NECROPOLIS;WIN1MSG"
	};

	// Letters to a row of the list.
	const ROW_CHARS = 92;

	// The chapters this game has, and the open one's lines.
	private Array<String> titles, sources;
	private Array<String> lines;
	private String open;

	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "pda.tab")
		{
			Fill();
			return titles.Size() > 0 ? "CHRONICLE;58;7;graphics/grimoire/chronicle.png" : "";
		}

		if(request == "pda.layout") return "LIST";

		if(s.Length() == 0) return Contents(request, i);

		Turn(s);

		if(request == "pda.head") return titles[s.ToInt()];
		if(request == "pda.card") return titles[s.ToInt()] .. "|Esc returns to the chapters.";
		if(request == "pda.row")  return ";" .. (i >= 0 && i < lines.Size() ? lines[i] : "");

		return "";
	}

	override int GetIntUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request != "pda.rows") return 0;

		Fill();
		if(s.Length() == 0) return titles.Size();

		Turn(s);
		return lines.Size();
	}

	private ui String Contents(String request, int i)
	{
		Fill();

		if(request == "pda.head") return titles.Size() .. "|CHAPTERS";
		if(i < 0 || i >= titles.Size()) return "";

		if(request == "pda.row")  return ";" .. titles[i] .. ";CHAPTER " .. (i + 1);
		if(request == "pda.card") return titles[i] .. "|Enter opens it.|It tells how the chapter ends.";
		if(request == "pda.open") return ">" .. i;

		return "";
	}

	private ui void Fill()
	{
		if(titles.Size() > 0) return;

		bool htic = gameinfo.gametype & GAME_Heretic;
		if(!htic && !PDAThemes_Grimoire.Hexen()) return;

		int n = htic ? HERETIC.Size() : HEXEN.Size();

		for(int i = 0; i < n; i++)
		{
			String rec = htic ? HERETIC[i] : HEXEN[i];

			Array<String> p;
			rec.Split(p, ";");

			if(Text(p[1]).Length() == 0) continue;

			titles.Push(p[0]);
			sources.Push(p[1]);
		}
	}

	private clearscope static String Text(String src)
	{
		if(src.Left(1) == "$")
		{
			String got = StringTable.Localize(src);

			// An unknown key comes back as itself.
			return got == src.Mid(1) ? "" : got;
		}

		int lump = Wads.FindLump(src);
		return lump >= 0 ? Wads.ReadLump(lump) : "";
	}

	// Reads chapter `s` into rows. ";" and "|" separate a row's fields.
	private ui void Turn(String s)
	{
		Fill();
		if(open == s) return;

		open = s;
		lines.Clear();

		int at = s.ToInt();
		if(at < 0 || at >= sources.Size()) return;

		String body = Text(sources[at]);
		body.Replace("\r", "");
		body.Replace(";", ",");
		body.Replace("|", " ");
		body.Replace("\n", " ");

		// The source breaks its lines for a 320-pixel screen.
		Array<String> words;
		body.Split(words, " ", TOK_SKIPEMPTY);

		String row;

		for(int i = 0; i < words.Size(); i++)
		{
			if(row.Length() + words[i].Length() > ROW_CHARS)
			{
				lines.Push(row);
				row = "";
			}

			row = row .. (row.Length() > 0 ? " " : "") .. words[i];
		}

		if(row.Length() > 0) lines.Push(row);
	}
}

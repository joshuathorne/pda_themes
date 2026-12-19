// SKILLS pages for Gun Bonsai (docs/skills.md), listed while it is loaded. Its Service marks it: a cvar can outlive
// its mod in the ini. The Service is TFLV_GunBonsaiService (gun-bonsai ca.ancilla.bonsai/Service.zs:27), which
// ServiceIterator.Find matches by part of its name (engine zscript/engine/service.zs:147-154). Figures are its cvars,
// read as the page is: CVARINFO bonsai_base_level_cost,
// bonsai_xp_curve, bonsai_level_cost_mul_for_melee/_wimpy, bonsai_damage_to_xp_factor,
// bonsai_upgrade_choices_per_gun_level, bonsai_gun_levels_per_player_level.
class PDAThemes_BonsaiGuide : Service
{
	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "guide.for") return "skills";
		if(!Loaded()) return "";

		if(request == "guide.entries")
			return "GUN BONSAI;gb|LEVELS;gb.lv;gb|UPGRADES;gb.up;gb";

		if(request != "guide.page") return "";

		if(s == "gb")    return Overview();
		if(s == "gb.lv") return Levels();
		if(s == "gb.up") return Upgrades();

		return "";
	}

	private clearscope static bool Loaded()
	{
		let it = ServiceIterator.Find("GunBonsaiService");
		return it.Next() != null;
	}

	// "half", else a percent.
	private clearscope static String Share(double f)
	{
		if(f == 0.5) return "half";
		return String.Format("%d%%", int(f * 100 + 0.5));
	}

	private clearscope static String Keys()
	{
		return "|KEYS;SHOW INFO=bonsai-show-info";
	}

	private clearscope static String Overview()
	{
		return "HEAD;GUN BONSAI"
			.. "|TEXT;Weapons earn XP from the damage they deal to monsters and level up into upgrades."
			.. "|TEXT;Show Info: pick a level's upgrade when one is ready, else list your levels and upgrades."
			.. Keys()
			.. "|LINK;Gun Bonsai Options=GunBonsaiOptions";
	}

	// A sentence whose cvar is undeclared is left out.
	private clearscope static String Levels()
	{
		let rate = CVar.FindCVar('bonsai_damage_to_xp_factor');
		let base = CVar.FindCVar('bonsai_base_level_cost');
		let melee = CVar.FindCVar('bonsai_level_cost_mul_for_melee');
		let weak = CVar.FindCVar('bonsai_level_cost_mul_for_wimpy');
		let every = CVar.FindCVar('bonsai_gun_levels_per_player_level');

		String page = "HEAD;XP";

		if(rate)
		{
			double r = rate.GetFloat();
			page = page .. "|TEXT;The weapon in your hands earns " .. (r == 1.0 ? "1 XP" : String.Format("%.2g XP", r))
				.. " per point of damage to a monster. Overkill gives none.|TEXT;Monsters over 100 health give more:"
				.. " a Baron 2x, a Cyberdemon 2.6x.";
		}

		if(base) page = page .. "|TEXT;" .. Cost(base.GetInt());

		double m = melee ? melee.GetFloat() : 1.0;
		double w = weak ? weak.GetFloat() : 1.0;

		if(m == w && m != 1.0)
			page = page .. "|TEXT;Melee and weak weapons cost " .. Share(m) .. ". Weak: the pistol, and weapons that use no ammo.";
		else
		{
			if(m != 1.0) page = page .. "|TEXT;Melee weapons cost " .. Share(m) .. ".";
			if(w != 1.0) page = page .. "|TEXT;Weak weapons cost " .. Share(w) .. ". Weak: the pistol, and weapons that use no ammo.";
		}

		page = page .. "|HEAD;LEVEL UP|TEXT;" .. Pick();

		if(every && every.GetInt() > 0)
			page = page .. "|TEXT;Every " .. every.GetInt() .. " weapon levels, across all weapons: a player upgrade,"
				.. " which works with every weapon. Show Info picks it too.";

		return page .. Keys();
	}

	// Level 1's cost and how later levels grow (WeaponInfo GetXPForLevel: constant, linear, quadratic, cubic,
	// exponential).
	private clearscope static String Cost(int base)
	{
		String first = "Level 1: " .. base .. " XP.";
		let curve = CVar.FindCVar('bonsai_xp_curve');
		if(!curve) return first;

		switch(curve.GetInt())
		{
			case 0: return first .. " Every level costs the same.";
			case 1: return first .. " Each level costs " .. base .. " more than the last.";
			case 2: return first .. " Level N costs N squared times that.";
			case 3: return first .. " Level N costs N cubed times that.";
			case 4: return first .. " Each level costs twice the last.";
		}

		return first;
	}

	// bonsai_upgrade_choices_per_gun_level: -1 every upgrade the weapon can take, 0 none, 1 picked for you.
	private clearscope static String Pick()
	{
		String open = "A full bar flashes the Gun Bonsai HUD. Show Info: pick ";
		String back = ". Back: skip the level.";
		let c = CVar.FindCVar('bonsai_upgrade_choices_per_gun_level');
		if(!c) return open .. "its upgrade" .. back;

		int choices = c.GetInt();
		if(choices == 0) return "A full bar raises the level. It gives no upgrade.";
		if(choices == 1) return "A full bar raises the level and picks its upgrade for you.";

		return open .. (choices < 0 ? "any upgrade the weapon can take" : "1 of " .. choices .. " upgrades") .. back;
	}

	private clearscope static String Upgrades()
	{
		return "HEAD;UPGRADES"
			.. "|TEXT;Weapon: damage, fire rate, explosions, homing, piercing. Some need a melee, hitscan or"
			.. " projectile weapon."
			.. "|TEXT;Elements: fire, poison, acid, lightning. Each has a basic, an intermediate and two mastery"
			.. " upgrades. A weapon holds two elements."
			.. "|TEXT;Player: armor, health, ammo and defense bonuses for every weapon."
			.. "|HEAD;STATUS"
			.. "|TEXT;Show Info lists your upgrades. Enter turns one off or on. Left and Right lower or raise its"
			.. " level."
			.. Keys();
	}
}

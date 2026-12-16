// LAYOUT answers (docs/layout.md) for public mods that answer none themselves: their HUD elements by their own cvars
// and option menus, their picture settings (Project Brutality's visor, Universal Visor Mk III), their settings felt in
// play, each while its mod is loaded, and Project Brutality's helmet intro, which holds the level.
class PDAThemes_Layout : Service
{
	override String GetStringUI(String request, String s, int i, double d, Object o, Name n)
	{
		if(request == "layout.hud")     return Elements();
		if(request == "layout.picture") return Pictures();
		if(request == "layout.play")    return Plays();
		if(request == "layout.ready")   return Held();
		return "";
	}

	const RESUMES = "Applies once play resumes.";
	const CRACKED = "Shows once the visor cracks.";

	// Settings for PICTURE's Mods page, "CVAR" or "CVAR;HELP" joined by "|".
	private ui String Pictures()
	{
		String all = "";

		// Project Brutality's helmet visor: its corners, its glass and the glass's cracks, from its HUD options.
		// It reads the glass's transparency and the central part once play resumes, and draws cracks only on a
		// cracked visor (the LAYOUT check, 2026-12-15).
		all = Add(all, "pb_showhudvisor", "pb_showhudvisor|pb_showhudvisorglass|pb_hudalpha;" .. RESUMES
			.. "|pb_showglasscracks;" .. CRACKED .. "|pb_glasscracksalpha;" .. CRACKED .. "|pb_visormiddlepartbottom;"
			.. RESUMES);

		// Universal Visor Mk III: whether it draws, its parts, their transparency, and how far each part stands in
		// from the screen's edges and how wide (its Main Toggles, Colors and Transparency, and Position, Scale menus).
		all = Add(all, "uvisor_mod_enabled", "uvisor_mod_enabled|uvisor_show_pieces|uvisor_show_glow|uvisor_show_glass|"
			.. "uvisor_show_tactical_overlay|uvisor_show_tactical_marks|uvisor_show_armor_grid|uvisor_show_glass_cracks|"
			.. "uvisor_alpha_parts|uvisor_alpha_glow|uvisor_alpha_glass|uvisor_alpha_cracks|uvisor_alpha_armor_grid|"
			.. "uvisor_offset_top|uvisor_offset_bottom|uvisor_offset_corners_x|uvisor_offset_corners_y|"
			.. "uvisor_offset_sides_glass|uvisor_width_scale_bottom|uvisor_width_scale_corners");

		return all;
	}

	// "NAME;X;Y;SIZE;MENU;WHEN;GROUP" records joined by "|".
	private ui String Elements()
	{
		String all = "";

		// Ultimate Classic Minimap: pixels from the screen's top left. Its menu hangs under the controls menu,
		// so it names its own group.
		all = Add(all, "ucm_xoffset", "Minimap;ucm_xoffset;ucm_yoffset;ucm_mapsize;UCMOptions;;Minimap");

		// Project Brutality: the HUD's margins inset its edge pieces from the screen's sides and its top and bottom
		// (PB_Hud.zs SetSway), the vertical one raising the bottom pieces; the engine's HUD scale sizes it.
		all = Add(all, "pb_hudxmargin", PBHud());

		// Gearbox draws the view gb_view_type names while its weapon menu is open. The wheel moves sideways only:
		// one unit of gb_wheel_position moves its center by half the screen's width less half its height (Gearbox's
		// gb_Screen.getWheelCenter).
		all = Add(all, "gb_blocks_position_x", "Weapon Blocks;gb_blocks_position_x;gb_blocks_position_y;gb_scale;"
			.. "gb_BlocksOptions;while the weapon menu is open in play, in its Blocks view");
		all = Add(all, "gb_wheel_position", String.Format("Weapon Wheel;gb_wheel_position,%.3f;;gb_wheel_scale;"
			.. "gb_WheelOptions;while the weapon menu is open in play, in its Wheel view", WheelSpan()));
		all = Add(all, "gb_text_position_x", "Weapon List;gb_text_position_x;gb_text_position_y;gb_text_scale;"
			.. "gb_TextOptions;while the weapon menu is open in play, in its Plain text view");

		// Glory Kills redraws its HUD from an ACS loop, which a menu pauses.
		all = Add(all, "sv_fuelhud_x", "Glory HUD;sv_fuelhud_x;sv_fuelhud_y;;GloryKills;in its new place once play resumes");

		// Target Spy 2: the target's name and health, centered across the screen and placed down it by a preset and
		// an offset (TargetSpy).
		all = Add(all, "m8f_ts_y_offset", TargetSpy());

		// Bullet Time X: its adrenaline counter, in percent of the screen.
		all = Add(all, "bt_counter_horizontal_offset", "Adrenaline Counter;bt_counter_horizontal_offset;"
			.. "bt_counter_vertical_offset;bt_counter_scale;BtHudDisplay;");

		// War Trophies: its lite HUD.
		all = Add(all, "wt_lite_offset_x", "Trophy HUD;wt_lite_offset_x;wt_lite_offset_y;wt_lite_scale;WT_LiteHudMenu;");

		// Doom 4: Zion: an ACS HUD, so it moves once play resumes. HUD_XOffset insets both panels from the screen's
		// sides and HUD_YOffset raises them, about 1.4 px a unit at 2560x1421.
		if(Loaded('Dumb4Player'))
			all = Add(all, "HUD_XOffset", "Zion HUD;HUD_XOffset,1830;-HUD_YOffset,990;HUD_ScaleAmount;Preferences;"
				.. "in its new place once play resumes;Zion");

		// Simple HUD Add-ons: each piece stands at a preset, and moves only under Custom (SimpleHud). CrosshairHP and
		// the keys count screen pixels under their own Custom presets.
		all = Add(all, "ai_x", SimpleHud("Ammo Info", "ai", "AI_Options"));
		all = Add(all, "li_x", SimpleHud("Level Info", "li", "LI_Options"));
		all = Add(all, "pi_x", SimpleHud("Player Info", "pi", "PI_Options"));
		all = Add(all, "chp_x", "Crosshair Health;chp_x;chp_y;;CHP_Options;" .. Preset("chp_position", "Position Preset")
			.. ";Simple HUD Add-ons");
		all = Add(all, "pi_xkey", "Keys;pi_xkey;pi_ykey;pi_keysize;PI_Options;"
			.. Preset("pi_keyposition", "Keys Position Preset") .. ";Simple HUD Add-ons");

		return all;
	}

	// A Simple HUD Add-ons piece under Custom: its X and Y count cells of about 7.2 screen pixels a UI scale step,
	// in from the sides its alignment names (measured at UI scales 1 and 2: 7.5 and 7.0 across and down at 1,
	// E:/tmp/layout/pbf_shud*; its ACS ships compiled).
	private ui static String SimpleHud(String name, String pre, String menu)
	{
		double w = Screen.GetWidth(), h = Screen.GetHeight();
		double unit = 7.2 * UiScale();
		let ax = CVar.FindCVar(pre .. "_alignx");
		let ay = CVar.FindCVar(pre .. "_aligny");

		return String.Format("%s;%s%s_x,%.1f;%s%s_y,%.1f;;%s;%s;Simple HUD Add-ons", name, ax && ax.GetBool() ? "-" : "",
			pre, w / unit, ay && ay.GetBool() ? "-" : "", pre, h / unit, menu, Preset(pre .. "_position", "Position Preset"));
	}

	// WHEN for a Simple HUD Add-ons piece: its sliders move it only under its Custom preset (0), the row `label`.
	private ui static String Preset(String cv, String label)
	{
		let c = CVar.FindCVar(cv);
		return c && c.GetInt() != 0 ? "at its preset; set " .. label .. " to Custom to move it" : "";
	}

	// The engine's UI scale: uiscale, else the most whole steps of 640x400 the screen holds (v_draw.cpp GetUIScale).
	private ui static int UiScale()
	{
		let c = CVar.FindCVar("uiscale");
		int s = c ? c.GetInt() : 0;
		int w = Screen.GetWidth(), h = Screen.GetHeight();

		if(s <= 0) s = max(1, min(h / 400, w / 640));

		return max(1, min(s, max(h / 200, w / 320)));
	}

	// Target Spy 2's record: its info stands at m8f_ts_y + m8f_ts_y_offset of the screen's height (ts_event_handler.zs
	// getDefaultRelativeXY), so the offset moves it a whole screen per unit, and a drag reaches from the screen's top
	// to near its foot whatever the preset.
	private ui static String TargetSpy()
	{
		let y = CVar.FindCVar("m8f_ts_y");
		if(!y) return "";

		double at = y.GetFloat();

		return String.Format("Target Spy;;m8f_ts_y_offset,1,%.3f:%.3f;m8f_ts_text_scale;ts_VisualOptions;"
			.. "while you aim at a monster", -at, 0.95 - at);
	}

	// The units of gb_wheel_position across the screen; 0 for the slider's range where the wheel cannot move.
	private ui static double WheelSpan()
	{
		double w = Screen.GetWidth(), h = Screen.GetHeight();
		double unit = (w - h) * 0.5;

		return unit >= 1 ? w / unit : 0;
	}

	// "SETTING;LABEL;MIN,MAX;STEP" records: the range and step are the slider rows'; a label names a setting apart
	// from rows its menu shares.
	private ui String Plays()
	{
		String all = "";

		// Glory Kills: how long a staggered monster waits for its kill, and how far its drops are collected from.
		all = Add(all, "be_StaggerLenght", "be_StaggerLenght;Glory Kill Stun Duration;;");
		all = Add(all, "sv_bonusrange", "sv_bonusrange;;;");
		all = Add(all, "sv_ammorange", "sv_ammorange;;;");

		// Bullet Time X: the world's and the player's multipliers, its length and its music.
		all = Add(all, "bt_multiplier", "bt_multiplier;Bullet Time World Multiplier;;");
		all = Add(all, "bt_player_movement_multiplier", "bt_player_movement_multiplier;Bullet Time Movement Multiplier;;");
		all = Add(all, "bt_player_weapon_speed_multiplier", "bt_player_weapon_speed_multiplier;Bullet Time Weapons Multiplier;;");
		all = Add(all, "bt_adrenaline_duration", "bt_adrenaline_duration;;;");
		all = Add(all, "bt_music_volume", "bt_music_volume;;;");

		// D4D: how long a staggered demon waits for its glory kill, and the footsteps.
		all = Add(all, "D4D_StaggerLenght", "D4D_StaggerLenght;Glory Kill Stagger Duration;;");
		all = Add(all, "fs_volume_mul", "fs_volume_mul;;;");
		all = Add(all, "fs_delay_mul", "fs_delay_mul;;;");

		return all;
	}

	// `rec` after `all` when the mod that declares `key` is loaded. A cvar left in the ini by a mod no longer
	// loaded reads as a string, so only a numeric one counts.
	private ui static String Add(String all, String key, String rec)
	{
		let c = CVar.FindCVar(key);
		if(!c || c.GetRealType() == CVar.CVAR_String) return all;

		return all.Length() > 0 ? all .. "|" .. rec : rec;
	}

	// PB HUD's record. PB draws its HUD at the status bar's scale (PB_Hud.zs BeginHUD), so GetHUDScale gives the
	// pixels in a margin unit under either HUD scaling. A margin may run past PB's menu (-9 to 50) to half the screen,
	// so a wide or tall screen can hold the HUD in its middle. The size is the scale setting the engine's own menu
	// offers for the HUD scaling in use.
	private ui static String PBHud()
	{
		let old = CVar.FindCVar("hud_oldscale");
		String size = old && old.GetBool() ? "hud_scale" : "hud_scalefactor";
		Vector2 unit = (0, 0);
		if(StatusBar) unit = StatusBar.GetHUDScale();
		if(unit.X <= 0 || unit.Y <= 0) return "PB HUD;pb_hudxmargin;-pb_hudymargin;" .. size .. ";PB_HUDOptions;";

		double w = Screen.GetWidth(), h = Screen.GetHeight();

		return String.Format("PB HUD;pb_hudxmargin,%.1f,-9:%d;-pb_hudymargin,%.1f,-9:%d;%s;PB_HUDOptions;",
			w / unit.X, int(w * 0.5 / unit.X), h / unit.Y, int(h * 0.5 / unit.Y), size);
	}

	// True while the class `n` names is loaded; the name goes through a variable, so this module loads without it.
	private ui static bool Loaded(Name n)
	{
		class<Actor> c = n;
		return c != null;
	}

	// Project Brutality's helmet intro holds the player and the HUD until it ends, while the pawn carries the token
	// the intro gives. The class goes through a variable, so this module loads without Project Brutality.
	private ui String Held()
	{
		let mo = players[consoleplayer].mo;
		if(!mo) return "";

		Name token = 'DoingHelmetAnim';
		class<Inventory> c = token;

		return c && mo.FindInventory(c) ? "the helmet intro is playing" : "";
	}
}

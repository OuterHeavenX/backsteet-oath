class_name SlotMenu
extends Menu
## Save slot picker. Modes: "new" (start game), "load", "save" (in-game, safe rooms), "manage" (export/import/delete).
## Every overwrite or delete asks for confirmation.

var mode := "load"
var info: Label

func build() -> void:
	var titles := {"new": "NEW GAME", "load": "LOAD GAME", "save": "SAVE GAME", "manage": "MANAGE SAVES", "ngplus": "NEW GAME+"}
	var subs := {"new": "Choose a slot", "ngplus": "Choose a finished save"}
	var vs := get_viewport_rect().size
	var v := make_frame(titles.get(mode, "SAVES"), Vector2(clampf(vs.x - 24.0, 420.0, 560.0), 0))
	if subs.has(mode):
		head_extra.add_child(SheetKit.caps(subs[mode], 8.0, UIKit.DIM))
	var first: Control = null
	for slot in range(1, SaveService.SLOTS + 1):
		var si := SaveService.slot_info(slot)
		var b := _slot_card(slot, si)
		if mode == "load" and si.is_empty():
			b.disabled = true
		if mode == "ngplus":
			b.disabled = si.is_empty() or not bool(si.get("complete", false))
		if first == null and not b.disabled:
			first = b
		if mode == "manage" and not si.is_empty():
			var row := UIKit.hbox(5)
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(b)
			row.add_child(SheetKit.button("Export", func(): _export(slot), 76))
			row.add_child(SheetKit.button("Delete", func(): _delete(slot), 76, UIKit.DANGER))
			v.add_child(row)
		else:
			v.add_child(b)
	if mode == "manage":
		v.add_child(UIKit.spacer(2))
		v.add_child(SheetKit.section("Import a backup file"))
		var imp := UIKit.hbox(5)
		for slot in range(1, SaveService.SLOTS + 1):
			var ib := SheetKit.button("Import to %d" % slot, func(): _import(slot), 100)
			ib.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			imp.add_child(ib)
		v.add_child(imp)
		var note := "Browser saves live in this browser's storage (cleared by private mode or clearing site data). Export a backup file to be safe." if OS.has_feature("web") else "Saves are stored in: " + ProjectSettings.globalize_path("user://")
		v.add_child(SheetKit.wrap(note, 9.0, UIKit.DIM))
	info = SheetKit.wrap("Saves that reached the ending can start New Game+." if mode == "ngplus" else "", 10.0, UIKit.MUSTARD)
	info.visible = mode == "manage" or info.text != ""
	v.add_child(info)
	first_focus = first
	if not SaveService.import_finished.is_connected(_on_import):
		SaveService.import_finished.connect(_on_import)

## One slot: a big number, where and when it was saved, and chips for New Game+, a finished story or a
## recovered backup. `text` keeps the old one-line summary.
func _slot_card(slot: int, si: Dictionary) -> SheetKit.Card:
	var text := "Slot %d   -   empty" % slot
	if not si.is_empty():
		text = "Slot %d   Lv %d   %s   %s   %s%s" % [slot, int(si.level), Content.room(si.room).get("name", si.room), UIKit.fmt_time(float(si.playtime)), Time.get_datetime_string_from_unix_time(int(si.timestamp)).replace("T", " ").substr(0, 16), "  (recovered backup)" if si.recovered else ""]
		if int(si.get("ng_cycle", 0)) > 0:
			text += "   NG+%d" % int(si.ng_cycle)
	var c := SheetKit.card(text, func(): _pick(slot))
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var num := PanelContainer.new()
	var ns := SheetKit.flat(Color(1, 1, 1, 0.05) if si.is_empty() else Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.16), 4.0)
	ns.skew = Vector2(0.2, 0)
	ns.content_margin_left = 9; ns.content_margin_right = 9; ns.content_margin_top = 1; ns.content_margin_bottom = 1
	num.add_theme_stylebox_override("panel", ns)
	num.mouse_filter = Control.MOUSE_FILTER_IGNORE
	num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var nl := SheetKit.label(str(slot), 16.0, UIKit.DIM if si.is_empty() else UIKit.MUSTARD, UIKit.font_big)
	nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	num.add_child(nl)
	c.box.add_child(num)
	var v := UIKit.vbox(0)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.box.add_child(v)
	if si.is_empty():
		v.add_child(SheetKit.line("Empty slot", 10.5, UIKit.DIM, UIKit.font_bold))
		v.add_child(SheetKit.line("Start a new story here" if mode == "new" else "Nothing saved yet", 8.5, UIKit.DIM))
	else:
		v.add_child(SheetKit.line(str(Content.room(si.room).get("name", si.room)), 10.5, UIKit.CREAM, UIKit.font_bold))
		var when := Time.get_datetime_string_from_unix_time(int(si.timestamp)).replace("T", "  ").substr(0, 17)
		v.add_child(SheetKit.line("%s  ·  %s  ·  %s" % [Content.district_name(str(Content.room(si.room).get("district", ""))), UIKit.fmt_time(float(si.playtime)), when], 8.5, UIKit.DIM))
		var chips := UIKit.hbox(4)
		chips.mouse_filter = Control.MOUSE_FILTER_IGNORE
		chips.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		chips.add_child(SheetKit.chip("LV %d" % int(si.level) + ("+%d" % int(si.stripes) if int(si.get("stripes", 0)) > 0 else ""), Color(UIKit.XPC.r, UIKit.XPC.g, UIKit.XPC.b, 0.16), UIKit.XPC, 9.5))
		if int(si.get("ng_cycle", 0)) > 0:
			chips.add_child(SheetKit.chip("NG+%d" % int(si.ng_cycle), UIKit.DANGER, Color.WHITE, 9.0))
		if int(si.get("lamps", 0)) > 0:
			chips.add_child(SheetKit.chip("%d LAMPS" % int(si.lamps) if int(si.lamps) != 1 else "1 LAMP", Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.16), UIKit.MUSTARD, 9.0))
		if bool(si.get("complete", false)):
			chips.add_child(SheetKit.chip("FINISHED", Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.16), UIKit.CASHC, 9.0))
		if si.recovered:
			chips.add_child(SheetKit.chip("BACKUP", Color(1, 1, 1, 0.08), UIKit.DIM, 9.0))
		if mode == "save" and slot == SaveService.current_slot:
			chips.add_child(SheetKit.chip("THIS GAME", Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.16), UIKit.MUSTARD, 9.0))
		c.box.add_child(chips)
	c.fit()
	return c

func _pick(slot: int) -> void:
	var has := SaveService.has_save(slot)
	match mode:
		"new":
			if has:
				var yes: bool = await ConfirmMenu.ask(host, "Slot %d already has a save. Overwrite it with a new game? This cannot be undone." % slot)
				if not yes:
					return
			SaveService.current_slot = slot
			host.start_new_game(slot)
		"load":
			if not has:
				return
			if SaveService.load_game(slot):
				host.start_loaded_game()
			else:
				_say(SaveService.last_error)
		"save":
			if has and slot != SaveService.current_slot:
				var yes2: bool = await ConfirmMenu.ask(host, "Overwrite the save in slot %d?" % slot)
				if not yes2:
					return
			if SaveService.save_game(slot):
				Audio.sfx("save")
				_say("Saved to slot %d." % slot)
				await get_tree().create_timer(0.3).timeout
				rebuild()
			else:
				_say("Save failed: " + SaveService.last_error)
		"manage":
			_say("Choose Export or Delete below a slot.")
		"ngplus":
			if not has:
				return
			var kept := "gear, bag and cash" if int(SaveService.slot_info(slot).get("lamps", 0)) == 0 else "gear, bag, cash, lamps, tickets and hats"
			var ok: bool = await ConfirmMenu.ask(host, "Start New Game+ in slot %d? You keep your level, stats, techniques, %s. The story restarts with tougher crews, and this slot's finished save is replaced (the previous save stays as the slot's backup)." % [slot, kept])
			if not ok:
				return
			if SaveService.load_game(slot):
				host.start_new_game_plus(slot)
			else:
				_say(SaveService.last_error)

func _say(t: String) -> void:
	info.text = t
	info.visible = true

func _export(slot: int) -> void:
	var r := SaveService.export_slot(slot)
	_say(("Exported: " + r) if r != "" else "Export failed.")

func _delete(slot: int) -> void:
	var yes: bool = await ConfirmMenu.ask(host, "Delete slot %d permanently?" % slot)
	if yes:
		SaveService.delete_slot(slot)
		rebuild()

func _import(slot: int) -> void:
	if SaveService.has_save(slot):
		var yes: bool = await ConfirmMenu.ask(host, "Importing replaces slot %d (a backup copy is kept). Continue?" % slot)
		if not yes:
			return
	_say(SaveService.begin_import(slot))

func _on_import(ok: bool, msg: String) -> void:
	if not is_instance_valid(self) or not is_inside_tree():
		return
	_say(msg)
	if ok:
		await get_tree().create_timer(0.5).timeout
		rebuild()

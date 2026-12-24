class_name PauseMenu
extends Menu
## Pause sheet: Resume, the other menus as a two-column grid of cards (short enough that it never scrolls on a
## phone), Quit at the bottom. The card on the right says where you are and what you are doing.
## While a call, a bout or a ride runs, saving has to wait for its end; a red card gives it up.

func build() -> void:
	var v := make_sheet("PAUSED", 0.4, 640.0, 420.0)
	var resume := SheetKit.action("Resume", close, "Back to the street", UIKit.MUSTARD)
	v.add_child(resume)
	var g := SheetKit.grid(2, 5)
	v.add_child(g)
	g.add_child(SheetKit.action("Status & Bag", func(): host.push_menu(StatusMenu.new()), "Stats, moves, food, weapons"))
	g.add_child(SheetKit.action("Journal", func(): host.push_menu(JournalMenu.new()), "Objective, side jobs, notes"))
	g.add_child(SheetKit.action("Map", func(): host.push_menu(MapMenu.new()), "Bellwether and where you are"))
	var job: AfterPart = After.job
	var safe: bool = Content.room(GameState.room).get("safe", false)
	var later: bool = job != null or Story.ladder_active or Story.sparring        # (Benny holds onto his bat until the bout is over)
	var save_btn := SheetKit.action("Save Game" if safe or later else "Save Game (safe rooms only)", _save, "After this one" if later else ("Pick a slot" if safe else "Diner, noodle bar, canteen..."))
	save_btn.disabled = not safe or later
	g.add_child(save_btn)
	g.add_child(SheetKit.action("Settings", func(): host.push_menu(SettingsMenu.new()), "Sound, difficulty, screen, touch"))
	g.add_child(SheetKit.action("Help & tips", func(): host.push_menu(HelpMenu.new()), "Controls and fighting tips"))
	for card in After.pause_cards():       # the hundred lamps, the call board: whatever is open by now
		var b := SheetKit.action(str(card.text), card["do"], str(card.get("sub", "")))
		b.disabled = bool(card.get("off", false))
		g.add_child(b)
	for c in g.get_children():
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# One press from pause while a tip is waiting: the explicit way to skip it.
	var tut = host.get("tutor") if host else null
	if tut != null and tut.enabled() and tut.any_armed():
		v.add_child(SheetKit.action("Skip this tip" if tut.shown != "" else "Skip waiting tips", func():
			if tut.shown != "":
				tut.skip_current()
			else:
				tut.skip_all()
			close(), "The tip on screen goes away for good" if tut.shown != "" else "Tips waiting for a fight are dropped"))
	if job != null and job.quit_word() != "":
		v.add_child(SheetKit.action(job.quit_word(), _give_up.bind(job), job.quit_note(), UIKit.DANGER))
	v.add_child(SheetKit.action("Quit to Title", _quit, "Keeps progress up to the last room you entered", UIKit.DANGER))
	first_focus = resume
	# where you are
	var room: Dictionary = Content.room(GameState.room)
	var st: Dictionary = GameState.stats
	var legend := [
		SheetKit.Detail.legend_row("District", Content.district_name(room.get("district", "")), UIKit.MUSTARD),
		SheetKit.Detail.legend_row("Level", str(GameState.level), UIKit.XPC),
		SheetKit.Detail.legend_row("Cash", "$%d" % GameState.cash, UIKit.CASHC),
		SheetKit.Detail.legend_row("Playtime", UIKit.fmt_time(float(st.get("playtime", 0.0))), UIKit.DIM),
	]
	side.show_item(str(room.get("name", "")).to_upper(), UIKit.MUSTARD, "", Story.objective_text(), legend,
		"Progress autosaves when you enter a room. In safe hubs (the diner, noodle bar, canteen, arcade and bait shop) you can also save by hand.")

func _save() -> void:
	var m := SlotMenu.new()
	m.mode = "save"
	host.push_menu(m)

## Hangs up, leaves the ring, gets off the train: the part says what that means.
func _give_up(job: AfterPart) -> void:
	if not await ConfirmMenu.ask(host, job.quit_ask()):
		return
	host.close_all_menus()
	if After.job == job:
		job.give_up()

func _quit() -> void:
	var yes: bool = await ConfirmMenu.ask(host, "Quit to the title screen? Progress since your last autosave (last room entered) will be kept; anything after it is lost.")
	if yes:
		host.quit_to_title()

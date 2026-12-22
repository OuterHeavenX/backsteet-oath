class_name RunSummaryMenu
extends Menu
## End-of-game card shown after the ending, before the credits: how the run went. Whoever has switched on the FPS counter or
## the playtest notes also reads how the game ran on this device, to screenshot and send back as a playtest report.

func _init() -> void:
	super._init()
	back_allowed = false

func build() -> void:
	var c := make_frame("THE OATH IS KEPT", Vector2(500, 0))
	var report := Settings.show_fps or Settings.playtest_log
	c.add_child(SheetKit.wrap("Run summary: take a screenshot of this card to share your playtest." if report else "Everything Nico Vale delivered, in numbers.", 9.5, UIKit.DIM))
	var st: Dictionary = GameState.stats
	var quests_done := 0
	for qid in GameState.quests:
		if str(GameState.quests[qid].get("state", "")) == "done":
			quests_done += 1
	var run := [
		["Play time", UIKit.fmt_time(float(st.get("playtime", 0.0)))],
		["Difficulty", Settings.difficulty.capitalize() + ("  NG+%d" % GameState.ng_cycle if GameState.ng_cycle > 0 else "")],
		["Level", str(GameState.level)],
		["Enemies defeated", str(int(st.get("defeated", 0)))],
		["Knockouts", str(int(st.get("deaths", 0)))],
		["Meals eaten", str(int(st.get("food_eaten", 0)))],
		["Cash earned", "$%d" % int(st.get("cash_earned", 0))],
		["Side jobs", "%d / %d" % [quests_done, Content.quests.size()]],
	]
	var slow := 100.0 * float(PerfStats.slow_33) / float(maxi(PerfStats.frames, 1))
	var vs := get_viewport().get_visible_rect().size
	var win := DisplayServer.window_get_size()
	var perf := [
		["Average FPS", "%d" % int(round(PerfStats.avg_fps()))],
		["Frames under 30 FPS", "%.1f%%" % slow],
		["Slowest frame", "%d ms" % int(round(PerfStats.worst_ms))],
		["Effects", Settings.effects.capitalize()],
		["Window", "%dx%d" % [win.x, win.y]],
		["View", "%dx%d" % [int(vs.x), int(vs.y)]],
		["Version", SaveService.GAME_VERSION],
	]
	c.add_child(_tiles("The run", run, UIKit.MUSTARD))
	if report:
		c.add_child(_tiles("Performance", perf, UIKit.XPC))
		c.add_child(SheetKit.wrap(PerfStats.device_line(), 8.5, UIKit.DIM))
	var row := UIKit.hbox(6)
	row.alignment = BoxContainer.ALIGNMENT_END
	if Settings.playtest_log and not Playtest.lines().is_empty():
		row.add_child(SheetKit.button("Playtest notes", func(): host.push_menu(PlaytestMenu.new()), 140))
	var b := SheetKit.button("Roll credits", close, 150, UIKit.MUSTARD)
	row.add_child(b)
	c.add_child(row)
	first_focus = b

## A titled block of number tiles, four to a row.
func _tiles(title: String, rows: Array, col: Color) -> VBoxContainer:
	var v := UIKit.vbox(4)
	v.add_child(SheetKit.section(title, "", col))
	var g := SheetKit.grid(4, 5)
	for r in rows:
		g.add_child(SheetKit.tile(str(r[0]), str(r[1]), UIKit.CREAM, 12.0))
	v.add_child(g)
	return v

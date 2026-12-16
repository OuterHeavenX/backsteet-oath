class_name PlaytestMenu
extends Menu
## What the opt-in playtest log has recorded so far (local to this save). For facilitators.

func build() -> void:
	var v := make_sheet("PLAYTEST NOTES", 0.0, 560.0, 400.0)
	v.add_child(SheetKit.wrap("Recorded on this device only, while Settings > Playtest log is on. Times are play time.", 9.5, UIKit.DIM))
	v.add_child(SheetKit.section("Notes"))
	var box := UIKit.vbox(3)
	var ls := Playtest.lines()
	if ls.is_empty():
		box.add_child(SheetKit.wrap("Nothing recorded yet.", 10.0, UIKit.CREAM))
	for l in ls:
		box.add_child(SheetKit.wrap(str(l), 10.0, UIKit.CREAM))
	v.add_child(SheetKit.panel_box(box))
	v.add_child(SheetKit.section("This run"))
	var tiles := UIKit.hbox(6)
	tiles.add_child(SheetKit.tile("Play time", UIKit.fmt_time(float(GameState.stats.get("playtime", 0.0)))))
	tiles.add_child(SheetKit.tile("Level", str(GameState.level)))
	tiles.add_child(SheetKit.tile("Knockouts", str(int(GameState.stats.get("deaths", 0)))))
	tiles.add_child(SheetKit.tile("Meals", str(int(GameState.stats.get("food_eaten", 0)))))
	tiles.add_child(SheetKit.tile("FPS avg", str(int(round(PerfStats.avg_fps())))))
	v.add_child(tiles)
	v.add_child(SheetKit.wrap(PerfStats.device_line(), 8.5, UIKit.DIM))
	var b := SheetKit.button("Back", close, 120)
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	v.add_child(b)
	first_focus = b

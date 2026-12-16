class_name HelpMenu
extends Menu
## Controls, the fighting tips reference and (when the opt-in log is on) the playtest notes, behind one pause
## entry so the pause menu stays short enough for Large text on a 360-line screen.

func build() -> void:
	var c := make_frame("HELP & TIPS", Vector2(300, 0))
	var btns: Array = []
	btns.append(SheetKit.action("Controls", func(): host.push_menu(ControlsMenu.new()), "Your keys and buttons; rebind them"))
	btns.append(SheetKit.action("Fighting tips", func(): host.push_menu(TipsMenu.new()), "Everything the opening teaches"))
	if Settings.playtest_log:
		btns.append(SheetKit.action("Playtest notes", func(): host.push_menu(PlaytestMenu.new()), "What the playtest log recorded"))
	for b in btns:
		b.set_min_width(280)
		c.add_child(b)
	first_focus = btns[0]

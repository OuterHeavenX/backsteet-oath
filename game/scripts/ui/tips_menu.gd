class_name TipsMenu
extends Menu
## Reference page for everything the opening teaches, plus the inputs of techniques already learned.
## Always available from the pause menu, shown with the current device's bindings.

func build() -> void:
	var v := make_sheet("FIGHTING TIPS", 0.0, 640.0, 470.0)
	var tut = host.get("tutor") if host else null
	var lines: Array = tut.reference_lines() if tut != null else []
	var hints := SheetKit.toggle("Tips while playing", "On", "Off", Settings.show_hints, func(on: bool):
		Settings.show_hints = on
		Settings.save_settings())
	v.add_child(hints)
	if tut != null and tut.any_armed():
		v.add_child(SheetKit.action("Skip waiting tips", func():
			tut.skip_all()
			rebuild(), "Tips waiting for a fight are dropped"))
	v.add_child(UIKit.spacer(2))
	v.add_child(SheetKit.section("Basics"))
	var basics := UIKit.vbox(4)
	for l in lines:
		basics.add_child(_bullet(str(l)))
	v.add_child(SheetKit.panel_box(basics))
	if not GameState.skills.is_empty():
		v.add_child(UIKit.spacer(2))
		v.add_child(SheetKit.section("Your techniques", str(GameState.skills.size())))
		for sid in GameState.skills:
			var sk: Dictionary = Content.skill(sid)
			var col := UIKit.vbox(1)
			var head := UIKit.hbox(6)
			head.add_child(SheetKit.label(str(sk.get("name", sid)), 10.0, UIKit.CREAM, UIKit.font_bold))
			var how := SheetKit.wrap(Story.format_text(Tutor.input_text(sk)), 9.5, UIKit.MUSTARD)
			head.add_child(how)
			col.add_child(head)
			col.add_child(SheetKit.wrap(str(sk.get("desc", "")), 9.0, UIKit.DIM))
			v.add_child(SheetKit.panel_box(col))
	first_focus = hints

func _bullet(text: String) -> HBoxContainer:
	var h := UIKit.hbox(6)
	var dot := SheetKit.Pips.new(1, 1, UIKit.MUSTARD, SheetKit.fs(5))
	dot.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(dot)
	h.add_child(SheetKit.wrap(text, 9.5, UIKit.CREAM))
	return h

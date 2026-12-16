class_name JournalMenu
extends Menu
## Current objective (replayable without cutscenes), story notes and side-job status.

func build() -> void:
	var v := make_sheet("JOURNAL", 0.38)
	var obj := UIKit.vbox(2)
	obj.add_child(SheetKit.caps("Current objective", 7.5, UIKit.MUSTARD))
	var ot := SheetKit.wrap(Story.objective_text(), 11.0, Color.WHITE)
	ot.add_theme_font_override("font", UIKit.font_bold)
	obj.add_child(ot)
	var detail := Story.objective_detail()
	if detail != "":
		obj.add_child(SheetKit.wrap(detail, 9.5, UIKit.DIM))
	v.add_child(SheetKit.panel_box(obj, Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.08)))
	var active := 0
	var cards: Array = []
	for qid in Content.quests:
		var q: Dictionary = Content.quests[qid]
		var st := Quests.state(qid)
		if st == "inactive":
			continue
		if st == "active":
			active += 1
		var tag: String = {"active": "ACTIVE", "done": "DONE", "failed": "RETRY"}.get(st, "")
		var col: Color = {"active": UIKit.MUSTARD, "done": UIKit.CASHC, "failed": UIKit.DANGER}.get(st, UIKit.DIM)
		var step_text := Quests.step_text(qid)
		var chip := SheetKit.chip(tag, Color(col.r, col.g, col.b, 0.16), col, 9.0)
		var b := SheetKit.item("[%s] %s" % [tag, q.name], func(): pass, str(q.name), step_text, UIKit.DIM, null, chip)
		if st != "active":
			b.box.modulate = Color(1, 1, 1, 0.7)
		b.focus_entered.connect(func(): side.show_item(str(q.name).to_upper(), col, "%s  Given by %s." % [q.get("desc", ""), Content.character_name(q.giver)], step_text, [], "Reward: %s" % q.get("reward_text", "")))
		cards.append(b)
	v.add_child(UIKit.spacer(2))
	v.add_child(SheetKit.section("Side jobs", ("%d active" % active) if not cards.is_empty() else ""))
	for b in cards:
		v.add_child(b)
	if cards.is_empty():
		v.add_child(SheetKit.wrap("No side jobs yet. Talk to people around town; a few of them could use a hand.", 9.5, UIKit.DIM))
	v.add_child(UIKit.spacer(2))
	v.add_child(SheetKit.section("Notes", str(GameState.notes.size()) if not GameState.notes.is_empty() else ""))
	var notes: Dictionary = Content.story.get("notes", {})
	var nb := UIKit.vbox(4)
	if GameState.notes.is_empty():
		nb.add_child(SheetKit.label("Nothing yet.", 9.5, UIKit.DIM))
	for n in GameState.notes:
		nb.add_child(SheetKit.wrap(str(notes.get(n, n)), 9.5, UIKit.CREAM))
	v.add_child(SheetKit.panel_box(nb))
	first_focus = cards[0] if not cards.is_empty() else null
	side.show_item("WHERE TO GO", UIKit.MUSTARD, detail if detail != "" else "Follow the objective; the map in the pause menu shows where you are.", Story.objective_text(), [],
		"Select a side job to see who gave it and what it pays." if not cards.is_empty() else "")

extends "res://tests/after_base.gd"
## What goes on meanwhile: which scene is due where, and the scenes of scripts/after/story.gd and opening.gd.

const PARTS := ["due"]

func _due() -> void:
	await evening("int_canteen", "x:300", {"level": 18, "lamps": 28})
	var s: Node = After.parts.story
	check(After.parts.opening.book() == s.book() and After.parts.opening.own() == s.own(), "due: both files write into one book")
	for row in Content.after.story.due + Content.after.story.after_bout + Content.after.story.line3:
		var id := str(row[0])
		check([Content.dialogue, Content.bubbles, Content.captions].any(func(d): return d.keys().any(func(k): return str(k).begins_with(id))), "due: %s has words" % id)
	s.book()["home"] = 1
	for i in 2:
		var shop := Room.new()
		shop.room_id = "int_records"
		s._visits(shop)
		s._visits(shop)                          # on the way to the next call the room is asked twice
		check(s.book().home == 2 + i, "due: visits count, each of them once")
		shop.free()
	s.set_letter("found", 3)
	check(s.letter("found", 3) and not s.letter("found", 1) and s.next_letter() == 1, "due: letters are bits")
	check(GameState.check("ah:found"), "due: and the conditions read the book")
	s.book()["told_drum"] = 6
	check(Story.format_text("At {told_drum}: {lamps}, {lamps_less}") == "At 0:06: twenty-eight, twenty-seven", "due: words of its own")

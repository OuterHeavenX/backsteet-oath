class_name DefeatMenu
extends Menu
## Fair defeat: keep XP, skills, quests and progress; lose a modest capped amount of cash.

var loss := 0
var boss_retry := false
var retry_room := ""
var retry_enabled := false

func _init() -> void:
	super._init()
	back_allowed = false

func build() -> void:
	var c := make_frame("KNOCKED OUT!", Vector2(340, 0))
	if loss > 0:
		head_extra.add_child(SheetKit.chip("-$%d" % loss, Color(UIKit.DANGER.r, UIKit.DANGER.g, UIKit.DANGER.b, 0.2), Color(1.0, 0.6, 0.6), 10.0))
	var hub_name: String = Content.room(GameState.hub_room).get("name", "the diner")
	c.add_child(SheetKit.wrap("Nico hits the pavement. You keep all XP, techniques, items and story progress.", 10.5, UIKit.CREAM))
	c.add_child(SheetKit.label("Dropped cash: $%d  (20%%, max $40)" % loss, 9.5, Color(1.0, 0.6, 0.6)))
	c.add_child(UIKit.spacer(2))
	var first: Control = null
	if retry_enabled:
		var label_t := "Retry the fight (full HP, no cutscene)" if boss_retry else "Get up and try this street again"
		var b := SheetKit.action(label_t, func(): host.retry_here(loss), "Right here, full HP", UIKit.MUSTARD)
		c.add_child(b)
		first = b
	var h := SheetKit.action("Wake up at %s (full HP)" % hub_name, func(): host.respawn_at_hub(loss), "Eat, rest, come back stronger", Color(0, 0, 0, 0) if first else UIKit.MUSTARD)
	c.add_child(h)
	if first == null:
		first = h
	c.add_child(SheetKit.wrap("Tip: eat at shops before big fights, carry takeout food, and use Guard. Relaxed difficulty is in Settings.", 9.0, UIKit.DIM))
	first_focus = first

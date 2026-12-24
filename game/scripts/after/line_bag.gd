class_name LineBag
extends RefCounted
## THE BAG of a service (docs/AFTER_HOURS.md, Line 4): XP, cash and fair tickets that have not gone up the tube yet. A coin is 2 percent of
## the level's bar and $(5 + level / 2), times THROUGH (0.2 more for every station passed without sending, 1.6 at most), times heat.
## Letters, records, people and hats are never in it: a thing with a name is never lost. Numbers: own.num.bag in data/after/line.json.
##
##   bag.add(3.0, 1)              three coins and a ticket, at what they are worth now
##   var d := bag.take(0.5)       {xp, cash, tickets} in whole numbers, and it is empty; what is not taken stays below
##   bag.through() bag.through(1)      the factor now, and with one more station passed
##
## LineBag.Hud is what a service shows on the screen: the satchel under his plate, the way to the next station, the heat, the rule of a
## stop, coins on their way into the bag, the gold arrow. (The records turn at the top right: LineRecords.Discs.)

var line: AfterPart

func data() -> Dictionary:
	var o: Dictionary = line.book()
	if not o.get("bag") is Dictionary:
		o["bag"] = {"coins": 0.0, "xp": 0.0, "cash": 0.0, "tickets": 0}
	return o.bag

func n(key: String, fallback: float) -> float:
	return line.num("bag", key, fallback)

func through(more: int = 0) -> float:
	return minf(1.0 + n("through", 0.2) * (int(line.book().get("through", 0)) + more), n("through_max", 1.6))

## What one coin is worth at this moment: [XP, dollars].
func coin() -> Array:
	var k: float = through() * (1.0 + n("heat_pay", 0.25) * line.heat) * GameState.ng_mult("reward")
	return [GameState.xp_needed(GameState.level) * n("coin_xp", 0.02) * k, (n("cash", 5.0) + GameState.level * n("cash_level", 0.5)) * k]

func add(coins: float, tickets: int = 0) -> void:
	var d := data()
	var c := coin()
	d["coins"] = float(d.coins) + coins
	d["xp"] = float(d.xp) + coins * float(c[0])
	d["cash"] = float(d.cash) + coins * float(c[1])
	d["tickets"] = int(d.tickets) + tickets

func empty() -> bool:
	return float(data().xp) <= 0.0 and float(data().cash) <= 0.0 and int(data().tickets) <= 0

func whole(share: float = 1.0) -> Dictionary:
	var d := data()
	return {"xp": roundi(float(d.xp) * share), "cash": roundi(float(d.cash) * share), "tickets": ceili(int(d.tickets) * share)}

func take(share: float = 1.0) -> Dictionary:
	var res := whole(share)
	line.book().erase("bag")
	return res

## x1, x1.2, x1.6
static func times(x: float) -> String:
	return "x" + ("%.2f" % x).rstrip("0").rstrip(".")

# ---------------------------------------------------------------- on the screen
class Hud extends Control:
	const RULE_SECS := 4.0
	const WIDEST := 122.0            # on a narrow screen the left of the three signs begins right beside the bag
	var line: AfterPart
	var sign_text := ""
	var rule_text := ""
	var _rule_t := 0.0
	var _arrow := false
	var _coins: Array = []           # {from, t}: on their way into the bag
	var _new := 0.0                  # the bag has just got something
	var _shown := [0.0, 0.0, 0.0]    # XP, dollars, tickets as they are read
	var _rush := -1.0                # 0 to 1 while it goes up the tube
	var _rush_to := Vector2.ZERO
	var _clock := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		process_mode = Node.PROCESS_MODE_PAUSABLE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	## One glance at what is to be done: the sign of the stop and its line, for four seconds.
	func rule(sign_: String, text: String) -> void:
		sign_text = sign_
		rule_text = text
		_rule_t = maxf(RULE_SECS, Act4Part.reading(text))

	func no_rule() -> void:
		_rule_t = minf(_rule_t, 0.25)

	func arrow(on: bool) -> void:
		_arrow = on

	## `from` = a place in the room.
	func fly(count: int, from: Vector2) -> void:
		for i in count:
			_coins.append({"from": LineBag.Hud.place(line.world.room, from + Vector2(randf_range(-20, 20), 0)), "t": -0.13 * i})

	## The bag goes up: what is in it runs out of the satchel into the tube at `to` (a place in the room), 1.5 seconds.
	func rush(to: Vector2) -> void:
		_rush = 0.0
		_rush_to = LineBag.Hud.place(line.world.room, to)

	static func place(room: Node, at: Vector2) -> Vector2:
		return room.world_node.get_global_transform_with_canvas() * at

	func _exit_tree() -> void:
		if is_instance_valid(line.world) and is_instance_valid(line.world.hud):
			line.world.hud.job.bag_to = 0.0

	func _process(d: float) -> void:
		var room = line.world.room
		visible = room != null and is_instance_valid(room) and str(room.district) == "sea_line"      # up on the beach it is a story, and no bag
		line.world.hud.job.bag_to = 0.0 if not is_visible_in_tree() else (112.0 if line.heat > 0 else 95.0)
		_clock += d
		_rule_t = maxf(0.0, _rule_t - d)
		_new = maxf(0.0, _new - d * 2.5)
		for c in _coins:
			var before: float = c.t
			c.t += d * 1.7
			if before < 1.0 and c.t >= 1.0:
				_new = 1.0
				Audio.sfx("coin", -8.0)
		_coins = _coins.filter(func(c): return c.t < 1.0)
		if _rush >= 0.0:
			_rush += d / 1.5
			if _rush >= 1.0:
				_rush = -1.0
		var b: Dictionary = line.bag.data()
		var want := [float(b.xp), float(b.cash), float(b.tickets)]
		if _coins.is_empty():
			for i in 3:
				_shown[i] = move_toward(_shown[i], want[i], maxf(absf(want[i] - _shown[i]) * 5.0, 6.0) * d)
		queue_redraw()

	func _words(f: Font, at: Vector2, s: String, fs: float, col: Color, ink: int = 3) -> float:
		var px := SheetKit.fs(fs)
		draw_string_outline(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, ink, Color(0.05, 0.03, 0.07, 0.92 * col.a))
		draw_string(f, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
		return f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x

	func _chip(r: Rect2, glow: float = 0.0) -> void:
		draw_colored_polygon(PackedVector2Array([r.position, Vector2(r.end.x + 5, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), JobHud.BACK.lerp(Color(UIKit.MUSTARD, 0.85), glow * 0.6))

	func _draw() -> void:
		var o: Dictionary = line.book()
		_draw_bag()
		# the way: one dot for every stop, the station at its end
		var x := 12.0
		var stops: int = line.doors.stops(line.sec)
		var at := int(o.get("stop", 0)) if str(o.get("step", "")) in ["doors", "stop"] else stops
		_chip(Rect2(4, 80, 18.0 + stops * 13.0 + 6.0, 15))
		for i in stops:
			if i < at:
				draw_circle(Vector2(x, 87.5), 3.4, UIKit.MUSTARD, true, -1.0, true)
			else:
				draw_circle(Vector2(x, 87.5), 3.4, UIKit.CREAM if i == at else Color(1, 1, 1, 0.35), false, 1.3, true)
			x += 13.0
		var here := at >= stops
		draw_rect(Rect2(x - 4, 83.5, 8, 8), UIKit.MUSTARD if here else Color(1, 1, 1, 0.45), here, -1.0 if here else 1.3)
		var times_: String = LineBag.times(line.bag.through())
		if times_ != "x1":
			_words(UIKit.font_big, Vector2(x + 18.0, 92), times_, 12.0, UIKit.MUSTARD, 5)
		if line.heat > 0:
			var hot := "HEAT %d" % line.heat                  # a line of its own: on a narrow screen the left sign begins right beside it
			_chip(Rect2(4, 97, 9.0 + UIKit.font_bold.get_string_size(hot, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(9.0)).x, 15))
			_words(UIKit.font_bold, Vector2(8, 108.5), hot, 9.0, UIKit.DANGER.lightened(0.45))
		if _rule_t > 0.0 and rule_text != "":
			_draw_rule()
		if _arrow:
			_draw_arrow()
		var to := Vector2(14, 68)
		for c in _coins:
			if c.t >= 0.0:
				var k: float = c.t * c.t * (3.0 - 2.0 * c.t)
				LineDoors.draw_coin(self, (c.from as Vector2).lerp(to, k) + Vector2(0, -60.0 * sin(k * PI)), 5.0)
		if _rush >= 0.0:
			for i in 7:                    # a string of small brass cases, one after the other
				var k := clampf(_rush * 1.6 - i * 0.09, 0.0, 1.0)
				if k > 0.0 and k < 1.0:
					var p := to.lerp(_rush_to, k * k) + Vector2(0, -34.0 * sin(k * PI))
					draw_rect(Rect2(p - Vector2(7, 4), Vector2(14, 8)), Color("3a2a1c"))
					draw_rect(Rect2(p - Vector2(6, 3), Vector2(12, 6)), Color("d8a840"))
					draw_rect(Rect2(p - Vector2(6, 3), Vector2(12, 2)), Color("f4d88c"))

	## How wide the bag is with its numbers written in this size.
	func _wide(fs: float) -> float:
		var w := 45.0
		for t in ["%d XP" % roundi(_shown[0]), "$%d" % roundi(_shown[1]), "%d" % roundi(_shown[2])]:
			w += UIKit.font_num.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(fs)).x
		return w + 14.0

	func _draw_bag() -> void:
		var parts := [["%d XP" % roundi(_shown[0]), UIKit.XPC], ["$%d" % roundi(_shown[1]), UIKit.CASHC]]
		var tickets := "%d" % roundi(_shown[2])
		var none: bool = _shown[0] < 0.5 and _shown[1] < 0.5 and _shown[2] < 0.5
		var fs := 10.0
		while fs > 6.5 and _wide(fs) > WIDEST:
			fs -= 0.5
		var px := SheetKit.fs(fs)
		var f := UIKit.font_num
		var w := _wide(fs)
		var x := 27.0
		if none:
			w = 34.0 + UIKit.font_bold.get_string_size(line.words("bag"), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		_chip(Rect2(4, 60, w, 18), _new)
		draw_line(Vector2(4, 78), Vector2(4 + w, 78), Color(UIKit.MUSTARD, 0.55), 1.0)
		var s := 15.0 + 4.0 * _new
		draw_texture_rect(SpriteLib.icon("satchel"), Rect2(15.5 - s * 0.5, 69 - s * 0.5, s, s), false)
		if none:
			_words(UIKit.font_bold, Vector2(x, 73), line.words("bag"), 10.0, UIKit.DIM)
		else:
			for p in parts:
				x += _words(f, Vector2(x, 73), p[0], fs, p[1]) + 7.0
			draw_texture_rect(SpriteLib.icon("ticket"), Rect2(x, 62, 14, 14), false)
			_words(f, Vector2(x + 15.0, 73), tickets, fs, UIKit.MUSTARD)

	func _draw_rule() -> void:
		var k := clampf(_rule_t / 0.25, 0.0, 1.0)
		var f := UIKit.font_bold
		var px := SheetKit.fs(14.0)
		var wide := minf(f.get_string_size(rule_text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x, size.x - 80.0)
		var tall := f.get_multiline_string_size(rule_text, HORIZONTAL_ALIGNMENT_CENTER, wide + 2.0, px).y
		var r := Rect2((size.x - wide) * 0.5 - 18.0, 100, wide + 36.0, tall + (24.0 if sign_text != "" else 12.0))
		draw_colored_polygon(HUD._skew_rect(r, 6.0), Color(0.05, 0.035, 0.07, 0.84 * k))
		draw_line(Vector2(r.position.x, r.end.y), Vector2(r.end.x - 6.0, r.end.y), Color(UIKit.MUSTARD, 0.8 * k), 1.5)
		var y := r.position.y + 5.0
		if sign_text != "":
			draw_string(UIKit.font_big, Vector2(r.position.x, y + 9.0), sign_text, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, SheetKit.fs(9.5), Color(UIKit.MUSTARD, k))
			y += 13.0
		draw_multiline_string(f, Vector2(r.position.x + 17.0, y + f.get_ascent(px)), rule_text, HORIZONTAL_ALIGNMENT_CENTER, wide + 2.0, px, -1, Color(UIKit.CREAM, k))

	func _draw_arrow() -> void:
		var p := Vector2(34.0 + 7.0 * sin(_clock * 6.0), LineBag.Hud.place(line.world.room, Vector2(0, 250)).y)
		var pts := PackedVector2Array([p + Vector2(-20, 0), p + Vector2(4, -20), p + Vector2(4, -8), p + Vector2(28, -8), p + Vector2(28, 8), p + Vector2(4, 8), p + Vector2(4, 20)])
		draw_colored_polygon(pts, Color(0.95, 0.74, 0.25, 0.94))
		pts.append(pts[0])
		draw_polyline(pts, Color(0.1, 0.06, 0.08, 0.9), 2.0, true)

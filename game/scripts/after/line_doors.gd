class_name LineDoors
extends RefCounted
## THE THREE DOORS (docs/AFTER_HOURS.md, Line 4): what lies behind them in every hand of a service, and what hangs over them.
##
##   doors.deal()                 the hand for this place of the service (book().sec, .stop), from its saved seed; written into the book
##   doors.info("gate")           the row of own.stops as it counts today: after Opening Day its "day" is laid over it
##   doors.coins("gate")          what its sign promises: the extra coin of a CLEAR ROAD or of a record is in it, never two of them
##   doors.station(2)             the station at the end of a section; stops(5) how many stops it has; mood(4) the picture of the bore
##
## How a hand is dealt: one door of work, one odd one, one to rest or of work again. A section has exactly one TELEPHONE; SOMEBODY LOST comes
## once in a service as long as people are missing; what he has never seen comes as soon as it can; what he has taken in this section
## does not come back. LineDoors.Signs are the plates and the cards themselves.

const X := [1780.0, 1630.0, 1480.0]          # their middles; he comes from the east, so the first one is the nearest
const STATIONS := ["sx_salt", "sx_canal", "sx_kettle", "sx_sea"]
const KINDS := {"sx_salt": ["brawler", "blocker", "heavy", "thrower"], "sx_canal": ["brawler", "flanker", "blocker", "weapon"],
	"sx_kettle": ["brawler", "flanker", "heavy", "thrower"], "sx_sea": ["brawler", "flanker", "blocker", "heavy"]}
const ALL := ["brawler", "flanker", "blocker", "weapon", "thrower", "heavy"]

var line: AfterPart

func rows() -> Dictionary:
	return line.own().get("stops", {})

func info(id: String) -> Dictionary:
	var r: Dictionary = rows().get(id, {}).duplicate()
	if line.day() and r.has("day"):
		r.merge(r.day, true)
	return r

func ever(key: String) -> Array:
	var v = line.book("line_ever").get(key, [])
	return v if v is Array else []

func services() -> int:
	return int(line.book("line_ever").get("services", 0))

## Finished services and open stations: the more of both, the more kinds there are.
func known() -> int:
	return services() + STATIONS.filter(func(s): return line.has(s + "_open")).size()

## Section 5 is the loop under the sea, and it comes out before Salt Street again.
static func station(section: int) -> String:
	return STATIONS[(section - 1) % 4]

static func loop(section: int) -> bool:
	return section >= 5 and section % 4 == 1

static func stops(section: int) -> int:
	return 4 if loop(section) else 3

func mood(section: int) -> String:
	if loop(section) or section % 4 == 0:
		return "deep"
	return "wet" if section % 4 == 2 or (section % 4 == 3 and services() >= 3 and services() % 2 == 1) else ""

func _rng(salt: String) -> RandomNumberGenerator:
	var g := RandomNumberGenerator.new()
	g.seed = hash("%d %s" % [int(line.book().get("seed", 1)), salt])
	return g

static func _shuffled(list: Array, g: RandomNumberGenerator) -> Array:
	var from := list.duplicate()
	var res: Array = []
	while not from.is_empty():
		res.append(from.pop_at(g.randi() % from.size()))
	return res

## Who works in this section: four of the six kinds and, after Opening Day, two of the old gangs. A section keeps its people, so that never
## more than six sheets are in the room.
func people(section: int) -> Dictionary:
	var g := _rng("people %d" % section)
	var kinds := ["brawler", "flanker", "blocker", "thrower"]
	if section > 1:
		var list := _shuffled(ALL.slice(1, 5 if section < 3 else 6), g)
		if not "dark" in ever("seen") and list.find("weapon") > 2:       # a new door that needs her with the lamp
			list.erase("weapon")
			list.push_front("weapon")
		kinds = ["brawler"] + list.slice(0, 3)
	var gangs := _shuffled(line.own().get("dodgers", {}).get("dodge_says", {}).keys(), g).slice(0, 2)
	return {"kinds": kinds, "gangs": gangs}

## Could this kind stand behind a door of this section at all?
func can_come(id: String, kinds: Array) -> bool:
	var row: Dictionary = rows()[id]
	if not GameState.check(str(row.get("req", ""))):
		return false
	if known() < int(row.get("from", 0)) or services() < int(row.get("after", 0)):
		return false
	var dodgers: bool = line.dodging()
	match id:
		"check": return dodgers or not line.day()
		"drill": return line.day() and not dodgers
		"lastcall": return dodgers
		"hush": return not dodgers
		"dark": return line.day() or "weapon" in kinds
		"trunks": return dodgers or "thrower" in kinds
		"moles": return int(line.book().get("stop", 0)) < stops(line.sec) - 1      # behind the last door there is nothing left to pass
		"mail": return GameState.check("ah:canal") and not line.has("sx_mail_wait")
	return true

func missing() -> bool:
	return ever("lost").size() < line.own().get("lost", []).size()

func deal() -> Array:
	var o: Dictionary = line.book()
	var section: int = line.sec
	var stop := int(o.get("stop", 0))
	var took: Array = o.get("took", [])
	var hand: Array = []
	if services() == 0 and section == 1 and str(o.get("from", "")) == "landing":
		hand = _first(stop, took)
	else:
		var kinds: Array = o.get("kinds", ALL)
		var must := _must(section, stop, took, kinds)
		for i in 24:                     # three times the same coins: one new kind less has to be in it, and once more
			hand = _filled(must[0] + must[1].slice(0, maxi(0, 2 - i / 6)), took, kinds, _rng("hand %d %d %d" % [section, stop, i]))
			var c: Array = hand.map(func(id): return int(rows()[id].coins))
			if hand.size() < 3 or c[0] != c[1] or c[1] != c[2]:
				break
	for id in hand:
		if not id in o.get("out", []):
			o["out"] = o.get("out", []) + [id]
	if "mail" in hand:
		o["mail"] = section
	o["hand"] = hand
	return hand

## The first section anybody ever rides: one door, then three, then what is left.
func _first(stop: int, took: Array) -> Array:
	match stop:
		0: return ["check"]
		1: return ["phone", "gate", "lost"]
	return ["tea", "trunks"] + ([] if "gate" in took else ["gate"])

## What has to be in this hand, and what he should see because he never has: [[..], [..]].
func _must(section: int, stop: int, took: Array, kinds: Array) -> Array:
	var o: Dictionary = line.book()
	var out: Array = o.get("out", [])
	var last: bool = stop == stops(section) - 1
	var want: Array = []
	var g := _rng("section %d" % section)
	if stop == (0 if g.randf() < 0.75 else 1):
		want.append("phone")
	if missing() and not "lost" in out and stop >= g.randi() % 3:
		want.append("lost")
	if section >= 2 and line.letter_in("mail") and int(o.get("mail", 0)) != section and stop >= g.randi() % 3:
		want.append("mail")
	if last and GameState.hp < GameState.max_hp() * 0.7:
		want.append("tea")
	var news := rows().keys().filter(func(id): return not id in ever("seen") and not id in out and not id in ["phone", "lost", "mail"])
	want += news.filter(func(id): return rows()[id].get("rare", false))
	var hand: Array = []
	var hard := 0
	for id in want + news:
		if hand.size() < 3 and not id in hand and not id in took and can_come(id, kinds) and _room_for(id, hand):
			hand.append(id)
			hard += 1 if id in want else 0
	return [hand.slice(0, hard), hand.slice(hard)]

## Never more than one door to rest, and never three of the others alike.
func _room_for(id: String, hand: Array) -> bool:
	var kind := str(rows()[id].kind)
	return hand.filter(func(h): return str(rows()[h].kind) == kind).size() < (1 if kind == "rest" else 2)

func _filled(must: Array, took: Array, kinds: Array, g: RandomNumberGenerator) -> Array:
	var hand := must.duplicate()
	var all: Array = rows().keys().filter(func(id): return id != "phone" and not id in took and can_come(id, kinds) and _wanted(id))
	while hand.size() < 3:
		var has := func(k: String) -> bool: return hand.any(func(h): return str(rows()[h].kind) == k)
		var kind := "work" if not has.call("work") else ("odd" if not has.call("odd") else ("work" if g.randf() < 0.5 else "rest"))
		var left := all.filter(func(id): return not id in hand and _room_for(id, hand))
		var pool := left.filter(func(id): return str(rows()[id].kind) == kind)
		if pool.is_empty():
			pool = left
		if pool.is_empty():
			break
		hand.append(_pick(pool, g))
	return _shuffled(hand, g)

## Outside of its turn: nobody is lost twice in a service, and no second sack in a section.
func _wanted(id: String) -> bool:
	match id:
		"lost": return not missing() and not "lost" in line.book().get("out", [])
		"mail": return int(line.book().get("mail", 0)) != line.sec
	return true

func _pick(pool: Array, g: RandomNumberGenerator) -> String:
	var used: Array = line.book().get("used", [])
	var weights: Array = pool.map(func(id): return (0.3 if rows()[id].get("rare", false) else 1.0) * (0.5 if id in used else 1.0))
	var x: float = g.randf() * weights.reduce(func(a, b): return a + b, 0.0)
	for i in pool.size():
		x -= weights[i]
		if x <= 0.0:
			return pool[i]
	return pool[-1]

func coins(id: String) -> int:
	var c := int(info(id).get("coins", 0))
	return c + extra() if c > 0 else c

## The highest of all extra coins, never their sum.
func extra() -> int:
	return maxi(1 if line.book().get("road", false) else 0, int(line.records.num("landlords", "coins", 1.0)) if line.has_record("landlords") else 0)

## The half of the bore it is played in: not the one of the last stop, unless the stop knows only that one.
func part_for(id: String) -> String:
	var parts := str(info(id).get("part", "A B")).split(" ")
	if parts.size() < 2:
		return "A" if parts[0] == "A" else "B"           # "AB", the ride on the handcar, begins in the eastern half
	return "A" if str(line.book().get("part", "A")) == "B" else "B"

## The third door of a section leads straight onto the platform behind it, once that station is open: whoever comes there for the first
## time sees its guardian first.
func on_platform(id: String) -> bool:
	return int(line.book().get("stop", 0)) == stops(line.sec) - 1 and rows().get(id, {}).get("station", false) and line.has(station(line.sec) + "_open")

## What happens on the platform of this section; dealt once and kept in the book, so that a closed game finds the same.
func platform_kind() -> String:
	var o: Dictionary = line.book()
	var where := station(line.sec)
	if not line.has(where + "_open"):
		return "guardian"
	if str(o.get("wish", "")) == "late" and where == "sx_sea" and not o.get("guard", false):
		return "guard"
	if not o.get("last") is Dictionary:
		o["last"] = {}
	var pool := ["rush", "rush", "rush", "rush", "rush"]
	if not o.get("guard", false):
		pool += ["guard", "guard", "guard"]
	if not o.get("quiet", false):
		pool += ["quiet", "quiet"]
	var was := str(o.last.get(where, ""))
	var other := pool.filter(func(k): return k != was)
	if not other.is_empty():
		pool = other
	var kind: String = pool[_rng("platform %d" % line.sec).randi() % pool.size()]
	o.last[where] = kind
	if kind != "rush":
		o[kind] = true
	elif line.day():
		return "dodgers" if line.dodging() else "drill"
	return kind

# ---------------------------------------------------------------- how a sign looks
const SIZE := Vector2(136, 64)
const ENAMEL := Color("1c4034")
const EDGE := Color("e8dcbc")

static func draw_coin(c: CanvasItem, at: Vector2, r: float, on: bool = true) -> void:
	if not on:
		c.draw_circle(at, r - 0.5, Color(1, 1, 1, 0.25), false, 1.2, true)
		return
	c.draw_circle(at + Vector2(0, 0.8), r + 0.6, Color(0.1, 0.05, 0.02, 0.8), true, -1.0, true)
	c.draw_circle(at, r, Color("e6ac38"), true, -1.0, true)
	c.draw_circle(at, r * 0.66, Color("f8d777"), false, 1.0, true)

## `row`: {sign, icon, coins, under, marks: ["mk_cup", ..], fresh}. A door without a sign is a door without a sign.
static func draw_card(c: CanvasItem, at: Vector2, row: Dictionary, k: float = 1.0, hot: float = 0.0) -> void:
	c.draw_set_transform(at, 0.0, Vector2(k, k))
	var r := Rect2(-SIZE * 0.5, SIZE)
	c.draw_style_box(SheetKit.flat(Color(0, 0, 0, 0.45), 5.0), Rect2(r.position + Vector2(0, 3), r.size))
	c.draw_style_box(SheetKit.flat(ENAMEL.lightened(0.14 * hot), 5.0, UIKit.MUSTARD if hot > 0.0 else EDGE, 2), r)
	c.draw_style_box(SheetKit.flat(Color(0, 0, 0, 0), 3.0, Color(EDGE, 0.3), 1), r.grow(-4.0))
	for s in [-1.0, 1.0]:
		c.draw_circle(Vector2(s * (SIZE.x * 0.5 - 7.0), -SIZE.y * 0.5 + 7.0), 1.3, Color(EDGE, 0.7), true, -1.0, true)
	var pic := SpriteLib.icon(str(row.get("icon", "")))
	var name_ := str(row.get("sign", ""))
	if name_ == "":
		c.draw_texture_rect(pic, Rect2(-18, -18, 36, 36), false)
		c.draw_set_transform(Vector2.ZERO)
		return
	c.draw_texture_rect(pic, Rect2(r.position + Vector2(7, 11), Vector2(28, 28)), false)
	var w := SIZE.x - 46.0
	var f := UIKit.font_big
	var px := 13
	while px > 9 and (f.get_multiline_string_size(name_, HORIZONTAL_ALIGNMENT_LEFT, w, px).y > 32.0 or Array(name_.split(" ")).any(func(p): return f.get_string_size(p, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > w)):
		px -= 1
	var tall := f.get_multiline_string_size(name_, HORIZONTAL_ALIGNMENT_LEFT, w, px).y
	c.draw_multiline_string(f, r.position + Vector2(40, 8.0 + (32.0 - tall) * 0.5 + f.get_ascent(px)), name_, HORIZONTAL_ALIGNMENT_LEFT, w, px, 2, UIKit.CREAM)
	var x := r.position.x + 14.0
	var y := r.end.y - 12.0
	for i in int(row.get("coins", 0)):
		draw_coin(c, Vector2(x, y), 5.0)
		x += 12.5
	x += 1.0 if int(row.get("coins", 0)) > 0 else -7.0
	var marks: Array = row.get("marks", [])
	var free := r.end.x - 8.0 - marks.size() * 12.0 - x
	var under := str(row.get("under", ""))
	var small := 10
	while small > 7 and UIKit.font_bold.get_string_size(under, HORIZONTAL_ALIGNMENT_LEFT, -1, small).x > free:
		small -= 1
	c.draw_string(UIKit.font_bold, Vector2(x, y + 3.5), under, HORIZONTAL_ALIGNMENT_LEFT, free, small, Color("e6d9b4"))
	for i in marks.size():
		c.draw_texture_rect(SpriteLib.icon(marks[i]), Rect2(r.end.x - 8.0 - 12.0 * (marks.size() - i), y - 5.0, 10, 10), false)
	if row.get("fresh", false):
		var chip := Rect2(r.end.x - 31.0, r.position.y - 6.0, 32, 13)
		c.draw_colored_polygon(HUD._skew_rect(chip, 3.0), UIKit.DANGER)
		c.draw_string(UIKit.font_big, chip.position + Vector2(0, 10), "NEW", HORIZONTAL_ALIGNMENT_CENTER, chip.size.x, 9, UIKit.CREAM)
	c.draw_set_transform(Vector2.ZERO)

## Everything a sign shows about this kind now.
func card(id: String) -> Dictionary:
	var row := info(id)
	var marks: Array = []
	var under := str(row.get("under", ""))
	if id == "lost" and missing():
		under = str(line.words("lost_no")).replace("{n}", str(ever("lost").size()))
	if id == "phone":
		marks.append("mk_note")
	elif str(row.kind) == "rest" and id != "box":
		marks.append("mk_cup")
	if id == "mail":
		if line.letter_in("mail"):
			marks.append("mk_letter")
		else:
			under = ""                       # all twelve are found, or this section or service has given what it had
	return {"id": id, "sign": str(row.get("sign", "")), "icon": str(row.get("icon", "")), "coins": coins(id), "under": under, "marks": marks,
		"fresh": not id in ever("seen") and id != "check"}

## The iron plates rise one after the other, and their signs light up. `taken` = the card that was tapped, or walked in under, or knocked at
## (ACTION, PUNCH or KICK before the door); then the
## other plates fall, and the sign stays in the picture while everything behind it is dark (it lies above the curtain).
class Signs extends CanvasLayer:
	const APART := 12                # ticks between two plates
	const RISE := 22
	const PANEL := Vector2(200, 59)  # what his name and his health take up in the corner
	const LOW := 9                   # the layer under everything that is written on the screen ..
	const HIGH := 121                # .. and the one above every curtain
	var line: AfterPart
	var room: Node
	var taken := ""
	var cards: Array = []            # {row, x, plate (Sprite2D), rect (of its picture), up (0 to 1), at}
	var board: Control
	var t := 0
	var _gone := 0

	func _init() -> void:
		layer = LOW
		process_mode = Node.PROCESS_MODE_PAUSABLE

	func open(l: AfterPart, r: Node, hand: Array) -> void:
		line = l
		room = r
		var xs: Array = X if hand.size() == 3 else ([X[1]] if hand.size() == 1 else [X[0], X[1]])
		for i in hand.size():
			var c := {"row": line.doors.card(hand[i]), "x": xs[i], "up": 0.0, "at": Vector2.ZERO, "plate": room.vis.life.take_still("sx_door%d" % (3 - X.find(xs[i]))) if room.vis.life != null else null}
			if c.plate != null:
				c["rect"] = c.plate.region_rect if c.plate.region_enabled else Rect2(Vector2.ZERO, c.plate.texture.get_size())
			cards.append(c)
		board = Control.new()
		board.set_anchors_preset(Control.PRESET_FULL_RECT)
		board.mouse_filter = Control.MOUSE_FILTER_IGNORE
		board.draw.connect(_paint)
		add_child(board)

	func _exit_tree() -> void:
		if line != null and is_instance_valid(line.world) and is_instance_valid(line.world.hud):
			line.world.hud.job.signs_to = 0.0

	## Up there it would lie on every menu: it is not there while one is open.
	func _notification(what: int) -> void:
		if what == NOTIFICATION_PAUSED and layer == HIGH:
			hide()
		elif what == NOTIFICATION_UNPAUSED:
			show()

	## They can be tapped once they are up.
	func ready_(c: Dictionary) -> bool:
		return taken == "" and c.up >= 1.0

	func take(id: String) -> void:
		if taken == "" and cards.any(func(c): return c.row.id == id and c.up >= 1.0):
			taken = id
			Audio.sfx("ui_confirm", -4.0, 0.0)

	func _input(e: InputEvent) -> void:
		var down: bool = (e is InputEventScreenTouch and e.pressed) or (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT)
		if not down or taken != "" or line.world.top_menu() != null or line.world.dialogue.active:
			return
		for c in cards:
			if ready_(c) and Rect2(c.at - SIZE * 0.5, SIZE).grow(5.0).has_point(e.position):
				get_viewport().set_input_as_handled()
				take(c.row.id)
				return

	func _physics_process(_d: float) -> void:
		if not is_instance_valid(room):
			return
		t += 1
		var p: Player = room.player
		# a wide and low screen shows less of the wall: the signs hang lower there, and if the left one would be behind his health, under it
		var left := LineBag.Hud.place(room, Vector2(X.min(), 0)).x - SIZE.x * 0.5
		for i in cards.size():
			var c: Dictionary = cards[i]
			var was: float = c.up
			if taken == "" and t > 14 + APART * i:
				c.up = minf(1.0, c.up + 1.0 / RISE)
				if was == 0.0:
					Audio.sfx("door_iron", -9.0, 0.05)
				if was < 1.0 and c.up >= 1.0:
					Audio.sfx("lamp_on", -12.0, 0.05)
					room.offer("door:" + str(c.row.id), line.words("take"), str(c.row.sign), Vector2(c.x, 246), take.bind(c.row.id), Vector2(44, 64))
			elif taken != "" and c.row.id != taken and c.up > 0.0:
				c.up = maxf(0.0, c.up - 0.16)
				if c.up == 0.0:
					Audio.sfx("door_iron", -13.0, 0.05)
			_plate(c)
			if ready_(c) and p != null and p.control_enabled:
				var here := absf(p.position.x - c.x)
				if (here < 34.0 and p.position.y <= 226.0 and Input.is_action_pressed("move_up")) or (here < 44.0 and (Input.is_action_just_pressed("punch") or Input.is_action_just_pressed("kick"))):
					take(c.row.id)
			c.at = LineBag.Hud.place(room, Vector2(c.x, 91))
			c.at.y = maxf(c.at.y, SIZE.y * 0.5 + (5.0 if left >= PANEL.x else PANEL.y))
		line.world.hud.job.signs_to = cards.reduce(func(y, c): return maxf(y, c.at.y + SIZE.y * 0.5 + 5.0), 0.0) if taken == "" else 0.0
		if taken != "":
			_gone += 1
			for c in cards:
				room.withdraw("door:" + str(c.row.id))
		board.queue_redraw()

	func _process(_d: float) -> void:
		if not is_instance_valid(room):        # the next room is being built: only the sign that was taken is still there
			_gone += 1
			board.queue_redraw()

	## The part of the plate that has risen has gone behind the wall above the opening.
	func _plate(c: Dictionary) -> void:
		if not is_instance_valid(c.plate):
			return
		var s: Sprite2D = c.plate
		var r: Rect2 = c.rect
		var up := roundf(r.size.y * 0.93 * smoothstep(0.0, 1.0, c.up))
		s.region_enabled = true
		s.region_rect = Rect2(r.position + Vector2(0, up), r.size - Vector2(0, up))

	func _paint() -> void:
		var mid := board.size * Vector2(0.5, 0.36)
		for c in cards:
			if c.row.id == taken:
				var k := smoothstep(0.0, 1.0, clampf((_gone - 4) / 16.0, 0.0, 1.0))
				LineDoors.draw_card(board, (c.at as Vector2).lerp(mid, k), c.row, 1.0 + 0.35 * k, 1.0)
			elif c.up > 0.4:
				var near: bool = is_instance_valid(room) and room.player != null and absf(room.player.position.x - c.x) < 44.0
				LineDoors.draw_card(board, c.at, c.row, 0.7 + 0.3 * smoothstep(0.4, 1.0, c.up), 0.5 if near and taken == "" else 0.0)

# ---------------------------------------------------------------- small things of the bore
## The name of the station he comes from, on the bulkhead door behind him.
class Plate extends Node2D:
	var text := ""

	func tick() -> void:
		pass

	func _draw() -> void:
		draw_string(UIKit.font_bold, Vector2(-28, 3), text, HORIZONTAL_ALIGNMENT_CENTER, 56, 6, Color(0.93, 0.9, 0.8, 0.9))

## Light falls through the door he has come in by, along the floor; after a moment the plate falls, and it is gone.
class BackLight extends Node2D:
	const STAYS := 110
	var t := 0

	func tick() -> void:
		t += 1
		if t == STAYS:
			Audio.sfx("door_iron", -15.0, 0.1)
		if t >= STAYS:
			self_modulate.a = maxf(0.0, 1.0 - (t - STAYS) / 12.0)

	func _draw() -> void:
		var hot := Color(1.0, 0.82, 0.5, 0.34)
		var out := Color(hot, 0.0)
		draw_polygon(PackedVector2Array([Vector2(40, -34), Vector2(40, 40), Vector2(-190, 62), Vector2(-190, -52)]), PackedColorArray([hot, hot, out, out]))

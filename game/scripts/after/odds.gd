extends AfterPart
## What the twelve odd calls leave behind in the city (docs/after_hours/1_calls.md 11): a lamp over a door without a house, a cross of chalk,
## a dog on duty. Each stands in its street as soon as its flag nc_odd_<id> is set; what belongs to the night only stands there while a
## call takes him through that street. The calls themselves are odd_<id>.gd.
##
##   After.parts.odds.walk_out(row)      he has walked out of an odd call: no pay, no loss, it lies on the board again

const Pane := preload("res://scripts/after/odd_window.gd")
const Ida := preload("res://scripts/after/odd_ida.gd")
const Dog := preload("res://scripts/after/odd_dog.gd")
const Glove := preload("res://scripts/after/odd_glove.gd")
const CardThings := preload("res://scripts/act4/date_things.gd")
const Nothing := preload("res://scripts/after/odd_nothing.gd")

## room -> the calls that have left something there
const WHERE := {"int_records": ["cat"], "oq_chainlot": ["fourteen"], "oq_kettle": ["window"], "cm_canalwalk": ["reception"], "iy_foundry": ["ida"],
	"nm_rooftops": ["stars"], "nm_marquee": ["nothing"], "ul_tunnel": ["toll"], "fr_dockgate": ["dog"], "bw_steps": ["glove"], "bw_midway": ["harold"],
	"up_velvet": ["hopscotch"]}
const PAIRS := [4, 3, 5, 2, 6, 1, 7, 0, 8]      # which post has a pair next

var _watch := Callable()             # asked in every tick while something waits for him to pass
var _greeted := false
var _sky := false
var _enough := false

func root() -> String:
	return "calls"

func enter(room: Node) -> void:
	_watch = Callable()
	_greeted = false
	_sky = false
	if not GameState.check("gate:calls"):          # a new telling of the story: none of this has happened yet
		return
	for id in WHERE.get(str(room.room_id), []):
		if GameState.has_flag("nc_odd_" + id) and _running() != "nc_odd_" + id:
			call("_" + id, room)

## The call that runs at this moment: while it is an odd one, its own things are in the street.
func _running() -> String:
	return str(After.parts.calls.row.get("id", "")) if After.job != null and After.job == After.parts.calls else ""

func _physics_process(_d: float) -> void:
	if _watch.is_valid() and world != null and is_instance_valid(world) and valid(world.room) and not get_tree().paused:
		_watch.call(world.room)

## He walks out of the street.
func walk_out(row: Dictionary) -> void:
	var c: Node = After.parts.calls
	c.run += 1
	c.state = "air"                      # (stay() says something of its own only when a call is given up)
	await c.stay()
	c.caption("tess_radio", short("odd another"))

# ---------------------------------------------------------------- how a mark stands there
## Something that stays: drawn, without a tick, not taken away with a job.
func _mark(room: Node, at: Vector2, paint: Callable, opts: Dictionary = {}) -> OddThings.Drawn:
	opts["stay"] = true
	return OddThings.draw(room, at, paint, opts)

## ACTION at it looks at it: use_<talk> below.
func _spot(room: Node, at: Vector2, talk: String, label: String) -> Prop:
	var s := Prop.new()
	room.world_node.add_child(s)
	s.setup(room, "look_spot", at, 900, {})
	s.talk = talk
	s.use_label = label
	room.props.push_front(s)
	return s

func _near(room: Node, x: float, d: float = 40.0) -> bool:
	return absf(room.player.position.x - x) < d

# ---------------------------------------------------------------- the twelve
## Funk sits on his shelf, where he always sat. Now he can be spoken to.
func _cat(room: Node) -> void:
	_spot(room, Vector2(462, 238), "odd_cat", "Funk")       # (from where he comes round the counter: closer than 476 he does not get)

func use_odd_cat(_room: Node, _prop: Prop) -> void:
	Audio.sfx("purr", 0.0, 0.0)

func _fourteen(room: Node) -> void:
	_mark(room, Vector2(712, 214.4), func(n):
		n.draw_line(Vector2(0, -98), Vector2(0, -91), CombatMarks.INK, 2.4)
		OddThings.ink_box(n, Rect2(-6, -92, 12, 3), Color("3a5a50"))
		OddThings.ink_dot(n, Vector2(0, -87), 2.8, Color("fff0b8")), {"light": [64.0, Color(1.0, 0.82, 0.5), 0.75], "light_at": Vector2(0, -78)})
	_spot(room, Vector2(712, 222), "odd_door", "No. 14")

func use_odd_door(_room: Node, _prop: Prop) -> void:
	Audio.sfx("lock_click", -6.0)
	toast("odd door")

## At night he leans out. If he landed at Mrs. Dooley's first, there are two of them up there.
func _window(room: Node) -> void:
	if not GameState.night:
		return
	var i := 0
	for j in 3:
		if GameState.has_flag("nc_odd_window_at%d" % j):
			i = j
	var at := Vector2(Pane.WINDOWS[i], Pane.SILL)
	var lit: Array = [_mark(room, Vector2(at.x, 215.0), func(n):
		if SpriteLib.draw_thing(n, "sill_open", 0, Vector2(0, Pane.SILL - 215.0)):
			return
		n.draw_rect(Rect2(-8, Pane.SILL - 242.0, 16, 26), Color("ffd684")), {"light": [40.0, Color(1.0, 0.78, 0.42), 0.36], "light_at": Vector2(0, -100)})]
	var two := GameState.has_flag("nc_odd_window_two")
	for who in ([["townd", 4.0, ""], ["townb", -4.0, "nightcap"]] if two else [["townb", 0.0, "nightcap"]]):
		var n: NPC = room.spawn_npc("odd_head", str(who[0]), Vector2(at.x, 230), {"mode": "idle", "talk": false})
		n.wear_hat(str(who[2]))
		n._update_visual()
		lit.append(Pane.bust(room, n, at + Vector2(float(who[1]), 0), {"stay": true}))
		room.remove_npc(n)
	_watch = func(r: Node):
		for q in lit:                    # the night falls after they have been put there, and a lamp behind them does not mind it
			if is_instance_valid(q):
				q.modulate = CallTwists.Panes.over(q.get_parent(), 0.8 if q == lit[0] else 1.0, q == lit[0])
		if not _greeted and _near(r, at.x, 70.0):
			_greeted = true
			r.call_from(at - Vector2(0, 40), short("odd evening"), 1.8)

func _reception(room: Node) -> void:
	var at := Vector2(760, 268)
	for row in [["w", Vector2(330, 246)], ["m", Vector2(760, 268)], ["e", Vector2(1100, 268)]]:
		if GameState.has_flag("nc_odd_reception_" + str(row[0])):
			at = row[1]
	_mark(room, at, func(n):
		if not SpriteLib.draw_thing(n, "chalk_cross", 0, Vector2.ZERO):
			n.draw_line(Vector2(-10, -3), Vector2(10, 3), Color(0.96, 0.95, 0.9, 0.85), 1.8, true)
			n.draw_line(Vector2(-10, 3), Vector2(10, -3), Color(0.96, 0.95, 0.9, 0.85), 1.8, true), {"under": room.bg_root})
	if GameState.night:                  # they dance there; one picture for both of them
		room.spawn_npc("odd_pair", "pair_townb_townd", room.clamp_ground(at + Vector2(0, -8)), {"mode": "idle", "talk": false, "pose": "dance"})
		_watch = func(r: Node):
			if not _greeted and _near(r, at.x, 120.0):
				_greeted = true
				Audio.sfx("radio", -14.0)

func _ida(room: Node) -> void:
	_mark(room, Vector2(Ida.DIAL.x, 214.4), func(n): Ida.dial(n, Ida.SWEET, Vector2(0, Ida.DIAL.y - 214.4)))
	_mark(room, Vector2(664, 228), func(n):
		OddThings.thing(n, "folding_seat", func():
			for l in [[Vector2(-8, 0), Vector2(7, -17)], [Vector2(8, 0), Vector2(-7, -17)], [Vector2(-8, -16), Vector2(-9, -33)]]:
				n.draw_line(l[0], l[1], CombatMarks.INK, 3.6, true)
				n.draw_line(l[0], l[1], Color("b07a48"), 1.8, true)
			OddThings.ink_box(n, Rect2(-9, -18, 18, 3), Color("4a7a68"))
			OddThings.ink_box(n, Rect2(1, -24, 5, 5), Color("f6ecd0"))))
	_spot(room, Vector2(664, 230), "odd_ida", short("odd hello ida"))

func use_odd_ida(room: Node, _prop: Prop) -> void:
	room.call_out(room.player, short("odd hello ida"), 1.6)
	if await wait(room, 1.4):
		Audio.sfx("foghorn", -9.0, 0.0, 0.5)

## The switch next to the telescope: eight seconds of stars, whenever he likes.
func _stars(room: Node) -> void:
	_mark(room, Vector2(1362, 215), func(n):
		OddThings.thing(n, "star_switch", func():
			OddThings.ink_box(n, Rect2(-6, -18, 12, 18), Color("3a3f6a"))
			n.draw_line(Vector2(0, -7), Vector2(0, -3 if _sky else -12), Color("ffe9a0"), 2.6, true), 1 if _sky else 0, Vector2(0, 0))
		if not SpriteLib.has_thing("star_switch"):      # STARS stands on its plate
			n.draw_string(UIKit.font_bold, Vector2(-14, -22), short("odd stars"), HORIZONTAL_ALIGNMENT_CENTER, 28, 7, Color("ffe9a0")), {"live": true}).name = "StarSwitch"
	_spot(room, Vector2(1362, 226), "odd_stars", short("odd stars").capitalize())

func use_odd_stars(room: Node, _prop: Prop) -> void:
	if room.combat_active():
		world.toast(short("ah_stars_wait"), UIKit.CREAM)
		return
	if _sky:                                 # the lever goes back, and so do the lights
		_enough = true
		return
	_sky = true
	_enough = false
	room.world_node.get_node("StarSwitch").queue_redraw()
	Audio.sfx("windows_off", -4.0)
	room.vis.set_darkness(0.3, 1.0)
	Audio.hush_ambient(true, 1.0)
	var sky := OddThings.StarSky.new(room)
	room.add_child(sky)
	sky.show_it(true)
	for i in 90:
		if not await wait(room, 0.1):
			return
		if _enough:
			break
	sky.show_it(false)
	Audio.sfx("windows_on", -8.0)
	Audio.hush_ambient(false, 1.0)
	room.vis.set_darkness(1.0, 1.0)
	_sky = false
	room.world_node.get_node("StarSwitch").queue_redraw()
	if await wait(room, 1.2):
		sky.queue_free()

## She leans there, every night, with a doughnut.
func _nothing(room: Node) -> void:
	if not GameState.night:
		return
	var n: NPC = room.spawn_npc("price", "price", Vector2(Nothing.POST + 13.0, 230), {"mode": "idle", "talk": false, "facing": 1})
	n.scripted_anim = "idle"
	n.lean = -0.17
	_mark(room, Vector2(n.position.x, 231), func(c): Nothing.doughnut(c, Vector2(9, -25)))

func _toll(room: Node) -> void:
	for i in 9:
		var x := 210.0 + i * 190.0
		_mark(room, Vector2(x, 214.8), func(n):
			var y := -98.0 + (i % 3) * 6.0
			n.draw_line(Vector2(0, y - 26), Vector2(0, y), Color("2a2430"), 1.2)
			if not SpriteLib.draw_thing(n, "tin_lantern", 0, Vector2(0, y)):
				OddThings.ink_box(n, Rect2(-5, y, 10, 13), Color("a8a090"))
				for p in [Vector2(-2, 3), Vector2(2, 3), Vector2(0, 6), Vector2(-2, 9), Vector2(2, 9)]:
					n.draw_circle(Vector2(0, y) + p, 1.1, Color("ffd878")), {"light": [44.0, Color(1.0, 0.78, 0.42), 0.55], "light_at": Vector2(0, -90)})
	_mark(room, Vector2(445, 214.7), func(n): _card(n, 2, "odd free", Vector2(0, -72)))

## One of the four small cards; the words stand in it once it is painted.
func _card(n: CanvasItem, frame: int, words: String, at: Vector2) -> void:
	if SpriteLib.draw_thing(n, "cards_small", frame, at):
		return
	var rows := CallBubble.broken(short(words)).split("\n") if words != "" else PackedStringArray(["YES"])
	var w := 0.0
	for r in rows:
		w = maxf(w, UIKit.font_bold.get_string_size(r, HORIZONTAL_ALIGNMENT_LEFT, -1, 5).x)
	OddThings.ink_box(n, Rect2(at.x - w * 0.5 - 3, at.y - 6.5 * rows.size() - 3, w + 6, 6.5 * rows.size() + 3), Color("f6ecd0") if frame < 3 else Color("ecd27a"))
	for i in rows.size():
		n.draw_string(UIKit.font_bold, Vector2(at.x - w * 0.5, at.y - 6.5 * (rows.size() - 1 - i) - 2.5), rows[i], HORIZONTAL_ALIGNMENT_CENTER, w, 5, CombatMarks.INK)

## He is on duty, and when Nico passes he barks, once.
func _dog(room: Node) -> void:
	_mark(room, Vector2(Dog.HOUSE.x, 214.6), func(n):
		Dog.kennel(n)
		_card(n, 1, "odd at work", Vector2(1, -25)))
	_mark(room, Vector2(Dog.SILL.x, 233), func(n):
		OddThings.thing(n, "major_seat", func():
			for s in [-1.0, 1.0]:
				n.draw_colored_polygon(PackedVector2Array([Vector2(s * 3, -24), Vector2(s * 9, -34), Vector2(s * 9, -22)]), Color("a8743c"))
			OddThings.ink_box(n, Rect2(-8, -30, 16, 5), Color("3a4a6a"))
			OddThings.ink_box(n, Rect2(-10, -25, 20, 2), Color("26304a")), 0, Vector2(0, Dog.SILL.y - 233.0)))
	_watch = func(r: Node):
		if not _greeted and _near(r, Dog.SILL.x, 60.0):
			_greeted = true
			Audio.sfx("dog_bark", -6.0, 0.02, 1.4)

## One pair, and one more after every show since then, until all nine posts have one.
func _glove(room: Node) -> void:
	var n := clampi(1 + int(book().get("shows", 0)) - int(book().get("gloves", 0)), 1, 9)
	for i in n:
		_mark(room, Vector2(Glove.post(PAIRS[i]).x, 214.5), func(c): Glove.pair(c, Vector2(0, Glove.RAIL - 214.5)))

func _harold(room: Node) -> void:
	_mark(room, Vector2(943, 224.6), func(n): _card(n, 3, "", Vector2(0, -52)))

## From then on he prints one card a show for nothing: a word about a lamp that is still dark.
func use_harold(room: Node, prop: Prop) -> void:
	var dark := _dark_place()
	var show := int(book().get("shows", 0)) + 1
	var jobs: Node = Act4.parts.jobs_pier
	if not GameState.check("gate:calls & nc_odd_harold") or int(book().get("harold", 0)) >= show or dark == "" or room.combat_active():
		await jobs.use_harold(room, prop)
		return
	book()["harold"] = show
	Audio.sfx("clack", -4.0)
	var words := str(After.parts.calls.find("nc_odd_harold").get("lamps", {}).get(dark, ""))
	var sheet := CardThings.Sheet.new()
	room.add_child(sheet)
	jobs._card_comes(room, prop, sheet, false, words)
	if await wait(room, reading(words) + 1.8):
		sheet.queue_free()

## A district with a dark lamp, another one from show to show.
func _dark_place() -> String:
	var words: Dictionary = After.parts.calls.find("nc_odd_harold").get("lamps", {})
	var dark := words.keys().filter(func(p): return After.lamps.of(p)[0] < After.lamps.of(p)[1])
	return dark[int(book().get("shows", 0)) % dark.size()] if not dark.is_empty() else ""

func _hopscotch(room: Node) -> void:
	_mark(room, Vector2(846, 236), func(n):
		if SpriteLib.draw_thing(n, "hop_more", 0, Vector2.ZERO):
			return
		for i in 10:
			n.draw_rect(Rect2(i * 26.0, -12 + (i % 2) * 2, 23, 11), Color(0.96, 0.95, 0.9, 0.6), false, 1.4)
			n.draw_string(UIKit.font_bold, Vector2(i * 26.0, -3 + (i % 2) * 2), str(11 + i), HORIZONTAL_ALIGNMENT_CENTER, 23, 8, Color(0.96, 0.95, 0.9, 0.7)), {"under": room.bg_root})
	_mark(room, Vector2(640, 216), func(n):
		OddThings.thing(n, "umbrella_card", func():
			n.draw_line(Vector2(0, -44), Vector2(0, -6), CombatMarks.INK, 6.0, true)
			n.draw_line(Vector2(0, -42), Vector2(0, -10), Color("3a4a7a"), 4.0, true)
			n.draw_arc(Vector2(3, -45), 3.0, PI, TAU, 10, Color("b07a48"), 2.0, true)
			_card(n, 0, "odd take", Vector2(0, -20)), 0, Vector2(0, -44)))
	_spot(room, Vector2(640, 224), "odd_umbrella", short("odd take").capitalize())

func use_odd_umbrella(room: Node, _prop: Prop) -> void:
	var p: Player = room.player
	if p.held != "":
		p.drop_weapon()
	p.equip_weapon("umbrella")
	Audio.sfx("pickup")

extends "res://tests/after_base.gd"
## What somebody does who plays the hundred lamps, with buttons only: he walks through doors and rides the bus, opens the pause menu and the
## lamp map with the arrow keys, speaks to people by standing before them, picks up what rings, delivers letters, tries for the second and third
## stars of the tent, and turns the brass key or buys another turn where he has failed three times. after_play_tests, part `whole`, is he.
## Nothing in here calls a scene, sets a flag or lights a lamp. It looks at the state of the game only for what is to be seen on the screen.

var fist := "punch"                  # the button he fights with
var tried := {}                      # "room:offer" or an errand -> how often he has gone for it
var reading := 0.0                   # seconds somebody needs for all the boxes outside of calls, bouts and services
var scenes := 0                      # ticks of scenes outside of them, with every box tapped away at once
var _heard_by: Node = null
var _next_trick := 0
var _noted := {}

func _physics_process(_d: float) -> void:
	if w == null or not is_instance_valid(w) or w.room == null:
		return
	if _heard_by != w.dialogue:
		_heard_by = w.dialogue
		w.dialogue.line_shown.connect(func(_n):
			if _story_runs() and w.dialogue.idx < w.dialogue.lines.size():
				reading += AfterPart.reading(str(w.dialogue.lines[w.dialogue.idx][2])))
	if _story_runs() and (Story.busy or w.room.cutscene):
		scenes += 1
	if Engine.get_physics_frames() % 50 == 0:
		_paper()

## A letter in his hand is turned over and put away; the line on the last list he signs as KICK does it, by himself.
func _paper() -> void:
	for x in w.ui_layer.get_children():
		if (x is LetterCard or x is SignField) and not x.is_queued_for_deletion():
			await key("kick" if x is SignField else fist)
			return

func _story_runs() -> bool:
	return After.job == null or After.job == After.parts.opening

func note_once(s: String) -> void:
	if not _noted.has(s):
		_noted[s] = true
		print("NOTE " + s)

# ---------------------------------------------------------------- menus, with the arrow keys
const SIDES := {SIDE_LEFT: "ui_left", SIDE_TOP: "ui_up", SIDE_RIGHT: "ui_right", SIDE_BOTTOM: "ui_down"}

## The arrow that leads from the button with the focus to this one, on the shortest way; "" = there is none.
func _arrow_to(m: Control, to: Control) -> String:
	var from := get_viewport().gui_get_focus_owner()
	if from == null:
		return "ui_down"
	var first := {from: ""}
	var line: Array = [from]
	while not line.is_empty():
		var f: Control = line.pop_front()
		if f == to:
			return first[f]
		for side in SIDES:
			var next: Control = f.find_valid_focus_neighbor(side)
			if next == null and side in [SIDE_TOP, SIDE_BOTTOM] and m is Menu:
				next = m.beyond(f, 1 if side == SIDE_BOTTOM else -1)
			if next != null and not first.has(next):
				first[next] = SIDES[side] if f == from else first[f]
				line.append(next)
	return ""

## To this button of the open menu, and pressed. False = no arrow leads there.
func pick(b: Control) -> bool:
	var m: Control = w.top_menu()
	if m == null or b == null or not is_instance_valid(b):
		return false
	if m.get("_born") != null:           # the menus wait a quarter of a second by the clock on the wall, a test is quicker than that
		m._born = -9999
	await frames(2)
	for i in 40:
		if not is_instance_valid(b):
			return false
		if get_viewport().gui_get_focus_owner() == b:
			await key("ui_accept")
			await frames(2)
			return true
		var arrow := _arrow_to(m, b)
		if arrow == "":
			break
		await key(arrow)
	var f := get_viewport().gui_get_focus_owner()
	print("NOTE the arrow keys do not get to '%s' in %s, from %s %s to %s (mode %d), window %s" % [_said_on(b), m.get_script().resource_path.get_file(), _said_on(f) if f else "-", f.get_global_rect() if f else "", b.get_global_rect(), b.focus_mode, get_viewport().get_visible_rect().size])
	return false

func _said_on(b: Control) -> String:
	return str(b.get("text")) if b.get("text") != null and str(b.get("text")) != "" else str(b.name)

func button_with(m: Control, words: String) -> BaseButton:
	for b in _buttons_of(m):
		if words in str(b.get("text")) and not b.disabled:
			return b
	return null

func menus_away() -> void:
	for i in 8:
		if w.top_menu() == null:
			return
		await key("ui_cancel")
		await frames(3)

## One of the cards that lie there.
func pick_card(m: CardBoard, id: String) -> void:
	for c in m.cards:
		if str(c.info.get("id", "")) == id:
			if await pick(c):
				return
	check(false, "whole: the card %s answers the keys" % id)
	await menus_away()

## PAUSE, the hundred lamps, the district, the lamp; then its bus ("go") or the brass key ("key"). False = there was no such button.
func lamp_map(l: Dictionary, what: String = "go") -> bool:
	if not w.can_open_menu():
		return false
	hands_off()
	await key("pause")
	await until(func(): return w.top_menu() is PauseMenu, 30)
	if not w.top_menu() is PauseMenu or not await pick(button_with(w.top_menu(), "A hundred lamps")):
		await menus_away()
		return false
	await until(func(): return w.top_menu() is LampMenu, 30)
	var m: LampMenu = w.top_menu() as LampMenu
	if m == null:
		await menus_away()
		return false
	await frames(4)
	m.hurry()
	for i in 24:
		var had: String = m.place
		if had == str(l.place):
			break
		await letter_key(KEY_R)
		if m.milestone > 0 or m.place == had:
			print("NOTE the map stays at %s: milestone %d, new %d, top %s, focus %s, paused %s, asleep %s" % [m.place, m.milestone, m._new.size(), w.top_menu() == m, get_viewport().gui_get_focus_owner(), get_tree().paused, not m.can_process()])
			await frames(4)
	if m.on_map:
		await key("ui_accept")
	await frames(2)
	var at := -1
	for i in m.groups.size():
		if m.groups[i].any(func(x): return x.id == l.id):
			at = i
	for i in 20:
		var on: int = m.buttons.find(get_viewport().gui_get_focus_owner())
		if at < 0 or on == at:
			break
		await key("ui_accept" if on < 0 else ("ui_right" if on < at else "ui_left"))
	for i in 14:
		if is_instance_valid(m) and m.is_inside_tree() and at >= 0 and str(m.current().get("id", "")) != str(l.id):
			await key("ui_accept")
			await frames(2)
	if not is_instance_valid(m) or w.top_menu() != m:
		print("NOTE the map went away before he was at %s" % l.id)
		return w.transitioning or After.job != null
	var b: Control = m.go if what == "go" else m.key
	var ok: bool = str(m.current().get("id", "")) == str(l.id) and b.visible
	if ok:                                     # down from the lamp are the buttons, side by side
		await key("ui_down")
		if get_viewport().gui_get_focus_owner() != b:
			await key("ui_left" if what == "key" else "ui_right")
		ok = get_viewport().gui_get_focus_owner() == b
		if ok:
			await key("ui_accept")
	if not ok:
		print("NOTE the map has no button '%s' for %s: %s on %s, %s" % [what, l.id, m.current().get("id", ""), m.place, m.says.text])
	elif what == "key":
		await key("ui_accept")                 # it asks once
		await frames(4)
		ok = After.lamps.burns(l.id)
	else:
		await frames(4)
		ok = not is_instance_valid(m) or not m.is_inside_tree() or w.transitioning
		if not ok:
			print("NOTE the map does not take him to %s: %s" % [l.id, m.says.text])
	await menus_away()
	return ok

# ---------------------------------------------------------------- through the city
## The next leg to another room: a door, the edge of a street, or the bus from here.
func _leg(from: String, to: String) -> Dictionary:
	var first := {from: {}}
	var line: Array = [from]
	var stops: Dictionary = Content.services.bus.stops
	while not line.is_empty():
		var cur: String = line.pop_front()
		if cur == to:
			return first[cur]
		var ways: Array = []
		var r: Dictionary = Content.room(cur)
		for d in r.get("doors", []):
			if not d.has("requires") or GameState.check(d.requires):
				if not (d.has("hide_if") and GameState.check(d.hide_if)):
					ways.append([str(d.to), {"kind": "door", "x": float(d.x)}])
		for side in r.get("exits", {}):
			var e: Dictionary = r.exits[side]
			if not e.has("requires") or GameState.check(e.requires):
				ways.append([str(e.to), {"kind": side, "x0": float(e.get("x0", 0)), "x1": float(e.get("x1", 0))}])
		if stops.has(cur):
			for s in stops:
				if s != cur and GameState.bus_stops.has(s) and GameState.check(str(Content.services.bus.get("stops_if", {}).get(s, ""))):
					ways.append([str(s), {"kind": "bus", "stop": str(stops[s])}])
		for way in ways:
			if not first.has(way[0]):
				first[way[0]] = way[1] if cur == from else first[cur]
				line.append(way[0])
	return {}

## On foot and by bus. Whoever stands in his way is dealt with. False = he does not get there (something happens to him on the way, or
## there is no way).
func travel(to: String) -> bool:
	var hard := 0
	while room() != null and nico() != null and room().room_id != to and hard < 30:
		hard += 1
		if w.top_menu() != null or After.job != null or w.defeated:
			return false
		if not await until(func(): return w.top_menu() != null or w.defeated or _free(), 7200) or not _free():
			return false
		var here: Room = room()
		var leg := _leg(here.room_id, to)
		if leg.is_empty():
			print("NOTE no way from %s to %s" % [here.room_id, to])
			return false
		if not enemies().is_empty() and (here.exits_locked or here.combat_active()):
			await brawl(fist, func(): return room() != here or w.top_menu() != null or enemies().is_empty(), 1800)
			continue
		match str(leg.kind):
			"door":
				await walk(float(leg.x), 1500, true)
				if room() == here and nico() != null:
					await put(float(leg.x), here.walk_top + 6.0)
					await tap("interact", 3)
			"bus":
				for p in here.props:
					if p.type == "bus_stop":
						await walk(p.position.x, 1500, true)
						if room() == here and nico() != null:
							await put(p.position.x, p.position.y + 8.0)
							await tap("interact", 3)
				if await until(func(): return w.top_menu() is MapMenu, 30):
					if not await pick(button_with(w.top_menu(), str(leg.stop))):
						await menus_away()
			"south":
				await walk((leg.x0 + leg.x1) * 0.5, 900, true)
				steer(Vector2(0, 1))
				await until(func(): return room() != here or w.transitioning, 240)
				steer(Vector2.ZERO)
			_:
				await walk(-40.0 if leg.kind == "west" else here.width + 40.0, 1500, true)
		hands_off()
		await until(func(): return not w.transitioning and room() != null and nico() != null, 900)
		await frames(6)
	return room() != null and room().room_id == to

func _free() -> bool:
	return room() != null and nico() != null and not Story.busy and not room().cutscene and not w.dialogue.active and not w.transitioning and not SceneFlow.is_black() \
		and w.top_menu() == null and nico().control_enabled and nico().input_lock == 0

## Everything that offers itself where he stands, each a few times in his life. True = he has pressed something.
func offers_here() -> bool:
	if room() == null or not _free():
		return false
	for o in room().offers.duplicate():
		if str(o.id).begins_with("door:"):             # (which door he takes is thought over: door_for)
			continue
		var id := "%s:%s" % [room().room_id, o.id]
		if After.job == After.parts.line and not After.job.lingers():      # inside a service: whatever is there, once in each
			id += ":%d:%d" % [int(After.parts.line.ever().get("services", 0)), int(After.job.book().get("stop", 0))]
		if int(tried.get(id, 0)) >= 2:
			continue
		tried[id] = int(tried.get(id, 0)) + 1
		note_once("he presses what offers itself: %s '%s'" % [id, o.label])
		var there := func() -> bool: return room() != null and room().offers.any(func(x): return str(x.id) == str(o.id))
		if o.at is Vector2 and o.reach.x > 40.0:        # what reaches far is pressed from where he comes from, a step before it
			await walk(o.at.x - 34.0 * signf(o.at.x - nico().position.x), 300)
			if there.call() and not room().find_context(nico()).is_empty():
				await tap("interact", 3)
				await frames(20)
				return true
		if there.call() and not await press_at(str(o.id)) and there.call():
			check(false, "whole: %s offers itself, and no button answers there" % id)
		await frames(20)
		return true
	return false

# ---------------------------------------------------------------- letters, and what the line at the top of the screen says
## [the room, whom he speaks to there, answer], by a piece of the sentence that stands there.
const ERRANDS := {"The carousel.": ["bw_carousel", "birdie"], "Otis hears something": ["ul_station", "otis"], "Officer Price knows": ["int_diner", "price"], "Ask Tess.": ["int_records", "tess"],
	"when it's Saturday": ["int_records", "tess"], "Mail for the stationmaster": ["sx_sea", "arthur"], "still blinking": ["int_records", "line3"]}
## A piece of the sentence -> the lamp whose way leads there.
const RIDES := {"burns in the mail car": "ah_letter_1", "Take the cage down": "sx_sea_open"}

## True = he has gone somewhere for it and pressed.
func errand() -> bool:
	var said: String = Story.objective_text()
	for piece in ERRANDS:
		if piece in said and int(tried.get(piece, 0)) < 4:
			tried[piece] = int(tried.get(piece, 0)) + 1
			return await speak(str(ERRANDS[piece][0]), str(ERRANDS[piece][1]), said)
	return false

func ride_wanted() -> String:
	var said: String = Story.objective_text()
	for piece in RIDES:
		if piece in said:
			return RIDES[piece]
	return ""

## To him and speak; whoever walks up and down is followed.
func up_to(whom: String) -> bool:
	for i in 8:
		if room() == null or w.top_menu() != null:
			return false
		if await press_at(whom):
			return true
		await frames(30)
	return false

## Nobody has an ear for him while somebody is at his back.
func alone() -> void:
	for i in 6:
		if room() == null or enemies().is_empty() or not (room().combat_active() or room().exits_locked):
			return
		await brawl(fist, func(): return w.top_menu() != null or After.job != null or enemies().is_empty(), 1800)
	hands_off()

func speak(where: String, whom: String, why: String) -> bool:
	if whom == "line3" and room().room_id == where:          # it begins to ring when he comes in
		await travel("oq_kettle")
	if not await travel(where):
		print("NOTE he does not get to %s (%s): he is in %s" % [where, why, room().room_id if room() != null else "?"])
		return w.top_menu() != null or After.job != null
	await until(func(): return _free(), 1800)
	await alone()
	if whom == "line3":
		await until(func(): return not room().offers.is_empty(), 600)
	if not await up_to(whom):
		print("NOTE nobody answers: %s in %s (%s), there are %s, offers %s" % [whom, where, why, room().npcs.map(func(n): return n.npc_id), room().offers.map(func(o): return o.id)])
		return true
	await frames(20)
	return true

## The letters in his bag: the bus on the map brings him to whoever one of them is for. True = he has been somewhere.
func deliver() -> bool:
	for l in After.lamps.list():
		if not str(l.id).begins_with("ah_letter_") or After.lamps.burns(l.id):
			continue
		var no := int(str(l.id).trim_prefix("ah_letter_"))
		var way: Dictionary = After.lamps.way(l)
		if not After.parts.opening.carries(no) or not way.has("do"):
			continue
		if no == 11 and not GameState.check("sx_day & ah:plaque"):       # NOT YET, it says on it
			continue
		var step := "%s:%s" % [l.id, After.parts.opening._where(no)[0]]
		if int(tried.get(step, 0)) >= 3:
			continue
		tried[step] = int(tried.get(step, 0)) + 1
		if not await lamp_map(l):
			continue
		await until(func(): return not w.transitioning and _free(), 900)
		await alone()
		var whom: String = "letter12" if no == 12 else ("arthur" if room().room_id == "sx_sea" else ("hollis_sister" if room().room_id == "cm_pier" else str(After.parts.opening._letter(no).npc)))
		if no == 12:
			await until(func(): return not room().offers.is_empty(), 300)
		if not await up_to(whom):
			print("NOTE letter %d: nobody answers in %s: %s is not there (%s), he is at %s, closed %s, offers %s" % [no, room().room_id, whom, room().npcs.map(func(n): return [n.npc_id, n.position.round(), n.mode, n.talkable]), nico().position.round() if nico() != null else null, room().closed, room().offers.map(func(o): return o.id)])
		await frames(20)
		return true
	return false

## The silent caller: the telephone in the shop rings.
func line_three() -> bool:
	var id: String = After.parts.story.line3()
	if id == "" or id == "ah_line3" or int(tried.get(id, 0)) >= 3 or not GameState.check("gate:calls"):
		return false
	tried[id] = int(tried.get(id, 0)) + 1
	return await speak("int_records", "line3", "line three rings, " + id)

# ---------------------------------------------------------------- the brass key and the hat tree
## At the walrus on the Midway: one more turn. True = he has it.
func buy_a_turn() -> bool:
	if Pay.have() < int(After.prizes.prize("turn").get("cost", 40)) or not await travel("bw_midway") or not await press_at("prizes"):
		return false
	if not await until(func(): return w.top_menu() is PrizeMenu, 1800):
		return false
	var m: PrizeMenu = w.top_menu()
	var had: int = After.lamps.turns_left()
	for i in 3:
		if m.tab != "useful":
			await letter_key(KEY_R)
	await frames(4)
	for i in 6:                              # as many as there are lamps he may want them for
		for c in m.cells:
			if is_instance_valid(c) and c.id == "turn" and not m.go.disabled or is_instance_valid(c) and c.id == "turn" and i == 0:
				if m.chosen != "turn":
					await pick(c)
				if After.lamps.turns_left() == had + i:
					await pick(c)
				break
		for k in 24:
			await get_tree().process_frame       # (a second tap within a moment does nothing)
		if After.lamps.turns_left() <= had + i:
			break
	await menus_away()
	print("NOTE at the hat tree: %d more turns, %d tickets left" % [After.lamps.turns_left() - had, Pay.have()])
	return After.lamps.turns_left() > had

# ---------------------------------------------------------------- an evening in the tent, for its stars
## What the evening he is in still wants of him: ["pancake", 3], the star he came for first. [] = nothing more.
func star_wanted(id: String) -> Array:
	var t: Node = After.parts.bigtop
	if t.no < 1 or t.no > 8:
		return []
	var e: Dictionary = t.evening(t.no)
	var order := ["b", "c"] if not id.ends_with("c") else ["c", "b"]
	for k in order:
		if not GameState.has_flag("bt_%d%s" % [t.no, k]):
			return e.get(k, [])
	return []

func _step_to(at: Vector2, near: Vector2 = Vector2(5, 4), run := true) -> bool:
	var d := at - nico().position
	if absf(d.x) <= near.x and absf(d.y) <= near.y:
		steer(Vector2.ZERO)
		act("run", false)
		return true
	act("run", run and absf(d.x) > 60.0)
	steer(Vector2(0.0 if absf(d.x) <= near.x else signf(d.x), 0.0 if absf(d.y) <= near.y else signf(d.y)))
	await frames(2)
	return false

func _look_to(x: float) -> void:
	var side := signf(x - nico().position.x)
	if side != 0.0 and side != float(nico().facing):
		steer(Vector2(side, 0))
		await frames(1)
		steer(Vector2.ZERO)

## Up or down out of a strip, whichever side has more room.
func _out_of(y: float) -> void:
	var p := nico()
	var mid: float = (room().walk_top + room().walk_bot) * 0.5
	var down := p.position.y >= y if absf(p.position.y - y) > 4.0 else y < mid
	if down and y > room().walk_bot - 34.0:
		down = false
	elif not down and y < room().walk_top + 34.0:
		down = true
	steer(Vector2(0, 1 if down else -1))
	await frames(2)

## A little piece of an evening, about as long as a thought.
func tent_step(id: String) -> void:
	var t: Node = After.parts.bigtop
	var p := nico()
	if p == null or not t.fighting() or not p.control_enabled or p.state in ["knockdown", "getup", "hurt", "dizzy", "thrown"]:
		steer(Vector2.ZERO)
		act("guard", false)
		await frames(3)
		return
	if not p.state in ["guard"]:
		act("guard", false)
	var want := star_wanted(id)
	var what := str(want[0]) if not want.is_empty() else ""
	var goal := int(want[1]) if not want.is_empty() else 0
	var have := int(t.show.stars.get(what, 0)) if what != "" else 0
	if t.company != null and is_instance_valid(t.company.mark):          # OURS! the gold ring closes
		var m: LaneHazard = t.company.mark
		if await _step_to(m.position + Vector2(0, 1)):
			if room().offers.any(func(o): return o.id == "ours"):
				await tap(fist, 2)
			else:
				await frames(1)
		return
	var heads: Array = t.guests.filter(func(g): return is_instance_valid(g.b) and not g.out)
	for g in heads:
		if await _answer_trick(g, what):
			return
	# off the marked ground
	for h in room().lane_hazards:
		if h.act != "mark" and not h.is_ring and h.holds(p):
			await _out_of(h.position.y)
			return
	var men := enemies().filter(func(e): return not (e is Boss) and e.is_hittable())
	var bosses: Array = heads.filter(func(g): return g.b.is_hittable() and not g.safe).map(func(g): return g.b)
	# he waits with the last blows for as long as the guest still has to do something
	var wait_for := {"pancake": 0.45, "tuna": 0.45, "bull": 0.5, "bar": 0.4, "mole": 0.5, "rally": 0.42, "gentle": 0.0, "copied": 0.0}
	if have < goal and wait_for.has(what):
		bosses = bosses.filter(func(b): return float(b.hp) / b.max_hp > float(wait_for[what]))
	if what == "both" and bosses.size() == 2:                          # both down to a little, then one after the other
		bosses.sort_custom(func(a, b): return a.hp > b.hp)
		if float(bosses[0].hp) / bosses[0].max_hp > 0.16:
			bosses.pop_back()
	var foes := men + bosses
	if foes.is_empty():
		var away: Array = heads.filter(func(g): return absf(g.b.position.x - p.position.x) < 110.0)
		if t.show.star_free and room().offers.any(func(o): return o.id == "bt_star") and away.is_empty():
			await _show_off()
		elif not away.is_empty():                                       # out of her reach, in a circle
			var to := Vector2(420 if away[0].b.position.x > 640.0 else 860, 281)
			await _step_to(to)
		else:
			steer(Vector2.ZERO)
			await frames(4)
		return
	var near: Enemy = null
	for e in foes:
		if near == null or e.position.distance_to(p.position) < near.position.distance_to(p.position):
			near = e
	if room().offers.any(func(o): return o.id == "bt_star") and near.position.distance_to(Vector2(640, 281)) > 190.0:
		await _show_off()
		return
	match what:
		"above":
			await trick_at(near, ["FLYING KICK", "FLYING FIST"][_next_trick % 2])
			_next_trick += 1
		"bravo", "ours", "copied", "three":
			var all := ["KICK", "FLYING KICK", "COMBO", "DROPKICK", "FLYING FIST", "RUNNING PUNCH", "ROUNDHOUSE"]
			if what == "copied" and near is Boss:
				var copied: Dictionary = near.brain.get("copied") if near.brain.get("copied") is Dictionary else {}
				all = all.filter(func(x): return not copied.has(x)) if all.any(func(x): return not copied.has(x)) else all
			if what == "three" and await _throw_one(men):
				return
			await trick_at(near, all[_next_trick % all.size()])
			_next_trick += 1
		"out":
			await _over_the_curb(men if not men.is_empty() else foes)
		_:
			await brawl(fist, func(): return w.top_menu() != null or not t.fighting(), 16)

func _show_off() -> void:
	for i in 60:
		if nico() == null or not room().offers.any(func(o): return o.id == "bt_star") or await _step_to(Vector2(640, 281)):
			break
	if room() != null and room().offers.any(func(o): return o.id == "bt_star"):
		await tap("interact", 3)
		for i in 74:
			await frames(1)
			if nico() == null or not nico().calm.has("bt"):
				break

## The big trick of a guest, answered as the poster says. True = he is busy with it.
func _answer_trick(g, what: String) -> bool:
	var p := nico()
	var t: Node = After.parts.bigtop
	match str(g.id):
		"duke":                               # under the pancake
			if g.ring != null and is_instance_valid(g.ring):
				await _step_to(g.ring.position, Vector2(6, 4))
				await frames(1)
				return true
		"rhea", "lou":                        # what flies can fly back
			if g.strip != null and is_instance_valid(g.strip) and g.tuna != null and is_instance_valid(g.tuna):
				var y: float = g.strip.position.y
				var mid := Vector2(clampf(p.position.x, 560, 720), y)
				if not await _step_to(mid, Vector2(200, 5)):
					return true
				await _look_to(g.tuna.position.x)
				var d: float = absf(g.tuna.position.x - p.position.x)
				if d < 62.0 and g.strip.t >= g.strip.warn:
					await tap(fist, 2)
				else:
					await frames(1)
				return true
		"otto":                               # let him run
			if g.lane != null and is_instance_valid(g.lane):
				if g.lane.hot() and absf(p.position.y - g.lane.position.y) < 30.0:
					await _out_of(g.lane.position.y)
				elif not g.lane.hot() and absf(p.position.x - g.b.position.x) < 70.0:
					await _step_to(Vector2(p.position.x + 40.0 * signf(p.position.x - g.b.position.x), p.position.y))
				else:
					steer(Vector2.ZERO)
					await frames(2)
				return true
		"jett":                               # off the bar, in the middle, where she hangs low
			if g.strip != null and is_instance_valid(g.strip):
				if not await _step_to(Vector2(640, g.strip.position.y), Vector2(14, 5)):
					return true
				await _look_to(g.b.position.x)
				if g.strip.hot() and p.state in ["idle", "walk", "run"] and absf(g.b.position.x - p.position.x) < 112.0 and absf(g.b.position.x - p.position.x) > 50.0:
					await tap("jump", 2)
					await frames(3)
					await tap("kick", 2)
					await frames(14)
				else:
					await frames(1)
				return true
			if g.hangs:
				await frames(2)
				return true
		"kowal":                              # not where the red ring is
			if g.ring != null and is_instance_valid(g.ring) and not g.ring.over_now:
				if g.ring.hot() or g.ring.lock > g.ring.warn - g.ring.t - 4:
					if absf(p.position.y - g.ring.position.y) < 26.0 and absf(p.position.x - g.ring.position.x) < 52.0:
						act("run", true)
						steer(Vector2(1 if p.position.x < 640.0 else -1, 1 if g.ring.position.y < 281.0 else -1))
						await frames(2)
						return true
				steer(Vector2.ZERO)
				await frames(2)
				return enemies().filter(func(e): return not (e is Boss)).is_empty()
		"mae":                                # she winds up: out of her lane
			if g.trick_on and absf(p.position.y - g.b.position.y) < 34.0 and absf(p.position.x - g.b.position.x) < 170.0:
				await _out_of(g.b.position.y)
				return true
			if g.trick_on:
				steer(Vector2.ZERO)
				await frames(2)
				return true
		"birdie":                             # catch
			if g.lane != null and is_instance_valid(g.lane):
				var y2: float = g.lane.position.y
				if absf(p.position.x - g.b.position.x) < 130.0 and g.sent == 0 and not (g.barrel != null and is_instance_valid(g.barrel) and g.barrel.position.distance_to(p.position) < 90.0):
					await _step_to(Vector2(400 if g.b.position.x > 640.0 else 880, y2))
					return true
				if p.state != "guard" and not await _step_to(Vector2(p.position.x, y2), Vector2(20, 5)):
					return true
				await _look_to(g.b.position.x)
				act("guard", true)
				await frames(3)
				return true
			if g.ring != null and is_instance_valid(g.ring) and absf(p.position.x - g.ring.position.x) < 76.0:
				act("run", true)
				steer(Vector2(1 if p.position.x < 640.0 else -1, 0))
				await frames(2)
				return true
			if g.carries and g.left > 0:
				await brawl(fist, func(): return w.top_menu() != null or not t.fighting(), 12)
				return true
	return false

## One of the tricks that have a name, on this one.
func trick_at(e: Enemy, trick: String) -> void:
	var p := nico()
	var from := Engine.get_physics_frames()
	var far := trick in ["DROPKICK", "RUNNING PUNCH"]
	var air := trick in ["FLYING KICK", "FLYING FIST"]
	while is_instance_valid(e) and not e.dead and Engine.get_physics_frames() - from < 150 and is_instance_valid(p) and After.parts.bigtop.fighting() and not p.state in ["knockdown", "getup", "hurt"]:
		var d := e.position - p.position
		var side := signf(d.x) if d.x != 0.0 else float(p.facing)
		if absf(d.y) > 8.0:
			steer(Vector2(0.0 if absf(d.x) < 90.0 else side, signf(d.y)))
			await frames(2)
			continue
		if far:
			if absf(d.x) < 62.0 and p.state != "run":                 # a run-up
				steer(Vector2(-side if absf(p.position.x - side * 60.0 - 640.0) < 280.0 else side, 0))
				act("run", true)
				await frames(3)
				if absf(p.position.x - 640.0) > 270.0:
					break
				continue
			act("run", true)
			steer(Vector2(side, 0))
			await frames(2)
			if p.state == "run" and absf(e.position.x - p.position.x) < 52.0:
				await tap("kick" if trick == "DROPKICK" else "punch", 2)
				act("run", false)
				steer(Vector2.ZERO)
				await frames(16)
				return
			continue
		if air:
			if absf(d.x) < 24.0 or absf(d.x) > 64.0:
				steer(Vector2(-side if absf(d.x) < 24.0 else side, 0))
				await frames(2)
				if absf(d.x) >= 24.0 or absf(p.position.x - 640.0) < 280.0:
					continue
			await _look_to(e.position.x)
			steer(Vector2(side, 0))
			await tap("jump", 2)
			await frames(7)
			await tap("kick" if trick == "FLYING KICK" else "punch", 2)
			steer(Vector2.ZERO)
			await until(func(): return not is_instance_valid(p) or p.z <= 0.0, 50)
			return
		if absf(d.x) > 27.0:
			steer(Vector2(side, 0))
			await frames(1)
			continue
		steer(Vector2.ZERO)
		await _look_to(e.position.x)
		match trick:
			"KICK":
				await tap("kick", 2)
				await frames(12)
			"ROUNDHOUSE":
				for i in 2:
					await tap("punch", 2)
					await frames(5)
				await tap("kick", 2)
				await frames(12)
			_:
				for i in 3:
					await tap("punch", 2)
					await frames(5)
				await frames(6)
		return
	act("run", false)
	steer(Vector2.ZERO)
	await frames(1)

## Somebody who lies there or sees stars is picked up and thrown over the nearer curb, or into the others.
func _over_the_curb(foes: Array) -> void:
	var p := nico()
	var t: Node = After.parts.bigtop
	var side := -1.0 if p.position.x < 640.0 else 1.0
	var edge := 344.0 if side < 0.0 else 936.0
	if p.carried_actor != null:
		if absf(edge - p.position.x) > 120.0:
			steer(Vector2(side, 0))
			await frames(2)
			return
		await _look_to(edge)
		await tap("interact", 3)
		await frames(10)
		return
	if await _lift(foes):
		return
	var best: Enemy = null
	for e in foes:
		if best == null or absf(e.position.x - 640.0) > absf(best.position.x - 640.0):
			best = e
	if best == null:
		await frames(2)
		return
	side = -1.0 if best.position.x < 640.0 else 1.0
	if (best.position.x - p.position.x) * side < 4.0:                     # to his inner side first
		await _step_to(Vector2(best.position.x - side * 46.0, best.position.y + (18.0 if best.position.y < 281.0 else -18.0)), Vector2(8, 30))
		return
	if absf(best.position.x - (344.0 if side < 0.0 else 936.0)) < 110.0:
		await trick_at(best, ["DROPKICK", "COMBO"][_next_trick % 2])
		_next_trick += 1
	else:
		await trick_at(best, "COMBO")
	await frames(1)
	if not t.fighting():
		return

func _lift(foes: Array) -> bool:
	for e in foes:
		if e.liftable and not e is Boss and (e.state == "dizzy" or e.lying) and e.position.distance_to(nico().position) < 90.0:
			for i in 24:
				if not is_instance_valid(e) or not (e.state == "dizzy" or e.lying) or nico() == null or await _step_to(e.position + Vector2(0, 2), Vector2(14, 6)):
					break
			if room().find_context(nico()).get("type", "") == "enemy":
				await tap("interact", 3)
				await frames(6)
				return true
	return false

func _throw_one(men: Array) -> bool:
	var p := nico()
	if p.carried_actor != null:
		var west := men.filter(func(e): return e != p.carried_actor and e.position.x < p.position.x and absf(e.position.y - p.position.y) < 20.0).size()
		var east := men.filter(func(e): return e != p.carried_actor and e.position.x > p.position.x and absf(e.position.y - p.position.y) < 20.0).size()
		await _look_to(p.position.x + (100.0 if east >= west else -100.0))
		await tap("interact", 3)
		await frames(10)
		return true
	return await _lift(men)

# ---------------------------------------------------------------- Line 4
## The door he takes for the lamp he is after; -1 = any.
const BEHIND := {"sx_lost5": ["lost"], "sx_lost10": ["lost"], "sx_asleep": ["hush", "lastcall"], "sx_records": ["phone"], "sx_depth6": ["tea", "phone", "box", "lost"], "sx_through": ["tea", "phone", "box"]}
func door_for(id: String, ids: Array) -> int:
	var good: Array = BEHIND.get(id, [])
	if id.begins_with("ah_letter_"):
		var post: Array = After.parts.line.ever().get("post", [])
		good = ["mail"] + ["senior", "hush", "lost", "tea"].filter(func(x): return not x in post)
	for x in good:
		if x in ids:
			return ids.find(x)
	return -1

## The evening against the clock: whoever has the little clock over his head. True = there is one, and he was at him for a moment.
func at_the_clock(stop: Node) -> bool:
	if stop == null or stop.get("rows") == null or nico() == null:
		return false
	for r in stop.rows:
		if r.state in ["man", "doing"] and r.man is Enemy and is_instance_valid(r.man) and not r.man.dead:
			var e: Enemy = r.man
			var d := e.position - nico().position
			if absf(d.x) < 30.0 and absf(d.y) < 9.0:
				await _look_to(e.position.x)
				await tap(fist, 2)
			else:
				act("run", absf(d.x) > 60.0)
				steer(Vector2(0.0 if absf(d.x) < 22.0 else signf(d.x), 0.0 if absf(d.y) < 5.0 else signf(d.y)))
				await frames(2)
			act("run", false)
			return true
	return false

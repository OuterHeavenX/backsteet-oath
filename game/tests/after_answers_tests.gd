extends "res://tests/after_base.gd"
## Everything that looks as if it could be used answers to a button. Nothing here is a list of things written by hand: each part goes into a
## room in some state, walks over the whole floor he can get to, notes what the game would offer him there (room.find_context), and compares it
## with what there is to be seen: people who can be spoken to, things to look at, doors, offers and gold rings. Then it stands before each of
## them and presses the real button; within two seconds something has to happen that would not have happened by itself.
##   ONLY=streets1 ROOMS=oq_kettle,cm_gate      only these rooms        SAY=1      prints every thing and what its answer was

const PARTS := ["words", "streets1", "streets2", "streets3", "streets4", "streets5", "streets6",
	"calls_a", "calls_p", "calls_k", "odd_a", "odd_p", "odd_k", "hats", "stops1_a", "stops1_p", "stops1_k", "stops2_a", "stops2_p", "stops2_k", "stops_day",
	"wed1", "wed2", "wed3", "wed4", "wed5", "wed6", "mail", "roof", "patrol", "landing", "tent_open", "tent1", "tent2", "salt", "canal", "kettle", "sea", "day1", "day2", "scenes", "again", "glass"]

const STEP := Vector2(6, 4)
const ANSWER := 120                     # ticks: two seconds
var tell := OS.get_environment("SAY") != ""

## Each evening begins with a book of its own, and nothing of the last one still runs.
func evening(id: String, spawn: String, opts: Dictionary = {}) -> void:
	_job_away()
	await super(id, spawn, opts.duplicate(true))

# ---------------------------------------------------------------- what is there
## Every place he can walk to from where he stands.
func _floor() -> Array:
	var r := room()
	var p := nico()
	var hw := p.half_w * 0.7
	var lo := Vector2(r.edge_west() + 7.0 + hw, r.walk_top)
	var hi := Vector2(r.edge_east() - 7.0 - hw, r.walk_bot)
	var from := Vector2(clampf(p.position.x, lo.x, hi.x), clampf(p.position.y, lo.y, hi.y))
	var seen := {Vector2i.ZERO: true}
	var todo: Array = [Vector2i.ZERO]
	var out: Array = []
	while not todo.is_empty():
		var c: Vector2i = todo.pop_back()
		var here := from + Vector2(c) * STEP
		out.append(Vector2(here.x, lo.y if absf(here.y - lo.y) < STEP.y else hi.y if absf(here.y - hi.y) < STEP.y else here.y))
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + d
			if seen.has(n):
				continue
			seen[n] = true
			var at := from + Vector2(n) * STEP
			if absf(at.y - lo.y) < STEP.y or absf(at.y - hi.y) < STEP.y:      # the last step goes up to the wall itself
				at.y = lo.y if absf(at.y - lo.y) < STEP.y else hi.y
			if at.x >= lo.x and at.x <= hi.x and at.y >= lo.y and at.y <= hi.y and not r._blocked_box(at.x, at.y, hw, p):
				todo.append(n)
	return out

## A name for what the button would take, the same one after the room was entered again.
func _key(ctx: Dictionary) -> String:
	match str(ctx.get("type", "")):
		"offer": return "offer:" + str(ctx.offer.id)
		"door": return "door:%s@%d" % [ctx.door.to, ctx.door.x]
		"npc": return _name_of(ctx.node)
		"prop": return "lift:" + str(ctx.node.type)
		"pickup": return "weapon:" + str(ctx.node.weapon_id)
		"enemy": return "enemy"
		"light": return "light:%d" % ctx.node.position.x
	return ""

func _name_of(n: Node) -> String:
	if n is NPC:
		return "npc:" + n.npc_id
	return "bus" if n.type == "bus_stop" else "look:%s@%d" % [GameState.pick(n.talk, ""), n.position.x]

## What the game offers him: {name: [places]}. He is only put there and asked; nothing moves meanwhile.
func _prompts(places: Array) -> Dictionary:
	var p := nico()
	var was := p.position
	var out := {}
	for at in places:
		p.position = at
		var k := _key(room().find_context(p))
		if k != "":
			if not out.has(k):
				out[k] = []
			out[k].append(at)
	p.position = was
	return out

## What a player sees and takes for something to use: {name: where it is}.
func _looks() -> Dictionary:
	var r := room()
	var out := {}
	for n in r.npcs:
		if is_instance_valid(n) and n.talkable and not n.dead and n.is_visible_in_tree() and (n.on_job or not r.closed):
			out[_name_of(n)] = n.position
	for pr in r.props:
		if not r.closed and is_instance_valid(pr) and (pr.type == "bus_stop" or pr.can_use()):
			out[_name_of(pr)] = pr.position
	for d in r.data.get("doors", []):
		if not r.closed and not (d.has("hide_if") and GameState.check(d.hide_if)):
			out["door:%s@%d" % [d.to, d.x]] = Vector2(float(d.x), r.walk_top)
	for o in r.offers:
		if not o.at is Node2D or is_instance_valid(o.at):
			out["offer:" + str(o.id)] = o.at.position if o.at is Node2D else o.at
	return out

## The gold rings on the ground, without the one he wears himself and those of weapons and crates, which come and go with his hands.
func _rings(n: Node = null, out: Array = []) -> Array:
	if n == null:
		n = room()
	for c in n.get_children():
		if c is Actor or c is Pickup or c is WorkLight or c is Prop and c.liftable:
			continue
		if (c is CombatMarks.Zone or c is CombatMarks.Ring) and c.is_visible_in_tree() and c.col.is_equal_approx(Color(CombatMarks.USE_COL, c.col.a)):
			if c is CombatMarks.Ring or c.amount > 0.0:
				out.append(room().to_local(c.global_position))
		_rings(c, out)
	return out

# ---------------------------------------------------------------- what happens
## Everything an answer can show in. `loud` = the sounds that have begun, too.
func _state() -> Dictionary:
	var r := room()
	if r == null:
		return {"room": 0}
	var toasts: Array = w.hud.toast_box.get_children().map(func(c): return str(c.get_meta("said", ["?"])[0]))
	var g: Dictionary = GameState.to_dict()
	var s := {"room": r.get_instance_id(), "box": w.dialogue.active, "scene": r.cutscene, "menu": w.menus.size(), "toast": toasts, "hint": w.hud.hint_label.text,
		"bubble": r.bubbles.filter(func(b): return is_instance_valid(b)).map(func(b): return b.get_instance_id()), "offers": r.offers.map(func(o): return "%s %s" % [o.id, o.word]), "going": w.transitioning,
		"job": After.job, "word": r.fx_root.get_children().filter(func(f): return f.has_meta("words")).map(func(f): return f.get_instance_id()), "held": nico().held, "calm": str(nico().calm), "people": r.npcs.size(), "things": r.things.size(), "props": r.props.size(), "arms": nico().carried_actor != null,
		"story": hash(g.story), "after": hash(g.after), "player": hash([g.player.cash, g.player.bag, g.player.key_items, g.player.food]), "exits": r.exits_locked}
	var on := {}
	for p in Audio._pool:
		if p.playing:
			on[str(p.get_meta("id", ""))] = true
	s["sound"] = on.keys()
	return s

## The sounds a fist or a boot makes in any case.
func _air(id: Variant) -> bool:
	return ["whiff", "whoosh", "swing", "punch", "kick", "step", "grunt", "hya", "cloth"].any(func(x): return x in str(id))

func _changed(a: Dictionary, b: Dictionary) -> Array:
	var out: Array = []
	for k in a:
		if k in ["toast", "bubble", "word", "sound"]:     # only what is new: that an old one goes is no answer
			if b.has(k) and b[k].any(func(x): return not x in a[k] and not (k == "sound" and _air(x))):
				out.append(k)
		elif not b.has(k) or str(b[k]) != str(a[k]):
			out.append(k)
	return out

var _last := ""
var pressed := true                     # has the last _press() pressed at all?
var _film: Array = []                  # the first ticks of the last press: what could stand between the button and the answer

func _in_reach(k: String) -> bool:
	return _key(room().find_context(nico())) == k and nico().state in ["idle", "walk", "run"]

## Presses `button` where he stands and says what changed within two seconds that does not change by itself. [] = nothing answered.
## With `what` he presses only if that is still in reach and he stands on his feet: a passer-by may have walked on in the meantime, and
## somebody may have struck him down.
func _press(button: String, what := "") -> Array:
	var was_auto := auto_dialogue
	auto_dialogue = false
	Audio.unlocked = true
	var before := _state()
	_last = "%s in %s" % [_key(room().find_context(nico())), room().room_id]
	var idle := {}
	for i in 24:
		await frames(1)
		for k in _changed(before, _state()):
			idle[k] = true
	if room() != null and get_tree().paused:            # something came up by itself just now: read it, and then press
		if tell:
			print("NOTE by itself: %s" % [w.top_menu().get_script().resource_path.get_file() if w.top_menu() != null else "a pause"])
		auto_dialogue = was_auto
		await _settle(room())
		await frames(14)                                # (a press that closed a menu does not count in the street)
		auto_dialogue = false
		idle.clear()
	pressed = room() != null and nico() != null and (what == "" or _in_reach(what))
	if not pressed:
		auto_dialogue = was_auto
		return []
	before = _state()
	var got := {}
	_film = []
	act(button, true)
	for i in ANSWER:
		await frames(1)
		if i < 12 and nico() != null:
			_film.append("%s%s, lock %d, buffer %s, at %s%s" % [nico().state, "" if nico().control_enabled else " without the stick", nico().input_lock, nico().buf, _key(room().find_context(nico())), ", busy" if Story.busy else ""])
		if i == 3:
			act(button, false)
		for k in _changed(before, _state()):
			if not idle.has(k) or k in ["toast", "bubble", "word"]:
				got[k] = true
		if got.keys().any(func(k): return k != "sound") and i > 6:
			break
	act(button, false)
	auto_dialogue = was_auto
	return got.keys()

## Whatever has begun is brought to its end: boxes read, menus closed. False = this room is not what it was, enter it again.
func _settle(r: Room) -> bool:
	for i in 30:
		if not is_instance_valid(w) or room() == null:
			await frames(10)
			continue
		if i > 3 and not enemies().is_empty():               # a scene with somebody in it who has to be beaten first
			kill_all()
		if i == 12 and tell:
			print("NOTE last pressed: %s" % _last)
			print("NOTE not settled in %s: busy %s, scene %s, box %s, black %s, moving %s, menu %s, up %s" % [room().room_id, Story.busy, room().cutscene, w.dialogue.active, SceneFlow.is_black(), w.transitioning,
				w.top_menu(), w.ui_layer.get_children().filter(func(c): return c.visible).map(func(c): return c.get_script().resource_path.get_file() if c.get_script() != null else str(c.name))])
		for c in w.ui_layer.get_children():                 # the letter in his hands, and a line to sign
			if c is LetterCard:
				c.turn_over()
			elif c is SignField:
				c.by_himself()
		if w.top_menu() != null:
			w.top_menu().close()
			await frames(4)
			continue
		if await until(func(): return w.top_menu() != null or room() != r or room() != null and nico() != null and not Story.busy and not room().cutscene and not w.dialogue.active and not SceneFlow.is_black(), 240) and w.top_menu() == null:
			break
	await until(func(): return room() != null and not w.transitioning and not SceneFlow.is_black(), 900)      # a door he has gone through: only on the other side can he go back
	if room() != r:
		await quiet_moment(900)                             # what waits for him over there is heard out as well
	return is_instance_valid(w) and room() == r and is_instance_valid(r) and After.job == null and nico().control_enabled and not r.exits_locked and nico().calm.is_empty()

## A scene that is due begins a moment after he has come in: only when nothing has begun for a while is he on his own.
func _calm() -> void:
	var still := 0
	for i in 40:
		var r := room()
		await _settle(r)
		still = 0
		while still < 150 and room() == r and r != null and not Story.busy and not r.cutscene and not w.dialogue.active and w.top_menu() == null and nico().control_enabled:
			await frames(1)
			still += 1
		if still >= 150:
			return
		await frames(5)
	print("NOTE no rest in %s" % (room().room_id if room() != null else "?"))

# ---------------------------------------------------------------- one room in one state
## `enter` puts him there (again and again, for whatever was pressed may have changed everything). `buttons`: which button for which name.
func _walk_through(what: String, enter: Callable) -> void:
	await enter.call()
	await _calm()
	var prompts := _prompts(_floor())
	var looks := _looks()
	if tell:
		print("NOTE %s: %d prompts, %d looks, %d ms" % [what, prompts.size(), looks.size(), Time.get_ticks_msec()])
	var silent: Array = []
	for k in looks:
		if not prompts.has(k):
			var before := prompts.keys().filter(func(o): return o.get_slice(":", 0) in ["offer", "npc"] and prompts[o].any(func(p): return p.distance_to(looks[k] + Vector2(0, 12)) < 16.0))
			if str(k).begins_with("door:"):
				before = before.filter(func(o): return o.begins_with("offer:"))
			if str(k).get_slice(":", 0) in ["look", "door"] and not before.is_empty():      # somebody sits just there, or something waits: that comes first
				print("NOTE %s: %s stands behind %s" % [what, k, before])
				continue
			silent.append("%s at %s" % [k, looks[k].round()])
	for d in room().data.get("doors", []):                  # whoever walks up to the middle of a door gets in, whoever else stands about
		var k := "door:%s@%d" % [d.to, d.x]
		if prompts.has(k) and not prompts[k].any(func(p): return absf(p.x - float(d.x)) <= 5.0):
			silent.append("the middle of " + k)
	check(silent.is_empty(), "%s: nothing to press before %s" % [what, ", ".join(silent)])
	_ring_check(what, prompts)
	var clean := true
	for k in prompts:
		if not clean or not is_instance_valid(w) or room() == null:
			await enter.call()
			await _calm()
		clean = await _one(what, k, prompts[k])

func _ring_check(what: String, prompts: Dictionary) -> void:
	for at in _rings():
		var near := false
		for k in prompts:
			near = near or not str(k).begins_with("lift:") and prompts[k].any(func(p): return absf(p.x - at.x) < 34.0 and absf(p.y - at.y) < 34.0)
		check(near, "%s: the gold ring at %s has no button" % [what, at.round()])

const GONE := ["gone"]

## He presses `button` for `k`. Whoever has walked on in the meantime he goes after, and when somebody has struck him down he gets up first.
## [] = it was in reach, he stood on his feet, and nothing answered; GONE = it is not there any more, or something else has begun.
func _reach(k: String, button: String, places: Array) -> Array:
	var r := room()
	for i in 6:
		var got := await _press(button, k)
		if pressed:
			return got
		if room() != r or Story.busy or room().cutscene or w.dialogue.active or w.top_menu() != null:
			return GONE
		await until(func(): return nico() == null or nico().state in ["idle", "walk", "run"], 240)
		if room() != r or nico() == null:
			return GONE
		if _in_reach(k):
			continue
		var them := room().npcs.filter(func(n): return is_instance_valid(n) and _name_of(n) == k)
		if them.is_empty() and k.begins_with("npc:"):
			return GONE
		nico().position = places[0] if them.is_empty() else room().clamp_ground(them[0].position + Vector2(18, 2))
	return GONE

## One of them: he stands in the middle of the places where it answers, and presses. True = the room is as it was.
func _one(what: String, k: String, places: Array, button: String = "interact") -> bool:
	if k == "enemy":
		return true
	if nico().held != "":
		nico().drop_weapon()
		await frames(2)
	var sum := Vector2.ZERO
	for p in places:
		sum += p
	sum /= places.size()
	places.sort_custom(func(a, b): return a.distance_squared_to(sum) < b.distance_squared_to(sum))
	var there := false
	for p in [places[0], places[places.size() / 2], places[-1]]:
		nico().position = p
		await frames(3)
		if room().cutscene or Story.busy or w.dialogue.active:      # a scene that waited for him just here
			await _calm()
			nico().position = p
			await frames(3)
		there = _key(room().find_context(nico())) == k
		if there:
			break
	if not there and k.begins_with("npc:"):          # he walks about: go after him
		for n in room().npcs:
			for dx in [-24.0, 24.0]:
				if not there and is_instance_valid(n) and _name_of(n) == k:
					nico().position = Vector2(n.position.x + dx, clampf(n.position.y + 2.0, room().walk_top + 1.0, room().walk_bot - 1.0))
					there = _key(room().find_context(nico())) == k
	if not there:
		if tell:
			print("NOTE %s: %s is gone; at %s there is '%s', closed %s, scene %s, job %s, people %s" % [what, k, nico().position.round(), _key(room().find_context(nico())), room().closed, room().cutscene, After.job, room().npcs.map(func(n): return n.npc_id if is_instance_valid(n) else "?")])
		return true                            # it left while the others were tried; the next one enters again
	var label := nico().current_context_text()
	check(label != "" and nico().context_short() != "", "%s: %s says what the button does" % [what, k])
	var r := room()
	var got := await _reach(k, button, places)
	if got == GONE:
		return true
	check(not got.is_empty(), "%s: %s answers to %s (%s)" % [what, k, button, label])
	if got.is_empty():
		print("NOTE nothing: paused %s tick %d lock %d buf %s mode %s, " % [get_tree().paused, nico().tickc, nico().input_lock, nico().buf, _mode(k)], "busy %s, scene %s, moving %s, cd %d, job %s, state %s, calm %s, input %s, hint '%s', offers %s, key %s, black %s" % [Story.busy, room().cutscene, w.transitioning, room().transition_cd, After.job, nico().state, nico().calm, nico().control_enabled,
			w.hud.hint_label.text, room().offers.size(), _key(room().find_context(nico())), SceneFlow.is_black()])
		print("NOTE nothing, tick by tick: ", _film)
	if tell or got == ["sound"]:
		print("NOTE %s: %s [%s] -> %s  %d ms" % [what, k, label, got, Time.get_ticks_msec()])
	var clean := await _settle(r)
	for i in 2:                                 # whoever has said his sentence says it again, or the next one
		if not clean or got.is_empty() or not k.begins_with("npc:") or nico().held != "" or _key(room().find_context(nico())) != k:
			break
		await frames(20)
		if _key(room().find_context(nico())) == k:
			got = await _reach(k, button, places)
			if got == GONE or got.is_empty() and Story.busy:      # he has walked on, or what he has begun with his words goes on (Big Mo's Cup)
				break
			if got.is_empty():
				print("NOTE nothing, again: paused %s tick %d lock %d %s busy %s: " % [get_tree().paused, nico().tickc, nico().input_lock, _mode(k), Story.busy], _film)
			check(not got.is_empty(), "%s: %s answers to %s for the %s time" % [what, k, button, ["second", "third"][i]])
			clean = await _settle(r)
	return clean

# ---------------------------------------------------------------- something runs: a call, a bout, a ride, a scene that hands him the stick
var been := {}                         # every room he crawled through
var met := {}                          # every offer that was pressed in this part, with the button: a thing of each family is asked for at the end

## For `ticks` he plays along: whatever offers itself is pressed with `button` as soon as it can be reached, each offer once for every word
## it has; every gold ring needs an offer, or something has to happen when he steps into it. Between that nobody who fights stays on his feet
## for long, and he walks about. `on` = it still runs.
func _crawl(what: String, button: String, ticks: int, on: Callable, fell := true) -> void:
	var done := {}
	var rings := {}
	var tries := 0
	var t := 0
	var west := false
	while t < ticks and is_instance_valid(w) and room() != null and on.call():
		if w.top_menu() != null or nico() == null or w.transitioning or room().cutscene or w.dialogue.active or not nico().control_enabled:
			if w.top_menu() is CardBoard and not w.top_menu().cards.is_empty():      # which record goes on: the first
				w.top_menu()._born = -9999
				w.top_menu()._choose(str(w.top_menu().cards[0].info.id))
				await frames(10)
				continue
			if w.top_menu() != null:
				if tell:
					print("NOTE %s: crawled %d ticks up to a menu: %s" % [what, t, w.top_menu().get_script().resource_path.get_file()])
				return
			await frames(5)
			t += 5
			continue
		been[room().room_id] = true
		var todo: Dictionary = {}
		for o in room().offers:
			var id := "%s/%s" % [_family(str(o.id)), o.word]
			if not done.has(id) and (not o.at is Node2D or is_instance_valid(o.at)):
				todo = o
				break
		if not todo.is_empty():
			var id := "%s/%s" % [_family(str(todo.id)), todo.word]
			done[id] = int(done.get(id, 0)) + 1
			steer(Vector2.ZERO)
			var at: Vector2 = todo.at.position if todo.at is Node2D else todo.at
			var places := _floor().filter(func(q): return absf(at.x - q.x) <= todo.reach.x and absf(at.y - q.y) <= todo.reach.y)
			check(not places.is_empty(), "%s: he can get to %s at %s" % [what, id, at.round()])
			if places.is_empty():
				continue
			# as somebody would who wants to touch it: beside it or in front of it, turned to it
			if not todo.at is Player:
				var want := at + Vector2(-20.0 if at.x > nico().position.x else 20.0, 8.0)
				places.sort_custom(func(a, b): return a.distance_squared_to(want) < b.distance_squared_to(want))
				if nico().calm.get("speed", 1.0) != 0.0:
					nico().position = places[0]
					if absf(at.x - places[0].x) > 2.0:
						nico().facing = 1 if at.x > places[0].x else -1
				await frames(2)
			if not room().offers.any(func(o): return o.id == todo.id):
				done.erase(id)
				t += 2
				continue
			var ctx := room().find_context(nico())
			if str(ctx.get("type", "")) != "offer" and tries < 4:       # in a fight he does not always stay where he is put
				tries += 1
				done.erase(id)
				continue
			check(str(ctx.get("type", "")) == "offer" and nico().context_short() != "", "%s: %s has a prompt (%s)" % [what, id, ctx.get("type", "nothing")])
			var was_job: Variant = After.job
			var got := await _press(button)
			if got.is_empty() and button != "interact" and tries < 4 and room().offers.any(func(o): return _family(str(o.id)) == _family(str(todo.id))):
				tries += 1                          # in the middle of a fight a blow may go astray
				done.erase(id)
				continue
			tries = 0
			if button == "interact" or not _family(str(todo.id)) in WORDS:
				check(not got.is_empty() or After.job != was_job, "%s: %s answers to %s" % [what, id, button])
			met["%s %s" % [button, id]] = true
			if tell:
				print("NOTE %s: %s by %s -> %s" % [what, id, button, got])
			t += 30
			continue
		for at in _rings():
			var id := Vector2i(at / 40.0)
			var near: bool = room().offers.any(func(o): return (not o.at is Node2D or is_instance_valid(o.at)) and (o.at.position if o.at is Node2D else o.at).distance_to(at) < 60.0 or o.reach.x > 900.0)
			if near or rings.has(id):
				continue
			rings[id] = true
			steer(Vector2.ZERO)
			var been := false
			var a := _state()
			nico().position = room().clamp_ground(at)
			for i in 480:                          # (at the turnstile the next passenger is a few steps off)
				if i > 30 and been:
					break
				await frames(1)
				been = been or not _changed(a, _state()).is_empty() or room().offers.any(func(o): return true)
			if not been and room() != null and room().get_instance_id() == a.room and _rings().any(func(q): return q.distance_to(at) < 12.0):
				var got := await _press(button)
				got.erase("sound")
				been = not got.is_empty() or not _rings().any(func(q): return q.distance_to(at) < 12.0)
			check(been, "%s: the gold ring at %s says nothing, whatever he does" % [what, at.round()])
			t += 60
		if fell and t % 90 < 6:
			if enemies().any(func(e): return e.min_hp > 0 or e is Boss):      # somebody who does not fall but sits down: in earnest
				await brawl("punch", func(): return room() == null or enemies().is_empty() or not on.call() or not room().offers.is_empty(), 240)
				t += 80
			else:
				kill_all()
		steer(Vector2(-1 if west else 1, 0))
		await frames(6)
		t += 6
		if nico() != null and (nico().position.x < room().edge_west() + 30.0 or nico().position.x > room().edge_east() - 30.0):
			west = nico().position.x > room().edge_east() - 30.0
	steer(Vector2.ZERO)
	if tell:
		print("NOTE %s: crawled %d of %d ticks, still on: %s, offers %s, rings %s, foes %d" % [what, t, ticks, on.call(), room().offers.map(func(o): return o.word) if room() != null else [], rings.keys(), enemies().size() if room() != null else 0])

## What only ACTION says, because PUNCH and KICK have to go on being blows: he sets down what he carries (and need not), and he tells somebody
## who walks to wait or to come (who does so by himself).
const WORDS := ["armful", "walker", "bt_star"]      # (at the gold star a kick is a kick: the bout goes on around him)

## "thing:28127" and "thing:991" are the same family, and so are the taps of five sleepers.
func _family(id: String) -> String:
	var res := id.get_slice(":", 0)
	while res != "" and res[-1] in "0123456789":
		res = res.left(-1)
	return res

func _asked(what: String, button: String, families: Array) -> void:
	for f in families:
		check(met.keys().any(func(k): return k.begins_with("%s %s/" % [button, f])), "%s: %s was pressed with %s" % [what, f, button])

func _call(id: String, button: String, ticks: int) -> void:
	var c: Node = After.parts.calls
	if await ring(id) == null:
		check(false, "%s: the call begins" % id)
		return
	await _crawl(id, button, ticks, func(): return After.job == c and c.state == "call")

func _job_away() -> void:
	steer(Vector2.ZERO)
	if After.job != null:
		After.drop()

const CALLS := {"clear": "nc_oq_first", "shutter": "nc_oq_suds", "paint": "nc_oq_court", "chase": "nc_oq_tuba", "duel": "nc_oq_benny", "dark": "nc_cm_boats", "walk": "nc_oq_sleep",
	"carry": "nc_oq_cake", "haul": "nc_cm_stall"}
func _calls_with(button: String) -> void:
	for kind in CALLS:
		_job_away()
		await evening("oq_kettle", "x:700", {"lamps": 20})
		await _call(CALLS[kind], button, 2400)
	_job_away()
func _calls_a() -> void: await _calls_with("interact")
func _calls_p() -> void: await _calls_with("punch")
func _calls_k() -> void: await _calls_with("kick")

const ODD := ["nc_odd_cat", "nc_odd_fourteen", "nc_odd_window", "nc_odd_reception", "nc_odd_ida", "nc_odd_stars", "nc_odd_nothing", "nc_odd_toll", "nc_odd_dog", "nc_odd_glove", "nc_odd_harold", "nc_odd_hopscotch"]
func _odd_with(button: String) -> void:
	for id in ODD:
		_job_away()
		await evening("oq_kettle", "x:700", {"lamps": 20})
		await _call(id, button, 2400)
	_job_away()
func _odd_a() -> void: await _odd_with("interact")
func _odd_p() -> void: await _odd_with("punch")
func _odd_k() -> void: await _odd_with("kick")

const HATS := ["nc_hat_oq", "nc_hat_cm", "nc_hat_iy", "nc_hat_nm", "nc_hat_ul", "nc_hat_fr", "nc_hat_bw", "nc_hat_up"]
func _hats() -> void:
	for i in HATS.size():
		_job_away()
		await evening("oq_kettle", "x:700", {"lamps": 20})
		await _call(HATS[i], ["interact", "punch", "kick"][i % 3], 900)
	_job_away()

func _stops_with(button: String, ids: Array) -> void:
	for id in ids:
		if not _only.is_empty() and not id in _only:
			continue
		_job_away()
		await evening("sx_landing", "x:900", {"lamps": 20})
		var s := await stop_at(id)
		await _crawl("stop " + id, button, 2400, func(): return After.job != null and After.parts.line.stop == s and is_instance_valid(s))
	_job_away()
var _only: Array = OS.get_environment("IDS").split(",", false)
const STOPS1 := ["check", "gate", "trunks", "lost", "phone", "tea", "dark", "box", "tide", "mail"]
const STOPS2 := ["hush", "car", "express", "senior", "choir", "cake", "whale", "moles", "lastcall", "drill"]
func _stops1_a() -> void: await _stops_with("interact", STOPS1)
func _stops1_p() -> void: await _stops_with("punch", STOPS1)
func _stops1_k() -> void: await _stops_with("kick", STOPS1)
func _stops2_a() -> void: await _stops_with("interact", STOPS2)
func _stops2_p() -> void: await _stops_with("punch", STOPS2)
func _stops2_k() -> void: await _stops_with("kick", STOPS2)

# ---------------------------------------------------------------- the town when its story is over
## Whatever has a word before it knows whom to call or what to say, in every room, whether he can be there tonight or not.
func _words() -> void:
	var n := 0
	for id in Content.rooms:
		for pr in Content.rooms[id].get("props", []):
			var t: Variant = pr.get("talk")
			for row in (t if t is Array else [t]):
				var say := str(row) if row is String else (str(row.get("say", "")) if row is Dictionary else (str(row[-1]) if row is Array else ""))
				if say == "":
					continue
				n += 1
				var rows: Array = Content.looks.get(say, [])
				check(Story.use_of(say).is_valid() or not rows.is_empty() or Content.dialogue.has(say), "%s: the thing at %s says something (%s)" % [id, pr.get("x"), say])
				check(not rows.any(func(l): return Content.characters.has(str(l[0]))), "%s: %s: the first of a row is when it is said, not who says it" % [id, say])
	for who in Content.npc_talk:                     # (nobody whose sentences all take turns: every other time he would be silent. The clerk stands in no street)
		var last: Dictionary = Content.npc_talk[who][-1]
		check(not last.get("turn", false) or who == "clerk", "%s has something to say when the others have had their turn" % who)
	check(n > 40, "words: %d things" % n)

func _streets(no: int, opts: Dictionary = {}, tag: String = "") -> void:
	var ids: Array = Content.rooms.keys()
	var only := OS.get_environment("ROOMS").split(",", false)
	for i in ids.size():
		if (i % 6 == no if only.is_empty() else ids[i] in only):
			var id: String = ids[i]
			if id == "ul_train" and tag != "":
				continue                       # only Otis takes him there, and what happens in it is a ride
			await _walk_through(id + tag, func():
				if tag == "":
					await evening(id, _spawn_of(id), opts)
					return
				await evening("int_canteen", "x:300", opts)
				for q in Content.quests:
					if not Quests.is_active(q):
						GameState.quests[q] = {"state": "done", "step": 0}
				await w.change_room(id, _spawn_of(id)))

func _spawn_of(id: String) -> String:
	return "x:%d" % int(float(Content.room(id).get("width", 640)) * 0.5)

func _streets1() -> void: await _streets(0)
func _streets2() -> void: await _streets(1)
func _streets3() -> void: await _streets(2)
func _streets4() -> void: await _streets(3)
func _streets5() -> void: await _streets(4)
func _streets6() -> void: await _streets(5)

# ---------------------------------------------------------------- the town in other hours
const DONE := {"list": 1, "fresh": 1, "card": 1, "phone": 2, "salt": 2, "canal": 1, "arthur": 2, "price": 1, "asked": 1, "off": 10, "drum": 8, "m25": 1, "m50": 1, "m75": 1, "home": 5, "opened": 4,
	"roof": 1, "wed": 1, "day": 7, "reply": 2, "tent": 1, "abel": 2, "hatch": 2, "plaque": 1, "bench": 1}
const OPEN := ["postgame_welcomed", "act4_welcomed", "calls_told", "tess_roof_done", "bt_open", "bt_met", "sx_lift", "sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open", "sx_kettle_seen",
	"sx_kettle_open", "sx_sea_seen", "sx_sea_open", "sx_hatch", "sx_day", "rescued_gus"]
func _later(lamps: int, story: Dictionary = {}, more: Dictionary = {}) -> Dictionary:
	var b := DONE.duplicate()
	b.merge(story, true)
	var after := {"story": b, "line_ever": {"services": 31, "seen": Content.after.line.stops.keys(), "lost": ["runner", "groom"], "depth": 9}, "calls": {"won": 30, "shows": 6, "taken": 31}}
	after.merge(more, true)
	return {"lamps": lamps, "level": 24, "after": after, "flags": OPEN + range(1, 13).map(func(i): return "ah_letter_%d" % i)}
func _wed1() -> void: await _streets(0, _later(100), " after the wedding")
func _wed2() -> void: await _streets(1, _later(100), " after the wedding")
func _wed3() -> void: await _streets(2, _later(100), " after the wedding")
func _wed4() -> void: await _streets(3, _later(100), " after the wedding")
func _wed5() -> void: await _streets(4, _later(100), " after the wedding")
func _wed6() -> void: await _streets(5, _later(100), " after the wedding")

## All twelve letters are in his bag, and nobody has theirs: wherever somebody waits he can be spoken to.
func _mail() -> void:
	for no in range(1, 13):
		var opts := _later(60, {"opened": 0, "wed": 0, "roof": 0, "day": 0, "asked": 0, "home": 1, "reply": 0, "found": no, "drum": 7, "off": 10})
		opts.flags = OPEN.filter(func(f): return f != "sx_day")
		var to: Array = []
		await _walk_through("letter %d" % no, func():
			await evening("int_canteen", "x:300", opts)
			for i in range(1, no + 1):
				After.parts.story.set_letter("found", i)
			for i in range(1, no):
				After.parts.story.set_letter("given", i)
			GameState.give_key("mailbag")
			for q in ["velvet1", "velvet2", "velvet3"]:      # (Mrs. Lind walks about on Velvet Street then, and used to have no time)
				GameState.quests[q] = {"state": "done", "step": 0}
			to.assign(After.parts.opening._where(no) if no < 12 else ["oq_kettle", 700])
			await w.change_room(str(to[0]), "x:%d" % (int(to[1]) - 60))
			if no < 12:
				var who := str(After.parts.opening._letter(no).npc) if no != 11 else "arthur"      # hers is asked about first
				await frames(30)
				if npc(who) == null:
					print("NOTE here are: %s" % [room().npcs.map(func(n): return n.npc_id)])
				check(npc(who) != null and npc(who).talkable, "letter %d: %s is in %s, and has time" % [no, who, to[0]])
			else:
				check(room().offers.any(func(o): return o.id == "letter12"), "letter 12: he can knock"))

func _roof() -> void:
	for id in ["int_records", "oq_roof", "oq_kettle", "int_diner", "bw_steps", "ul_vault", "sx_landing"]:
		await _walk_through(id + ", the evening of the roof", func(): await evening(id, _spawn_of(id), _later(100, {"roof": 0, "wed": 0})))

## Somebody hangs about, and nobody lets him out: whoever has a prompt still has something to say.
func _patrol() -> void:
	for id in ["oq_kettle", "cm_gate", "iy_spur", "nm_marquee", "fr_pumpstation", "bw_midway", "up_plaza"]:
		await _walk_through(id + ", a patrol about", func():
			await evening(id, _spawn_of(id), {"lamps": 20})
			for i in 2:
				var e := room().spawn_enemy("rats_brawler", Vector2(room().width - 60.0 - 30.0 * i, 280), {"tier": 1})
				e.hold = true
			room().lock_exits(true))

func _landing() -> void:
	for n in [0, 1, 5, 10, 20]:
		var ever := {"services": n, "seen": ["check", "gate", "tea"], "lost": ["runner", "groom", "mime"].slice(0, n / 4), "depth": n / 3, "bag": n}
		await _walk_through("landing, %d services" % n, func(): await evening("sx_landing", "x:500", {"lamps": 28, "after": {"line_ever": ever}, "flags": ["sx_lift", "calls_told"] + ["sx_salt_seen", "sx_salt_open", "sx_canal_seen",
			"sx_canal_open", "sx_kettle_seen"].slice(0, n / 3)}))

# ---------------------------------------------------------------- the tent
func _tent_open() -> void:
	for won in [0, 3, 8]:
		var flags: Array = range(1, won + 1).map(func(i): return "bt_%da" % i)
		await _walk_through("the tent, %d evenings" % won, func(): await evening("bw_bigtop", "x:800", {"lamps": 20 + won, "flags": ["bt_open", "bt_met"] + flags, "after": {"bigtop": {"done": range(1, won + 1)}}}))

func _bouts(list: Array) -> void:
	for no in list:
		for from in [0, 2]:
			_job_away()
			await evening("bw_bigtop", "x:900", {"lamps": 28, "flags": ["bt_open", "bt_met"]})
			var t := await curtain_up(no, from)
			await _crawl("evening %d%s" % [no, ", its guest" if from == 2 else ""], ["interact", "punch", "kick"][(no + from) % 3], 1500, func(): return After.job == t and t.state != "")
	_job_away()
func _tent1() -> void: await _bouts([1, 2, 3, 4])
func _tent2() -> void: await _bouts([5, 6, 7, 8])

# ---------------------------------------------------------------- the stations, from the first blow to the tube
func _station(where: String, flags: Array, story: Dictionary) -> void:
	for button in ["interact", "punch", "kick"]:
		_job_away()
		var b := {"list": 1, "card": 1, "phone": 1, "salt": 2, "off": 10, "m25": 1, "m50": 1, "m75": 1}
		b.merge(story, true)
		await evening("sx_landing", "x:500", {"level": 22, "lamps": 28, "after": {"line_ever": {"services": 4, "seen": ["check"]}, "line": {}, "story": b},
			"flags": ["sx_lift", "act4_welcomed", "calls_told", "bt_open", "bt_met"] + flags + [where + "_seen"]})
		var l: Node = After.parts.line
		l.begin(where, 0)
		await _crawl("%s by %s" % [where, button], button, 16000, func(): return After.job == l and not at_doors())
		check(been.has(where), "%s: he was there (%s)" % [where, been.keys()])
		been.clear()
		check(met.keys().any(func(k): return k.begins_with(button)) or where in ["sx_salt", "sx_sea"], "%s: something was there for %s" % [where, button])
		if tell:
			print("NOTE %s %s: %s, step %s" % [where, button, met.keys(), l.step])
		met.clear()
	_job_away()
func _salt() -> void: await _station("sx_salt", [], {})
func _canal() -> void: await _station("sx_canal", ["sx_mail_wait", "sx_salt_seen", "sx_salt_open"], {})
func _kettle() -> void: await _station("sx_kettle", ["sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open"], {"canal": 1})
func _sea() -> void: await _station("sx_sea", ["sx_salt_seen", "sx_salt_open", "sx_canal_seen", "sx_canal_open", "sx_kettle_seen", "sx_kettle_open", "sx_hatch"], {"canal": 1, "drum": 7})

## The stops as they are when the line runs by day: people with tickets instead of a barrier.
func _stops_day() -> void:
	for i in 20:
		var id: String = (STOPS1 + STOPS2)[i]
		if id in ["phone", "tea", "box", "choir", "cake", "lastcall"] or not _only.is_empty() and not id in _only:
			continue
		_job_away()
		await evening("sx_landing", "x:900", {"lamps": 20, "flags": OPEN})
		var s := await stop_at(id)
		await _crawl("stop %s by day" % id, ["interact", "punch", "kick"][i % 3], 1500, func(): return After.job != null and After.parts.line.stop == s and is_instance_valid(s))
	_job_away()

# ---------------------------------------------------------------- Opening Day, and scenes that hand him the stick
func _saturday(steps: Array) -> void:
	for step in steps:
		_job_away()
		var o: Node = After.parts.opening
		var opts := _later(60, {"opened": 0, "wed": 0, "roof": 0, "day": 0, "drum": 7, "home": 1, "reply": 0, "abel": 2 if step >= 3 else 0})
		opts.flags = opts.flags.filter(func(f): return f != "sx_day")
		await evening("int_records", "x:300", opts)
		RoomVisuals.asked = o.ASKED.duplicate()
		await quiet_moment()
		check(After.start(o), "saturday %d begins" % step)
		After.parts.story.book().erase("opened")          # (that it is written down at all means that the day is over)
		After.parts.story.book()["day"] = step
		o._day()
		await _crawl("saturday %d" % step, ["interact", "punch", "kick"][step % 3], 3600, func(): return After.job == o and int(After.parts.story.book().get("day", 0)) <= step)
	_job_away()
func _day1() -> void: await _saturday([1, 2, 3])
func _day2() -> void: await _saturday([4, 5, 6])

const SCENES := [["ul_vault", {"card": 1, "phone": 0}, ""], ["int_records", {"off": 4, "drum": 0, "arthur": 0}, "line3"], ["bw_bigtop", {"drum": 5, "opened": 0}, "ah_drum6"], ["sx_kettle", {"canal": 1}, ""],
	["sx_canal", {}, ""], ["oq_roof", {"off": 10, "roof": 0, "wed": 0, "opened": 4}, "ah_roof"], ["oq_roof", {"roof": 1, "wed": 0, "opened": 4}, "ah_wed"]]
func _scenes() -> void:
	for row in SCENES:
		for button in ["interact", "punch", "kick"]:
			_job_away()
			var b := {"list": 1, "card": 1, "phone": 1, "salt": 2, "off": 10, "m25": 1, "m50": 1, "m75": 1}
			b.merge(row[1], true)
			var flags := OPEN.filter(func(f): return not f in ["sx_hatch", "sx_day"]) + (["sx_mail_wait"] if row[0] == "sx_canal" else [])
			await evening("int_canteen", "x:300", {"lamps": 100 if row[0] == "oq_roof" else 28, "after": {"story": b, "calls": {"won": 9}}, "flags": flags})
			await w.change_room(row[0], _spawn_of(row[0]))
			await frames(40)
			var begun: String = row[2]
			if begun.begins_with("ah_") and not Story.busy and room().room_id == row[0]:
				After.on_event(room(), begun)
			await _crawl("%s, %s" % [row[0], row[2]], button, 2400, func(): return true)
	print("NOTE scenes: ", met.keys())

# ---------------------------------------------------------------- what was repaired
## Whatever cannot be done just now has no word on the button.
func _again() -> void:
	await evening("sx_landing", "x:900", {"lamps": 20})
	var s = await stop_at("box")
	check(s.showing and room().offers.is_empty(), "levers: while she shows the row they are hers")
	check(await until(func(): return not s.showing, 900) and room().offers.size() == 3, "levers: then there are three")
	for i in 3:                                   # wrong on purpose
		if s.row[0] != i:
			nico().position = room().clamp_ground(s.levers[i].thing.position + Vector2(-12, 12))
			await frames(2)
			await tap("interact")
			break
	await frames(2)
	check(s.wrong == 1 and room().offers.is_empty(), "levers: a wrong one, and she shows it again: no word (%d, %s)" % [s.wrong, s.showing])
	_job_away()
	await evening("fr_pumpstation", "x:900", {"lamps": 20})
	await ring("nc_hat_fr")
	var word := func(): return room().offers.filter(func(o): return o.word == Act4Part.short("hat pull"))
	check(await until(func(): return not word.call().is_empty(), 1800), "gate lever: it offers itself in the fight")
	var at: Vector2 = word.call()[0].at.position
	for i in 20:                                  # the corporal has something against it
		await until(func(): return not word.call().is_empty() and nico().can_act(), 900)
		await put(at.x - 14.0, at.y + 10.0)
		await tap("interact")
		if word.call().is_empty():
			break
	check(word.call().is_empty(), "gate lever: once pulled there is no word on it")
	check(await until(func(): return not word.call().is_empty(), 1500), "gate lever: until it can be pulled again")
	_job_away()

## With a finger on the glass: the ACTION button carries the word and does it, and so do PUNCH and KICK. One thing of each family.
func _finger(action: String) -> void:
	for down in [true, false]:
		var b: Dictionary = w.touch.buttons.filter(func(x): return x.action == action)[0]
		var e := InputEventScreenTouch.new()
		e.index = 1
		e.pressed = down
		e.position = b.pos
		w.touch._input(e)
		await frames(3)

func _glass() -> void:
	Settings.touch_controls = "on"
	InputPrompts.kind = "touch"
	InputPrompts.set_process_input(false)
	await evening("oq_kettle", "x:700", {"lamps": 20})
	await _calm()
	w.touch._refresh_active()
	await frames(4)
	var seen := _prompts(_floor())
	for k in seen:                                 # an open street: ACTION alone
		var kind := str(k).get_slice(":", 0)
		if kind in ["npc", "door", "bus", "look", "lift", "weapon"] and not met.has("glass " + kind):
			met["glass " + kind] = true
			nico().position = seen[k][seen[k].size() / 2]
			await frames(12)
			if _key(room().find_context(nico())) != k:
				continue
			check(w.touch.action_live and w.touch.action_label == nico().context_short(), "glass: %s: the button says %s" % [k, w.touch.action_label])
			auto_dialogue = false
			var a := _state()
			await _finger("interact")
			check(not _changed(a, _state()).is_empty(), "glass: %s answers" % k)
			auto_dialogue = true
			var r := room()
			if not await _settle(r) or nico().held != "":
				await evening("oq_kettle", "x:700", {"lamps": 20})
				await _calm()
				w.touch._refresh_active()
	for action in ["interact", "punch", "kick"]:    # a closed one: all three
		for row in [["phone", "stop"], ["tea", "stop"], ["cake", "stop"], ["lastcall", "stop"], ["nc_cm_boats", "call"], ["nc_odd_cat", "call"], ["nc_cm_stall", "call"]]:
			if OS.get_environment("IDS") != "" and not row[0] in OS.get_environment("IDS").split(","):
				continue
			_job_away()
			await evening("sx_landing" if row[1] == "stop" else "oq_kettle", "x:700", {"lamps": 20})
			if row[1] == "stop":
				await stop_at(row[0])
			else:
				await ring(row[0])
			w.touch._refresh_active()
			var t := 0
			while t < 1800 and (room().offers.is_empty() or not nico().control_enabled or nico().input_lock > 0 or w.dialogue.active):
				if t % 60 == 0:
					kill_all()
				await frames(6)
				t += 6
			if room().offers.is_empty():
				check(false, "glass: %s offers something" % row[0])
				continue
			var o: Dictionary = room().offers[0]
			var p: Vector2 = o.at.position if o.at is Node2D else o.at
			if not o.at is Player:
				nico().position = room().clamp_ground(p + Vector2(-minf(40.0, o.reach.x * 0.5), 8.0))
				nico().facing = 1
			await until(func(): return w.touch.action_live or room() == null, 60)
			check(w.touch.action_label == str(o.word), "glass: %s: the word %s is on the button (%s)" % [row[0], o.word, w.touch.action_label])
			var a := _state()
			await _finger(action)
			var got := await until(func(): return not _changed(a, _state()).is_empty(), ANSWER)
			if not got:
				print("NOTE glass: %s: %s, action %s, control %s, touch shown %s, active %s, calm %s, lock %s, offers %s, lit %s" % [row[0], action, w.touch.action_live, nico().control_enabled, w.touch.visible, w.touch.active, nico().calm, nico().input_lock, room().offers.map(func(q): return q.id), After.parts.line.stop.get("cake")])
			check(got, "glass: %s: %s with a finger on %s" % [row[0], o.word, action])
	_job_away()

func _mode(k: String) -> String:
	for n in room().npcs:
		if is_instance_valid(n) and _name_of(n) == k:
			return "%s %s %s" % [n.mode, n.position.round(), nico().position.round()]
	return ""

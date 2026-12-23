class_name LineRecords
extends RefCounted
## THE RECORDS OF A SERVICE (docs/AFTER_HOURS.md, Line 4): one at the start, one behind every TELEPHONE; at most three play, the newest
## is the one he hears through the tunnel. The rows (what stands on the label, what it does, which track plays) are own.records.
##
##   var id: String = await line.records.choose("start")     three to choose from; it is on, heard and announced when this returns, "" = none
##   line.has_record("rain")                                 is it on (and not used up)?
##   line.records.spent["mother"] = true                     works once in a service
##   line.records.deal(seed)                                 the hands of this service come out of this number (0 = by chance)
##   line.records.track()                                    for plays() of the service: the newest one's song, "" = the room's own
##   line.records.speak()                                    behind black, after every change of room: the song through the loudspeaker
##   line.records.coins_more(2)                              LANDLORDS: how much more a door pays that pays so many coins
##   line.records.heals_fully()                              KETTLE STREET: a station gives back everything
##   line.records.state(), restore(d)                        for the saved service: what is on, what is used up
##   line.records.heard.connect(func(id, count): ..)         one is on for the first time ever; the ids lie in line_ever.heard
##
## The service calls begin_stop(stop), tick(), end_stop() and end_service(), and asks knocked_out() before it lets him lie.
##
## What a record does hangs on a few hooks of the engine that carry anything: Player.boost (feet, blows, throws, what he is dealt, how
## hard a landing blow is, whether he stays up), Room.trick (a blow of his has landed), Room.floored (somebody goes down), Room.warn_mult,
## dry and hushed. All of it is gone after end_service(); without a record nobody pays for it. Whatever a record does it also shows: a
## word, and its little disc at the top jumps.

signal heard(id: String, count: int)

const FIRST_HAND := ["insomnia", "breakfasts", "arguments"]      # the very first three: each is felt with the first fight
const NOT_BOTH := ["divorce", "mother"]
const RARE := 0.2                    # how often a rare one is among the three
const TEXT := Color(1.0, 0.86, 0.35)

var line: AfterPart
var on: Array = []                   # ids, the newest last
var spent: Dictionary = {}           # used up: they stay on the pile, but do nothing any more
var had: Array = []                  # those that come only once in a service and have come
var stop: LineStop = null
var discs: Discs = null              # the little discs at the top right
var glow: Glow = null
var told := {}                       # which of them have done something in this service, and how often
var _seed := 0
var _hands := 0
var _room: Node = null
var _speaking := false
var _clock := {}                     # ticks until the tuba, the small voice and the next word of a kind
var _struck := {}                    # FIRST FLAT: who has had his first blow
var _last := [0, -1]                 # the last blow that was counted: whom, when
var _raw := 0.0                      # how hard it was
var _blows := 0
var _row := 0                        # ONE MORE: so many without a pause ..
var _row_t := 0                      # .. and so many ticks until the row breaks
var _beaten := 0
var _falling: Array = []             # CHA-CHA: [ticks, whom, direction]
var _listening := {}                 # whom a record has made stand still: fighter -> ticks
var _hush := 0
var _sat := false                    # UNCLES: this stop's fall is spent
var _guest: Enemy = null             # WEDDINGS: he has changed sides
var _asked := false                  # KETTLE STREET: they have had their caps off in this stop
var _boxes: Array = []               # NIGHT TRAMS: the hatboxes that lie there

# ---------------------------------------------------------------- the pile
func rows() -> Dictionary:
	return line.own().get("records", {})

func has(id: String) -> bool:
	return id in on and not spent.has(id)

func num(id: String, key: String, fallback: float = 0.0) -> float:
	return float(rows().get(id, {}).get("num", {}).get(key, fallback))

func deal(number: int) -> void:
	_seed = number
	_hands = 0

func state() -> Dictionary:
	return {"on": on.duplicate(), "spent": spent.keys(), "had": had.duplicate(), "seed": _seed, "hands": _hands}

func restore(d: Dictionary) -> void:
	end_service()
	on = Array(d.get("on", [])).filter(func(id): return rows().has(id))
	for id in d.get("spent", []):
		spent[id] = true
	had = Array(d.get("had", [])).duplicate()
	_seed = int(d.get("seed", 0))
	_hands = int(d.get("hands", 0))
	_show_discs()

## Up to `count` that may lie on the table now: never what plays or was used up, never both of NOT_BOTH, one he has never heard as long
## as there is one, and seldom the rare one.
func offer(count: int = 3) -> Array:
	var ever: Array = line.book("line_ever").get("heard", [])
	if ever.is_empty() and on.is_empty() and count <= FIRST_HAND.size():
		return FIRST_HAND.slice(0, count)
	var rng := RandomNumberGenerator.new()
	if _seed != 0:
		rng.seed = hash([_seed, _hands])
	var pool: Array = rows().keys().filter(func(id): return not id in on and not spent.has(id) and not id in had and GameState.check(str(rows()[id].get("req", ""))))
	pool = pool.filter(func(id): return not rows()[id].get("rare", false) or rng.randf() < RARE)
	for i in range(pool.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var x = pool[i]
		pool[i] = pool[j]
		pool[j] = x
	for i in pool.size():                       # the first he has not heard comes to the top
		if not pool[i] in ever:
			pool.push_front(pool.pop_at(i))
			break
	var hand: Array = []
	for id in pool:
		if hand.size() < count and not (id in NOT_BOTH and hand.any(func(h): return h in NOT_BOTH)):
			hand.append(id)
	return hand

## `how`: "start" or "phone".
func choose(how: String) -> String:
	var hand := offer()
	_hands += 1
	if hand.is_empty() or line.world == null:
		return ""
	var ever: Array = line.book("line_ever").get("heard", [])
	var out: String = on[0] if on.size() >= _most() else ""
	var cards: Array = []
	for id in hand:
		var c := {"id": id, "head": "%s   %s" % [rows()[id].letter, rows()[id].shelf], "note": "", "tag": "" if id in ever else Act4Part.short("rec new")}
		if how == "phone" and out != "":
			c["note"] = Act4Part.short("rec out", rows()[out].shelf)
		cards.append(c)
	var id: String = await CardBoard.ask(line.world, {"title": "Kettle Street After Dark", "sub": Act4Part.short("sx_hint_record"), "cards": cards, "draw": _draw_card})
	if id != "" and _there():
		put_on(id)
		await _needle_down(id)
	return id

## A card from the middle: the disc, the title, whose it is, and in yellow what it does.
func _draw_card(c: Control, info: Dictionary, r: Rect2) -> void:
	var row: Dictionary = rows()[info.id]
	var d := minf(56.0, r.size.y * 0.42)
	c.draw_texture_rect(SpriteLib.icon(row.disc), Rect2(r.position, Vector2(d, d)), false)
	var x := r.position.x + d + 8.0
	var w := r.end.x - x
	if str(info.tag) != "":
		c.draw_string(UIKit.font_bold, Vector2(x, r.position.y + 10.0), info.tag, HORIZONTAL_ALIGNMENT_RIGHT, w, SheetKit.fs(9.0), UIKit.MUSTARD)
	c.draw_multiline_string(UIKit.font_small, Vector2(x, r.position.y + 23.0), str(row.by), HORIZONTAL_ALIGNMENT_LEFT, w, SheetKit.snug(UIKit.font_small, str(row.by), w, 9.0, 4, d - 8.0), 4, UIKit.DIM)
	var y := r.position.y + d + 14.0
	var title := "\"%s\"" % row.title
	c.draw_multiline_string(UIKit.font_bold, Vector2(r.position.x, y), title, HORIZONTAL_ALIGNMENT_LEFT, r.size.x, SheetKit.snug(UIKit.font_bold, title, r.size.x, 10.0, 2, 28.0), 2, UIKit.CREAM)
	c.draw_line(Vector2(r.position.x, y + 20.0), Vector2(r.end.x, y + 20.0), Color(1, 1, 1, 0.10), 1.0)
	var does := str(row.does)
	c.draw_multiline_string(UIKit.font_bold, Vector2(r.position.x, y + 36.0), does, HORIZONTAL_ALIGNMENT_LEFT, r.size.x, SheetKit.snug(UIKit.font_bold, does, r.size.x, 11.0, 5, c.size.y - 30.0 - y - 36.0), 5,
		UIKit.MUSTARD.lightened(0.25))

func _most() -> int:
	return int(line.num("record", "most", 3.0))

func put_on(id: String) -> void:
	on.erase(id)
	on.append(id)
	if rows().get(id, {}).get("once", false) and not id in had:
		had.append(id)
	while on.size() > _most():
		on.pop_front()
	var ever: Dictionary = line.book("line_ever")
	var list: Array = ever.get("heard", [])
	if not id in list:
		ever["heard"] = list + [id]
		heard.emit(id, list.size() + 1)
	_lay()
	_show_discs(id)

## The song changes behind black, and only then she says what it is.
func _needle_down(id: String) -> void:
	await line.dark(true, 0.2)
	if not _there():
		return
	speak()
	await line.dark(false, 0.3)
	if _there():
		line.captions(line.world.room, "rec_" + id)

func track() -> String:
	return str(rows()[on[-1]].plays[0]) if not on.is_empty() else ""

func speak() -> void:
	if on.is_empty():
		return
	var p: Array = rows()[on[-1]].plays
	Audio.loudspeaker(str(p[0]), float(p[1]))
	_speaking = true

func coins_more(coins: int) -> int:
	return int(num("landlords", "coins", 1.0)) if coins > 0 and has("landlords") else 0

func heals_fully() -> bool:
	return has("kettle")

# ---------------------------------------------------------------- on and off
func _there() -> bool:
	return line != null and line.world != null and is_instance_valid(line.world) and is_instance_valid(line.world.room)

## What is on lies in his hands and on the floor of the room; called again whenever that changes, and after everything was cleared away.
func _lay() -> void:
	if not _there() or stop == null or line.world.room.player == null:
		return
	var room: Node = line.world.room
	if room != _room:
		_leave_room()
		_room = room
		room.trick.connect(_on_trick)
		room.floored.connect(_on_floored)
		room.spared.connect(_on_spared)
	var b := {}
	if ["divorce", "firstflat", "onemore", "arguments"].any(has):
		b["blow"] = _blow
	if has("uncles"):
		b["firm"] = _firm
	for k in [["insomnia", "pace", "speed"], ["dancing", "quick", "quick"], ["trams", "far", "far"], ["rain", "hurt", "power"]]:
		if has(k[0]):
			b[k[1]] = num(k[0], k[2], 1.0)
	b["records"] = true
	room.player.boost = b
	room.warn_mult = num("evenings", "warn", 1.5) if has("evenings") else 1.0
	room.dry = has("rain")

func _leave_room() -> void:
	if _room != null and is_instance_valid(_room):
		_room.trick.disconnect(_on_trick)
		_room.floored.disconnect(_on_floored)
		_room.spared.disconnect(_on_spared)
		_room.warn_mult = 1.0
		_room.dry = false
		_room.hushed = false
		if is_instance_valid(_room.player):
			_room.player.boost = {}
			_room.player._ahead = 0.0
	_room = null

func begin_stop(s: LineStop) -> void:
	end_stop()
	stop = s
	_struck = {}
	_row = 0
	_row_t = 0
	_sat = false
	_asked = false
	_hush = int(num("quiet", "ticks", 360.0))
	_clock = {"parades": 240, "microphone": 200}
	if on.is_empty():
		return
	_lay()
	_show_discs()
	var rest: bool = s.info().get("kind", "") == "rest"
	if has("trams") and not rest:
		for i in 2:
			var from: Vector2 = s.nico.position
			_boxes.append(_room.spawn_weapon_pickup("hatbox", _room.clamp_ground(from + Vector2(-46.0 - 34.0 * i, 12.0 - 26.0 * i)), 1, 26.0))
		_show("trams")
	if has("insomnia"):
		_say("insomnia", "WIDE AWAKE")
	elif has("landlords") and int(s.info().get("coins", 0)) > 0:
		_say("landlords", "THE FIRST OF THE MONTH")

func end_stop() -> void:
	if stop == null:
		return
	stop = null
	_release_all()
	_falling.clear()
	if _room != null and is_instance_valid(_room):
		if is_instance_valid(_guest) and _guest in _room.actors:
			_room.remove_actor(_guest)
		for b in _boxes:
			if is_instance_valid(b) and b in _room.pickups:
				_room.remove_pickup(b)
	_guest = null
	_boxes.clear()
	if is_instance_valid(glow):
		glow.want = false
	_leave_room()

func end_service() -> void:
	end_stop()
	on = []
	spent = {}
	had = []
	told = {}
	_blows = 0
	_beaten = 0
	_seed = 0
	_hands = 0
	for c in [discs, glow]:
		if is_instance_valid(c):
			c.queue_free()
	discs = null
	glow = null
	if _speaking:
		_speaking = false
		Audio.music_speed(1.0)
		if _there() and not line.world.transitioning:
			line.world.play_room_music(0.8)

# ---------------------------------------------------------------- every tick of a stop
func tick() -> void:
	if on.is_empty() or stop == null or not _there():
		return
	var room: Node = line.world.room
	if room != _room or room.player.boost.is_empty():
		_lay()
	for k in _clock:
		_clock[k] = int(_clock[k]) - 1
	if _row_t > 0:
		_row_t -= 1
		if _row_t == 0:
			_row = 0
	_fall_on()
	_listen_on()
	if has("quiet"):
		_quiet(room)
	if has("divorce"):
		_regrets(room.player)
	if has("evenings"):
		_no_hurry(room)
	if has("insomnia") and room.ticks % 9 == 0 and room.player.vel.length() > 130.0 and not room.player.is_airborne():
		room.spawn_fx("dust", room.player.position + Vector2(-room.player.facing * 8.0, 0), 0.0)
	if has("parades") and int(_clock.parades) <= 0:
		_tuba(room)
	if has("microphone") and int(_clock.microphone) <= 0:
		_small_voice(room)
	if has("kettle") and not _asked:
		_caps_off(room)

## Foes who are up and at it: nobody who only stands there or sleeps, nobody on the way out.
func _fighters(room: Node) -> Array:
	return room.actors.filter(func(a): return a is Enemy and a.team == Actor.TEAM_ENEMY and not a.dead and not a.hold and a.errand.is_empty() and a.is_hittable())

## Whoever sleeps through a fight sleeps through the records as well.
func _asleep(e: Enemy) -> bool:
	return "sleep" in [e.scripted_anim, e.rest_pose]

## Its word over his head (or at `at`), and its disc jumps.
func _say(id: String, text: String, at: Vector2 = Vector2.INF) -> void:
	var room: Node = line.world.room
	if at == Vector2.INF:                # long words stay on the screen when he stands at its edge
		at = room.player.position + Vector2(0, -66)
		at.x = clampf(at.x, room.cam_left() + 60.0, maxf(room.cam_left() + 60.0, room.cam_right() - 60.0))
	room.float_text(at, text, TEXT)
	_show(id)

## One large word above him that stays on the screen when he stands at its edge.
func _big(text: String, secs: float) -> void:
	var room: Node = line.world.room
	var at: Vector2 = room.player.position + Vector2(0, -108)
	at.x = clampf(at.x, room.cam_left() + 120.0, maxf(room.cam_left() + 120.0, room.cam_right() - 120.0))
	room.big_word(text, at, secs, TEXT, 22)

func _show(id: String) -> void:
	told[id] = int(told.get(id, 0)) + 1
	if is_instance_valid(discs):
		discs.jump(id)

func _mark(at: Vector2, kind: String, reach: float) -> void:
	var m := Mark.new()
	m.kind = kind
	m.reach = reach
	m.position = at
	m.z_index = -4 if kind == "ring" else 6
	_room.add_child(m)

# ---------------------------------------------------------------- a blow lands
## How hard it really is. An echo (somebody hit by a record) is as hard as it was.
func _blow(target: Actor, d: Dictionary, raw: float) -> float:
	if d.get("echo", false):
		return raw
	if has("firstflat") and not _struck.has(target.get_instance_id()):
		raw *= num("firstflat", "power", 3.0)
	if has("onemore"):
		raw *= 1.0 + minf(num("onemore", "most", 0.8), _row * num("onemore", "step", 0.04))
	if has("divorce") and _low(line.world.room.player):
		raw *= num("divorce", "power", 1.6)
	_raw = raw
	return raw

func _on_trick(what: String, target: Node, res: String, _floored: bool) -> void:
	if not target is Enemy or not res in ["hit", "armor"] or what == "return":
		return
	var id := target.get_instance_id()
	if _last[0] == id and _room.ticks - int(_last[1]) < 3:      # something thrown is reported twice
		return
	_last = [id, _room.ticks]
	if has("firstflat") and not _struck.has(id):
		_say("firstflat", "RENT!", target.position + Vector2(0, -62))
		_room.spawn_fx("hit_heavy", target.hit_point(), 0.0)
	_struck[id] = true
	if has("onemore"):
		_row += 1
		_row_t = int(num("onemore", "pause", 120.0))
		if _row % 5 == 0:
			_say("onemore", "ONE MORE! +%d%%" % int(100.0 * minf(num("onemore", "most", 0.8), _row * num("onemore", "step", 0.04))))
	if what == "thrown" and has("trams"):
		_say("trams", "LAST STOP!", target.position + Vector2(0, -62))
	if has("dancing"):
		_mark(target.position + Vector2(0, -50), "note", 1.0)
		_show("dancing")
	if has("weddings") and _guest == null:
		_change_sides(target)
	if has("arguments"):
		_blows += 1
		if _blows % int(num("arguments", "every", 4.0)) == 0:
			_for_the_room(target)

func _for_the_room(target: Enemy) -> void:
	var reach := num("arguments", "reach", 60.0)
	var p: Player = _room.player
	_mark(target.position, "ring", reach)
	_say("arguments", "AND ANOTHER THING!")
	for e in _room.actors.duplicate():
		if e is Enemy and e != target and not _asleep(e) and e.team == Actor.TEAM_ENEMY and not e.dead and e.position.distance_to(target.position) <= reach:
			e.receive_hit(p, {"power": 0.0, "kb": 90.0, "hitstun": 20, "hitstop": 0, "sfx": "punch_heavy", "echo": true}, _raw, 1 if e.position.x >= target.position.x else -1)

# ---------------------------------------------------------------- somebody goes down
func _on_floored(who: Enemy, by: Actor, _blow_: Dictionary) -> void:
	if who.team != Actor.TEAM_ENEMY:
		return
	var p: Player = _room.player
	if has("breakfasts") and p.hp > 0:
		var got := GameState.heal(maxi(1, int(round(p.max_hp * num("breakfasts", "heal", 0.03)))))
		p.hp = GameState.hp
		_say("breakfasts", "+%d  EGG" % got if got > 0 else "KEEP IT WARM")
		if got > 0:
			Audio.sfx("eat", -10.0)
	if has("chacha"):
		var reach := num("chacha", "reach", 34.0)
		var dir := 1 if by != null and is_instance_valid(by) and who.position.x >= by.position.x else -1
		for e in _room.actors:
			if e is Enemy and e != who and not _asleep(e) and e.team == Actor.TEAM_ENEMY and not e.is_boss and not e.dead and e.state != "knockdown" and e.position.distance_to(who.position) <= reach \
					and not _falling.any(func(f): return f[1] == e):
				_falling.append([7, e, dir])
	if has("sundays") and who.hp <= 0:
		_beaten += 1
		if _beaten % int(num("sundays", "every", 3.0)) == 1:           # the first one already: one wants to see it
			_room.spawn_heal(int(p.max_hp * num("sundays", "heal", 0.08)), who.position + Vector2(0, 10))
			_say("sundays", "PASS THE POTATOES", who.position + Vector2(0, -62))

func _fall_on() -> void:
	if _falling.is_empty():
		return
	for f in _falling.duplicate():
		f[0] = int(f[0]) - 1
		if int(f[0]) > 0:
			continue
		_falling.erase(f)
		var e = f[1]
		if not is_instance_valid(e) or e.dead or not e.is_hittable() or e.state == "knockdown":
			continue
		_say("chacha", "CHA!", e.position + Vector2(0, -60))
		e.receive_hit(_room.player, {"power": 0.0, "kb": 110.0, "launch": 110.0, "knockdown": true, "guard_break": true, "hitstop": 1, "sfx": "fall", "fx": "dust", "echo": true},
			_room.player.calc_raw({"power": 7.0}), int(f[2]))

func _on_spared(h: LaneHazard) -> void:
	_say("rain", "DRY.")
	Audio.sfx("splash" if h.wet else "whoosh", -6.0)
	_room.spawn_fx("splash", _room.player.position, 0.0)

# ---------------------------------------------------------------- he himself
func _firm() -> bool:
	if _sat:
		return false
	_sat = true
	_say("uncles", "UNCLE SITS.")
	Audio.sfx("ball_thud", -2.0)
	_mark(_room.player.position, "ring", 34.0)
	_room.player.invuln = maxi(_room.player.invuln, 30)
	return true

## He has gone down. True = a record has him on his feet again.
func knocked_out() -> bool:
	if not has("mother") or not _there():
		return false
	var room: Node = line.world.room
	var p: Player = room.player
	_say("mother", "")
	spent["mother"] = true
	p.get_up(roundi(p.max_hp * num("mother", "health", 0.5)))
	_big("IT'S PAST EIGHT!", 1.4)
	Audio.sfx("heal")
	_push_back(room, 90.0, 24)
	return true

func _low(p: Player) -> bool:
	return p.hp > 0 and p.hp < p.max_hp * num("divorce", "under", 0.4)

func _regrets(p: Player) -> void:
	var low := _low(p)
	if low and not is_instance_valid(glow):
		glow = Glow.new()
		line.world.hud.add_child(glow)
	if is_instance_valid(glow):
		if low and not glow.want:
			_say("divorce", "WITH REGRETS")
			Audio.sfx("charge", -8.0)
		glow.want = low

# ---------------------------------------------------------------- the whole room
## All of them stand still and look up, for so many ticks; whoever is hit is back at once.
func _listen(e: Enemy, ticks: int, pose: String) -> void:
	if e.state in ["idle", "walk", "run"] and not _listening.has(e):
		e._release_token()
		e.pending_attack = ""
		e.hold = true
		e.scripted_anim = pose if e.has_pose(pose) else ""
		_listening[e] = ticks

func _listen_on() -> void:
	for e in _listening.keys():
		if not is_instance_valid(e):
			_listening.erase(e)
			continue
		_listening[e] = int(_listening[e]) - 1
		if int(_listening[e]) <= 0 or not e.hold:
			_free(e)

func _free(e: Enemy) -> void:
	_listening.erase(e)
	e.hold = false
	if e.scripted_anim in ["look_up", "cap_off"]:
		e.scripted_anim = ""

func _release_all() -> void:
	for e in _listening.keys():
		if is_instance_valid(e):
			_free(e)
	_listening.clear()

## The six seconds begin when somebody means business, not while they still stand in a row.
func _quiet(room: Node) -> void:
	if _hush <= 0:
		return
	if not room.hushed:
		var men := _fighters(room)
		if men.is_empty():
			return
		room.hushed = true
		_big("SHHH.", 1.2)
		_show("quiet")
	if room.ticks % 20 == 0:
		for e in _fighters(room):
			if not e.is_boss:
				_listen(e, _hush, "look_up")
	_hush -= 1
	if _hush <= 0:
		room.hushed = false
		room.float_text(room.player.position + Vector2(0, -66), "BACK TO WORK.", TEXT)

func _no_hurry(room: Node) -> void:
	for h in room.lane_hazards:
		if not h.has_meta("slow"):
			h.set_meta("slow", true)
			if int(_clock.get("hurry", 0)) <= 0:
				_clock["hurry"] = 240
				_say("evenings", "NO HURRY.")

func _push_back(room: Node, reach: float, daze: int) -> void:
	var p: Player = room.player
	for e in _fighters(room):
		if e.position.distance_to(p.position) <= reach:
			e.receive_hit(p, {"power": 0.0, "kb": 250.0, "hitstun": daze, "hitstop": 0, "sfx": "whoosh", "unblockable": true, "echo": true}, 0.0, 1 if e.position.x >= p.position.x else -1)

func _tuba(room: Node) -> void:
	if _fighters(room).is_empty():
		return
	_clock["parades"] = int(num("parades", "every", 720.0))
	var reach := num("parades", "reach", 170.0)
	Audio.sfx("tuba_blat", 2.0)
	_mark(room.player.position, "ring", reach)
	_big("MIND THE TUBA!", 1.0)
	room.shake(3)
	_show("parades")
	_push_back(room, reach, int(num("parades", "daze", 60.0)))

func _small_voice(room: Node) -> void:
	var men := _fighters(room)
	if men.is_empty():
		return
	_clock["microphone"] = int(num("microphone", "every", 840.0))
	Audio.sfx("radio_static", -8.0, 0.0, 1.5)
	room.call_from(Vector2(room.cam_x, 104.0), "Testing. Good evening. It's me.", 2.0)
	_show("microphone")
	for e in men:
		if e.is_boss:
			e.receive_hit(room.player, {"power": 0.0, "kb": 0.0, "hitstun": 40, "hitstop": 0, "sfx": "whoosh", "unblockable": true, "echo": true}, 0.0, -e.facing)
		else:
			_listen(e, int(num("microphone", "daze", 120.0)), "look_up")

## Somebody has had enough of his own side: the smallest of those who are at it, never the last one, nor the one with the watch.
func _change_sides(struck: Node) -> void:
	var men := _fighters(_room).filter(func(e): return not e.is_boss and e != line.watch.keeper and e.wave_id == "")
	if men.size() < 2:
		return
	men.sort_custom(func(a, b): return a.max_hp < b.max_hp if a.max_hp != b.max_hp else a != struck and b == struck)
	var e: Enemy = men[0]
	_listening.erase(e)
	_room.on_enemy_defeated(e)             # for the stop he is out of it
	e._release_token()
	e.pending_attack = ""
	e.scripted_anim = ""
	e.team = Actor.TEAM_PLAYER
	e.ally = true
	e.max_hp = 9999
	e.hp = 9999
	e.power_mult *= 0.6
	e.aggression = 0.55
	e.target = null
	e.wear_hat("buttonhole")
	e.set_ring(CombatMarks.USE_COL, 0.6, 12.0)      # he is marked like Nico himself
	e.set_keyline(CombatMarks.KEY_COL, 0.5)
	_guest = e
	_room.call_out(e, "Somebody hold my cap.", 1.8)
	_room.spawn_fx("coin_sparkle", e.hit_point(), 0.0)
	_show("weddings")

func _caps_off(room: Node) -> void:
	var men := _fighters(room).filter(func(e): return not e.is_boss)
	if men.is_empty():
		return
	_asked = true
	for e in men:
		_listen(e, 110, "cap_off")
	_show("kettle")
	var home: Array = men.filter(func(e): return e != line.watch.keeper)
	if men.size() > 1 and not home.is_empty():
		var e: Enemy = home[-1]
		_listening.erase(e)
		e.lose_heart("I'll walk from here. Good night.")

# ---------------------------------------------------------------- what one sees of them
func _show_discs(fresh: String = "") -> void:
	if on.is_empty() or not _there() or line.world.hud == null:
		return
	if not is_instance_valid(discs):
		discs = Discs.new()
		line.world.hud.add_child(discs)
	discs.icons = on.map(func(id): return [id, SpriteLib.icon(str(rows()[id].disc)), spent.has(id)])
	discs.queue_redraw()
	if fresh != "":
		discs.jump(fresh)

## The pile at the top right, left of the pause button. The newest one turns and is the largest.
class Discs extends Control:
	var icons: Array = []              # [id, picture, used up]
	var _hit := {}
	var _a := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)

	func jump(id: String) -> void:
		_hit[id] = 1.0

	func _process(d: float) -> void:
		_a = fposmod(_a + d * 3.2, TAU)
		for id in _hit.keys():
			_hit[id] = float(_hit[id]) - d * 1.6
			if _hit[id] <= 0.0:
				_hit.erase(id)
		queue_redraw()

	func _draw() -> void:
		var x := size.x - 58.0
		for i in range(icons.size() - 1, -1, -1):
			var row: Array = icons[i]
			var newest := i == icons.size() - 1
			var k: float = _hit.get(row[0], 0.0)
			var r := (11.0 if newest else 8.5) * (1.0 + 0.45 * k)
			var at := Vector2(x, 18.0 - 3.0 * k)
			draw_circle(at + Vector2(0, 1.5), r + 1.5, Color(0.04, 0.03, 0.06, 0.65), true, -1.0, true)
			if k > 0.0:
				draw_circle(at, r + 4.0 * k, Color(UIKit.MUSTARD, 0.5 * k), true, -1.0, true)
			draw_set_transform(at, _a if newest and not row[2] else 0.0, Vector2.ONE)
			draw_texture_rect(row[1], Rect2(-r, -r, r * 2.0, r * 2.0), false, Color(1, 1, 1, 0.35 if row[2] else 1.0))
			draw_set_transform(Vector2.ZERO)
			x -= 25.0 if newest else 21.0

## DIVORCE: a warm edge round the screen while he is low.
class Glow extends Control:
	var want := false
	var _t := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)
		modulate.a = 0.0

	func _process(d: float) -> void:
		_t += d
		modulate.a = move_toward(modulate.a, 0.72 + 0.28 * sin(_t * 5.0) if want else 0.0, d * 2.5)
		visible = modulate.a > 0.01

	func _draw() -> void:
		var c := Color(0.95, 0.30, 0.16, 0.55)
		var o := Color(c, 0.0)
		var w := 46.0
		var s := size
		for q in [[Vector2.ZERO, Vector2(s.x, 0), Vector2(s.x, w), Vector2(0, w)], [Vector2(0, s.y), s, Vector2(s.x, s.y - w), Vector2(0, s.y - w)],
				[Vector2.ZERO, Vector2(0, s.y), Vector2(w, s.y), Vector2(w, 0)], [Vector2(s.x, 0), s, Vector2(s.x - w, s.y), Vector2(s.x - w, 0)]]:
			draw_polygon(PackedVector2Array(q), PackedColorArray([c, c, o, o]))

## A sign that something has reached so far (a ring on the ground), or that a blow had rhythm (a note).
class Mark extends Node2D:
	var kind := "ring"
	var reach := 60.0
	var _t := 0.0

	func _process(d: float) -> void:
		_t += d * (2.4 if kind == "ring" else 1.5)
		if _t >= 1.0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var a := 1.0 - _t
		if kind == "ring":
			var r := reach * (1.0 - pow(1.0 - _t, 2.0))
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.36))
			draw_arc(Vector2.ZERO, r, 0.0, TAU, 48, Color(CombatMarks.INK, 0.5 * a), 7.0, true)
			draw_arc(Vector2.ZERO, r, 0.0, TAU, 48, Color(TEXT, 0.95 * a), 4.0, true)
			return
		var at := Vector2(6.0 * sin(_t * 7.0), -26.0 * _t)
		for ink in [true, false]:
			var c := Color(CombatMarks.INK, a) if ink else Color(TEXT, a)
			var g := 1.4 if ink else 0.0
			draw_circle(at, 3.4 + g, c, true, -1.0, true)
			draw_line(at + Vector2(3.0, 0), at + Vector2(3.0, -12), c, 1.6 + g * 2.0, true)
			draw_line(at + Vector2(3.0, -12), at + Vector2(8.0, -8), c, 2.0 + g * 2.0, true)

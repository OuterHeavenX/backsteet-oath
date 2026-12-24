extends LinePlatform
## LAMPLIGHT PIER, the platform: by the timetable. And THE 6:15, the last guardian of the line: nobody hits a man of seventy-four, one
## makes his timetable late (docs/AFTER_HOURS.md; the design is 3_line.md 9, numbers in line.json own.num.arthur, words own.arthur).
##
## A board hangs over the platform (ui/line_flaps.gd): the clock and the next three rows. One minute is 300 ticks; the music "timetable" is
## made so that it is five seconds of it. A row is a table {time, id, state, man, mend, h}:
##   "wait"       it stands on the board
##   "man"        300 ticks before its time one of the staff is at its place, a little clock over his head fills with gold
##   "doing"      the mark lies on the floor: trolley, water, four men in step
##   "late"       he has been hit: one minute; he fights now, and Arthur does the job himself (`mend` ticks at the place)
##   "done"       it has happened           "cancelled"  the man lies on the floor before it could: one more minute
##
## Three ways to play it: `mode` "615" (Arthur has a quarter of an hour in hand; each minute lost puts out a lamp; at none he is late, and
## then the telephone rings HIM), "drill" (the guard's platform and arthur.gd: how late can they make him?), "room" (rush, dodgers and
## drill of the inspectors: two of the rows run as the rule of the room, nothing is counted).

const Things := preload("res://scripts/act4/date_things.gd")
const FROM := 345                # 5:45
const TILL := 375                # 6:15
const PHONE := 440.0
const Y := 232.0
const SPOT := {"LUGGAGE": 1500.0, "TEA": 620.0, "WINDOWS": 1160.0, "ROLL CALL": 1320.0, "LAMPS": 840.0, "RELIEF": 1000.0}
const MAN := {"LUGGAGE": "insp_blocker", "TEA": "insp_brawler", "WINDOWS": "insp_flanker", "ROLL CALL": "insp_blocker", "LAMPS": "insp_brawler", "RELIEF": "insp_flanker"}
const AT_WORK := {"LUGGAGE": "lift", "TEA": "offer", "WINDOWS": "look_up", "ROLL CALL": "salute", "LAMPS": "look_up", "RELIEF": "attention"}
const WEEKDAY := [[2, "LUGGAGE"], [4, "TEA"], [6, "WINDOWS"], [8, "LUGGAGE"], [10, "ROLL CALL"], [12, "RELIEF"]]
const RUSH := ["LAMPS", "LUGGAGE", "TEA", "WINDOWS", "ROLL CALL", "LUGGAGE", "RELIEF"]
const CREW := ["insp_brawler", "insp_flanker", "insp_blocker"]
const AGAIN := [2, 1]            # so much he has in hand at most after the first and the second call
const BACK := [15, 10]           # and so many minutes the clock goes back: 6:00, 6:05. The whole evening never lasts five of ours
const FIVE := 5

var mode := ""
var arthur := Stationmaster.new()
var boggs: NPC
var flaps: LineFlaps = null
var now := FROM
var sub := 0.0                   # ticks of this minute
var stopped := false             # the clock stands: he is on the telephone
var window := 0                  # ticks left in which they may strike
var rows: Array = []
var hand := 15
var full := 15
var late := 0                    # minutes lost so far
var best := 0
var phase := 1
var calls := 0                   # how often he has been on time at the telephone
var over := false
var ended := ""                  # "late" (no minute left, or not at the telephone), "drill"
var seats: Array = []            # those who sit at the wall and watch: NPC
var people: Array = []           # everybody else of ours: NPC
var log := {"late": 0, "cancelled": 0, "on time": 0, "asked": 0, "ticks": 0}
var _to_sit: Array = []          # [tick, x, sheet]
var _rush_i := 0
var _gap := 1
var _alone := 0
var _fallen := 0                 # men he has beaten and nobody has replaced yet
var _gate_was := Callable()
var _edge: EdgeMark
var _dark := 0
var _lamp: Node2D
var _tea := 0
var _shown: Array = []
var _spoke := -400
var _push := 0
var _push_to := 1.0
var _hint := 0
var _won := false

## The little clock over the head of the man at the next place: it fills with gold, and a gold ring lies at his feet.
class LittleClock extends Node2D:
	var who: Node2D
	var full := 0.0
	var _t := 0
	func tick() -> void:
		_t += 1
		if is_instance_valid(who):
			position = who.position + Vector2(0, 1)
		queue_redraw()
	func _draw() -> void:
		var pulse := 0.5 + 0.5 * sin(_t * (0.12 + 0.25 * full))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.36))
		draw_arc(Vector2.ZERO, 22.0, 0.0, TAU, 32, Color(CombatMarks.INK, 0.5), 5.0, true)
		draw_arc(Vector2.ZERO, 22.0, 0.0, TAU, 32, Color(CombatMarks.USE_COL, 0.65 + 0.35 * pulse), 3.0, true)
		draw_set_transform(Vector2.ZERO)
		var c := Vector2(0, -70.0 - 1.5 * pulse)
		draw_circle(c, 10.6, Color(CombatMarks.INK, 0.95), true, -1.0, true)
		draw_circle(c, 9.0, Color(0.97, 0.95, 0.88), true, -1.0, true)
		if full > 0.01:
			var pie := PackedVector2Array([c])
			for i in 25:
				var a := -PI * 0.5 + TAU * minf(full, 0.999) * i / 24.0
				pie.append(c + Vector2(cos(a), sin(a)) * 8.2)
			draw_colored_polygon(pie, Color(0.95, 0.70, 0.18))
		var h := -PI * 0.5 + TAU * full
		draw_line(c, c + Vector2(cos(h), sin(h)) * 7.4, Color(0.14, 0.10, 0.16), 1.8, true)
		draw_line(c, c + Vector2(0, -5.0), Color(0.14, 0.10, 0.16), 1.6, true)
		draw_rect(Rect2(c.x - 2.0, c.y - 13.4, 4.0, 3.0), Color(0.86, 0.66, 0.24))

## Four men in step, or the trolley: whatever a mark on the floor brings along. It moves with the front of the mark.
class Front extends Node2D:
	var h: LaneHazard
	var stop: LinePlatform
	var men: Array = []
	var cart: AfterThing
	var _step := 0
	func tick() -> void:
		if not is_instance_valid(h) or h.over_now:
			done()
			return
		var x := h.front_x()
		if is_instance_valid(cart):
			cart.position.x = maxf(x, h.position.x - h.half.x) if h.t > h.warn else h.position.x + h.half.x + 26.0 - 0.36 * h.t
			cart.position.y = h.position.y + 6.0 + (0.6 if h.t % 6 < 3 else 0.0)
		for i in men.size():
			if is_instance_valid(men[i]):
				men[i].position = Vector2((x if h.t > h.warn else h.position.x - h.half.x - 8.0) - 24.0 * i, h.position.y + 4.0)
				men[i].scripted_anim = "walk" if h.t > h.warn else "attention"
				men[i].visible = men[i].position.x > h.position.x - h.half.x - 60.0
		if h.t > h.warn and not men.is_empty():
			_step += 1
			if _step % 26 == 1:
				Audio.sfx("footstep_a", -2.0, 0.0, 0.8)
				Audio.sfx("footstep_b", -5.0, 0.0, 0.7)
	func done() -> void:
		for m in men:
			if is_instance_valid(m):
				stop.room.remove_npc(m)
		men.clear()
		if is_instance_valid(cart):
			cart.gone()
		cart = null
		if is_instance_valid(stop) and stop.room != null:
			stop.room.remove_thing(self)

# ---------------------------------------------------------------- what happens on this platform
func setup() -> void:
	arthur.st = self
	arthur.him = After.parts.arthur.at_board(room)
	arthur.him.talkable = false
	boggs = room.find_npc("boggs")
	if boggs == null:
		boggs = _person("boggs", "boggs", Vector2(1600, 238), "cap_off", -1)
	if kind == "guard" and After.parts.arthur.stands_at != Vector2.INF:         # he has asked for the drill himself: nobody walks anywhere
		nico.position = After.parts.arthur.stands_at

func play() -> Dictionary:
	if kind != "guard":
		return await super.play()
	var ok := await _drill()
	_rule(false)
	return {"coins": clampi(late / 4, 0, FIVE), "late": late, "best": best} if ok and alive() else {}

## The first visit: his scene, then the service.
func guardian(_id: String, _share: float) -> bool:
	line.station_seen(where())
	await After.on_event(room, FIRST[where()])
	if not alive():
		return false
	mode = "615"
	_rule(true)
	if not await until(func(): return over):
		return false
	return await _late()

func rule_on() -> void:
	_gate_was = room.token_gate
	if mode == "":
		mode = "room"
	flaps = LineFlaps.put(Story.world.hud, self)
	flaps.clock(now, false)
	_edge = EdgeMark.put(room, _where_to)
	if mode == "room":
		var two: Array = [["LUGGAGE", "WINDOWS"], ["LUGGAGE", "ROLL CALL"], ["TEA", "LUGGAGE"], ["WINDOWS", "ROLL CALL"]][randi() % 4]
		for i in 40:
			rows.append(_row(FROM + 2 + i * 5 / 2, two[i % 2]))
		return
	line.watch.rest = true
	room.token_gate = _gate
	room.set_arena(span().x, maxf(span().y, nico.position.x + 20.0))
	Audio.play_music("timetable", 0.3)
	full = int(n("in_hand", 15.0)) + (3 if GameState.ng_cycle > 0 else 0)
	hand = full
	if mode == "615":
		_lamps(hand)
		line.hint("sx_hint_clock", 7.0)
	else:
		best = int(line.book("line_ever").get("late", 0))
		flaps.tally(_late_word(0), short("sx_best", best) if best > 0 else "")
	for r in WEEKDAY:
		rows.append(_row(FROM + int(r[0]), r[1]))
	if GameState.ng_cycle > 0:
		_rush_hour(false)
	for i in int(line.own().num.arthur.crew[0]):
		var at := Vector2(clampf(nico.position.x + [150.0, -130.0, 210.0][i % 3], span().x + 40.0, span().y - 40.0), [262, 300, 324][i % 3])
		_crew(CREW[i % 3], at)

func rule_off() -> void:
	mode = "" if not over else mode
	rows.map(_forget)
	rows.clear()
	if room.token_gate == _gate:
		room.token_gate = _gate_was
	room.withdraw("arthur")
	room.withdraw("answer")
	_lights(false)
	if is_instance_valid(_edge):
		room.remove_thing(_edge)
	if is_instance_valid(flaps):
		flaps.away()
	flaps = null
	if Audio.current_music() == "timetable":
		Story.world.play_room_music()

func _exit_tree() -> void:
	if is_instance_valid(flaps):
		flaps.away()

func clear() -> void:
	super.clear()
	for p in people + seats:
		if is_instance_valid(p) and not _won:             # after his victory they stay: the story goes on among them
			room.remove_npc(p)
	if is_instance_valid(arthur.him):
		After.parts.arthur.back_to_board(room, _won)

func _person(id: String, sheet: String, at: Vector2, pose: String, way: int) -> NPC:
	var p: NPC = room.spawn_npc(id, sheet, at, {"talk": false, "pose": pose, "facing": way})
	people.append(p)
	return p

func _row(at: int, id: String) -> Dictionary:
	return {"time": at, "id": id, "state": "wait", "man": null, "clock": null, "mend": 0, "h": [], "ends": 0}

static func _late_word(m: int) -> String:
	return "LATE %d" % m

# ---------------------------------------------------------------- one tick
func rule_tick() -> void:
	log.ticks += 1
	if over:
		return
	if room.arena.y > span().y and nico.position.x < span().y - 10.0 and mode != "room":
		room.set_arena(span().x, span().y)
	_dark = maxi(0, _dark - 1)
	if _dark == 1:
		_lights(false)
	if _push > 0:
		_push -= 1
		nico.position = room.move_actor(nico, Vector2(_push_to * 3.0, 0))
	if _tea > 0:
		_tea -= 1
		if _tea == 0:
			for e in standing():
				if e.has_meta("tea"):
					e.remove_meta("tea")
					e.hold = false
					e.scripted_anim = ""
	window = maxi(0, window - 1)
	if not stopped:
		_clockwork()
	if over:
		return
	for r in rows:
		_work(r)
	_errands_of_arthur()
	arthur.tick()
	_sit_down()
	if mode != "room":
		_top_up()
	_board()

## Three hundred ticks are a minute, and where there is music its minute counts: the hand hurries or waits a little until both agree.
func _clockwork() -> void:
	var off := 0.0
	var at := Audio.music_at() if mode != "room" and Audio.current_music() == "timetable" and DisplayServer.get_name() != "headless" else -1.0
	if at >= 0.0:
		off = fposmod(at, 5.0) * 60.0 - sub
		off = off - 300.0 if off > 150.0 else (off + 300.0 if off < -150.0 else off)
	sub += _pace(off, rows.any(func(r): return r.state == "doing"))
	if sub < _minute():
		return
	sub -= _minute()
	now += 1
	_strike()

## After a pause the song is somewhere else. The hand never hurries while something announced is on its way: a mark on the floor keeps its
## own time, and Arthur would say "On time." half a second before it.
static func _pace(off: float, announced: bool) -> float:
	return 1.0 if announced else 1.0 + clampf(off * 0.05, -0.35, 0.5)

func _minute() -> float:
	return n("minute", 300.0)

func n(key: String, fallback: float = 0.0) -> float:
	return line.num("arthur", key, fallback)

## Ticks until `minutes` on the clock.
func _left(minutes: int) -> float:
	return (minutes - now) * _minute() - sub

## The second hand stands at the top: whatever was announced happens now, and now they may strike.
func _strike() -> void:
	flaps.clock(now)
	window = int(line.num("watch", "window", 50.0))
	for e in standing():
		if e.arche_id != "flanker":
			e.keen = window
			e.decide_cd = mini(e.decide_cd, 6)
	arthur.minute()
	if mode == "room":
		return
	if now == TILL:
		if mode == "drill":
			_end("drill")
		elif calls >= 2 or not arthur.here or arthur.mending != "TELEPHONE" or arthur.asking > 0:
			_end("late")                       # the stroke has found him on the way. Or with the fish.
		else:
			_call()
	elif phase == 1 and now >= FROM + 13:
		_rush_hour()

func _gate(e: Enemy) -> int:
	if stopped or over or e.hold or line.watch.quiet > 0:      # quiet: he lies there, has just got up, or may sit down a minute
		return 0
	if window > 0:
		return int(line.num("watch", "at_once", 3.0))
	return 1 if e.arche_id == "flanker" else 0

func _end(how: String) -> void:
	ended = how
	over = true

## One lamp for every minute he has in hand, and under them it says how many that are.
func _lamps(left: int) -> void:
	Story.world.hud.set_bulbs(left, full)
	flaps.words = short("sx_in_hand %d" % left if left in [0, 1, 15] else "sx_in_hand", left)

## A minute or two of his are gone.
func lose(minutes: int, why: String) -> void:
	if mode == "room" or over:
		return
	var had := hand
	late += minutes
	hand = maxi(0, hand - minutes)
	Audio.sfx("lamp_off", -5.0)
	if mode == "drill":
		if late >= 15 and not GameState.has_flag("sx_late15"):       # his the moment he has earned it, also if they get him before 6:15
			GameState.set_flag("sx_late15")
		flaps.tally(_late_word(late), short("sx_best", best) if best > 0 else "")
	else:
		_lamps(hand)
	if mode == "615" and hand <= 0:
		_end("late")
		return
	if phase == 1 and (hand <= 8 if mode == "615" else late >= 7):
		_rush_hour()
		return
	for k in [10, 5, 2]:
		if mode == "615" and had > k and hand <= k:
			_say(str(arthur.words().arthur_left[str(k)]), true)
			return
	if why != "":
		_say(why)

## Arthur says it, if he is not in the middle of an answer and has not just said something else.
func _say(text: String, sure: bool = false) -> void:
	if arthur.asking > 0 or (not sure and log.ticks - _spoke < 150):
		return
	_spoke = log.ticks
	arthur.say(text)

func _any(key: String) -> String:
	var all: Array = arthur.words()[key]
	return str(all[randi() % all.size()])

func _rush_hour(loud: bool = true) -> void:
	phase = 2
	rows = rows.filter(func(r): return r.state != "wait")
	var t := now + 2
	for r in rows:
		t = maxi(t, int(r.time) + 1)
	while rows.size() < 40 and t < TILL:
		rows.append(_row(t, RUSH[_rush_i % RUSH.size()]))
		_rush_i += 1
		t += _gap
		_gap = 3 - _gap                        # one minute, two minutes: a row every seven and a half seconds, and every one on the stroke
	if loud:
		Audio.sfx("whistle", -8.0)
		_say(str(arthur.words().arthur_misc[3]), true)

# ---------------------------------------------------------------- the board
func _board() -> void:
	var list: Array = []
	for r in rows:
		if list.size() < 3 and (r.state in ["wait", "man", "doing", "late"] or r.ends > 0):
			list.append([LineFlaps.time(r.time), r.id, {"done": "LATE %d" % r.get("cost", 1) if r.mend > 0 else "ON TIME", "late": "LATE 1", "cancelled": "CANCELLED"}.get(r.state, ""), r.state in ["man", "doing"]])
	if list.size() < 3 and mode == "615":
		list.append([LineFlaps.time(TILL), "TELEPHONE", "", last_call()])
	if list != _shown:
		if not _shown.is_empty():
			Audio.sfx("clack", -12.0, 0.05)
		_shown = list
		flaps.rows(list)

func _next() -> Dictionary:
	for r in rows:
		if r.state in ["wait", "man", "doing"]:
			return r
	return {}

## The sign at the edge of the picture: where the little clock is.
func _where_to() -> Array:
	for r in rows:
		if r.state in ["man", "doing"] and is_instance_valid(r.man):
			return [[r.man.position.x, r.id]]
	return []

# ---------------------------------------------------------------- the rows
const BEFORE := {"LUGGAGE": 72, "WINDOWS": 72, "ROLL CALL": 84}

func _warn(id: String) -> int:
	return int(round(LaneHazard.warning(BEFORE[id]) * room.warn_mult)) if BEFORE.has(id) else 0      # as long as the mark itself

func _spot(id: String) -> float:
	return clampf(SPOT[id], span().x + 60.0, span().y - 60.0)

func _work(r: Dictionary) -> void:
	if r.ends > 0:
		r.ends -= 1
		if r.ends == 0:
			r.state = "gone"
		return
	var left := _left(r.time)
	match r.state:
		"wait":
			if left <= _minute():
				_man(r)
		"man":
			if not is_instance_valid(r.man) or (_foe(r) != null and not _able(r.man)):         # he has been taken from his place some other way: lifted, gone home
				_broken(r)
				return
			if is_instance_valid(r.clock):
				r.clock.full = 1.0 - clampf(left / _minute(), 0.0, 1.0)
			_to_his_place(r)
			if left <= _warn(r.id):
				r.state = "doing"
				_do(r)
		"doing":
			if is_instance_valid(r.clock):
				r.clock.full = 1.0 - clampf(left / _minute(), 0.0, 1.0)
			if left <= 0.0:
				log["on time"] += 1
				_done(r)
				_say(_any("arthur_on_time"))
		"late":
			if not is_instance_valid(r.man) or (_foe(r) != null and not _able(r.man)):
				r.state = "cancelled"
				r.ends = 200
				log.cancelled += 1
				lose(1, "")
			elif arthur.mending == r.id and arthur.here and arthur.asking == 0 and arthur.watch == 0:
				r.mend += 1
				if r.mend >= int(n("mend", 150.0)):
					_do(r)
					_done(r)

func _done(r: Dictionary) -> void:
	r.state = "done"
	r.ends = 200
	if is_instance_valid(r.clock):
		room.remove_thing(r.clock)
	var e := _foe(r)
	if e != null and not e.dead and e.hold and not e.has_meta("tea"):
		e.hold = false
		e.scripted_anim = ""

## For his practice the staff are at their posts as in the old days, whoever else has come without a ticket tonight.
func dodging() -> bool:
	return kind != "guard" and super()

## The man at the place of this row; null when Arthur sees to it himself, or when he is gone.
func _foe(r: Dictionary) -> Enemy:
	return r.man if is_instance_valid(r.man) and r.man is Enemy else null

func _able(e) -> bool:
	return is_instance_valid(e) and not e.dead and not e.state in ["knockdown", "carried", "thrown"]

## Somebody comes out of the wall and is at work. On this platform nobody is let in who would be the sixth on his feet: then it is one of
## those who are here already.
func _man(r: Dictionary) -> void:
	r.state = "man"
	var x := _spot(r.id)
	var e = null
	var free := standing().filter(func(f): return f.gang == "insp" and not f.hold and not f.entering and _able(f) and not f.token and not _has_job(f))
	if dodging():
		e = arthur.him                             # his staff are colleagues now: he sees to it himself, and he can be asked
	elif mode == "room" or standing().size() >= FIVE:
		free.sort_custom(func(a, b): return absf(a.position.x - x) < absf(b.position.x - x))
		e = free[0] if not free.is_empty() else null
		if e != null:
			e.seek_spot = Vector2(x, Y)
	else:
		e = _crew(MAN[r.id], Vector2(x + 14.0, 222.0))
		e.modulate.a = 0.0
		e.create_tween().tween_property(e, "modulate:a", 1.0, 0.3)
		e.seek_spot = Vector2(x, Y)
		Audio.sfx("door", -14.0)
	if e == null:
		e = arthur.him
	r.man = e
	if e is Enemy:
		e.damaged.connect(func(_a, _d): _broken(r))
		for q in rows:                             # what is on its way already passes him by, or his own trolley would make him late
			for h in q.h:
				if is_instance_valid(h):
					h.skip = h.skip + [e]
	var c := LittleClock.new()
	c.who = e
	c.z_index = 3
	r.clock = c
	room.add_thing(c)
	if _hint == 0 and mode == "615":
		_hint = 1
	elif _hint == 1 and mode == "615":
		_hint = 2
		line.hint("sx_hint_ask", 6.0)

func _has_job(e) -> bool:
	return rows.any(func(r): return r.state in ["man", "doing"] and is_same(r.man, e))

func _to_his_place(r: Dictionary) -> void:
	var e := _foe(r)
	if e != null and not e.hold and e.seek_spot != Vector2.INF and e.position.distance_to(e.seek_spot) < 7.0:
		e.hold = true
		e.facing = -1
		e.scripted_anim = str(AT_WORK[r.id]) if e.has_pose(str(AT_WORK[r.id])) else "stand"

## One blow at the man with the clock.
func _broken(r: Dictionary) -> void:
	if not r.state in ["man", "doing"] or over:
		return
	r.state = "late"
	log.late += 1
	for h in r.h:
		if is_instance_valid(h):
			h.cancel()
	r.h.clear()
	if is_instance_valid(r.clock):
		room.remove_thing(r.clock)
	var e := _foe(r)
	if e != null:
		e.hold = false
		e.seek_spot = Vector2.INF
		e.scripted_anim = ""
		room.float_text(e.position + Vector2(0, -62), short("sx_row_late", r.id), LineFlaps.COLS.LATE)
	lose(1, _any("arthur_row_late"))

func _forget(r: Dictionary) -> void:
	for h in r.h:
		if is_instance_valid(h):
			h.cancel()
	if is_instance_valid(r.clock):
		room.remove_thing(r.clock)
	var e := _foe(r)
	if e != null and not e.dead:
		e.hold = false
		e.scripted_anim = ""

## Where Arthur goes: to the row that is late, else to the next one; at 6:11 to the telephone, whatever happens.
func _errands_of_arthur() -> void:
	arthur.speed = 90.0 if mode == "615" and hand <= 2 else 62.0
	arthur.mending = ""
	if last_call():
		arthur.mending = "TELEPHONE" if calls < 2 else "FISH"
		arthur.goal = PHONE + 14.0 if calls < 2 else 1000.0
		arthur.speed = maxf(arthur.speed, 78.0)
		return
	for r in rows:
		if r.state == "late":
			arthur.mending = r.id
			arthur.goal = _spot(r.id)
			return
	var nx := _next()
	if not nx.is_empty() and not is_same(nx.man, arthur.him):
		arthur.goal = _spot(nx.id) - Stationmaster.BESIDE
	elif not nx.is_empty():
		arthur.goal = _spot(nx.id)
		arthur.mending = nx.id

func last_call() -> bool:
	return mode == "615" and now >= TILL - 4

func takes_questions() -> bool:
	return ruling and not stopped and not over

## He is shown behind the line: sixty units, nobody is hurt.
func show_out(way: float) -> void:
	_push = 20
	_push_to = way

# ---------------------------------------------------------------- what the rows do
func _do(r: Dictionary) -> void:
	match r.id:
		"LUGGAGE": _luggage(r)
		"WINDOWS": _windows(r)
		"ROLL CALL": _roll_call(r)
		"TEA": _drink()
		"LAMPS": _lights(true)
		"RELIEF": _relief()

func _workers() -> Array:
	return rows.filter(func(r): return r.state in ["man", "doing"] and _foe(r) != null).map(func(r): return r.man)

func _lane(half: float) -> float:
	return clampf(nico.position.y, room.walk_top + half + 2.0, room.walk_bot - half - 2.0)

## A trolley with five trunks, from the east through the lane he stands in.
func _luggage(r: Dictionary) -> void:
	var y := _lane(15.0)
	var east := minf(room.edge_east(), nico.position.x + 330.0)
	var west := maxf(room.edge_west(), nico.position.x - 350.0)
	var h := LaneHazard.strip(room, Rect2(west, y - 15.0, east - west, 30.0), {"warn": BEFORE.LUGGAGE, "front": 250.0, "arrow": Vector2(-1, 0),
		"share": n("luggage", 0.10), "jump": 12.0, "skip": _workers(), "sfx": "barrel_roll", "warn_sfx": "cart"})
	r.h.append(h)
	var f := Front.new()
	f.h = h
	f.stop = self
	f.cart = AfterThing.put(room, "trunk_cart", Vector2(east + 26.0, y + 6.0), {"size": Vector2(60, 44), "color": Color("7a4a2a")})
	room.add_thing(f)

## The shutters are tested: water comes through the seams, four rings around him and before him.
func _windows(r: Dictionary) -> void:
	Audio.sfx("fountain_cough", -4.0)
	for i in 4:
		var at: Vector2 = nico.position + Vector2(nico.facing * 90.0 * (i - 1), [10.0, 0.0, -8.0, 6.0][i])
		at = Vector2(clampf(at.x, room.edge_west() + 30.0, room.edge_east() - 30.0), clampf(at.y, room.walk_top + 14.0, room.walk_bot - 12.0))
		var h := LaneHazard.ring(room, at, Vector2(38, 15), {"warn": BEFORE.WINDOWS, "act": "launch", "share": n("windows", 0.07), "look": "water", "skip": _workers()})
		h.struck.connect(func(_who):
			if h.t > h.warn and alive():
				room.spawn_debris("splash", at + Vector2(0, -6))
				Audio.sfx("splash", -6.0))
		r.h.append(h)

## Four of them, in step, from west to east through his lane.
func _roll_call(r: Dictionary) -> void:
	var y := _lane(17.0)
	var east := minf(room.edge_east(), nico.position.x + 300.0)
	var west := maxf(room.edge_west(), nico.position.x - 300.0)
	var its := self
	var h := LaneHazard.strip(room, Rect2(west, y - 17.0, east - west, 34.0), {"warn": BEFORE["ROLL CALL"], "front": 130.0, "arrow": Vector2(1, 0), "act": "push",
		"push": Vector2(90, 0), "over": 40, "team": Actor.TEAM_PLAYER, "warn_sfx": "whistle", "on_catch": func(a): its._marched(a)})
	r.h.append(h)
	var f := Front.new()
	f.h = h
	f.stop = self
	for i in 4:
		f.men.append(room.spawn_npc("sx_step_%d" % i, "insp_blocker", Vector2(west - 8.0 - 24.0 * i, y + 4.0), {"talk": false, "facing": 1}))
	room.add_thing(f)
	line.make_room(room, f.men[0])
	room.call_out(f.men[0], short("sx_step"), 3.2)

func _marched(a: Actor) -> void:
	if a.is_hittable():
		a.receive_hit(room.hazard_actor, {"kb": 30, "hitstun": 16, "unblockable": true, "sfx": "cloth", "hitstop": 2}, float(a.max_hp) * n("roll", 0.05) / a.defense_factor(), 1)

## Everybody in uniform has a cup and does not fight. He may have one as well, if he stands near the hatch.
func _drink() -> void:
	Audio.sfx("plates", -7.0)
	Audio.sfx("drink", -6.0)
	_tea = 120
	for e in standing():
		if e.gang == "insp" and e.can_act():
			e._release_token()
			e.hold = true
			e.set_meta("tea", true)
			e.scripted_anim = "stand"
			_heal(e, n("tea_staff", 0.20))
	if absf(nico.position.x - _spot("TEA")) < 60.0:
		_heal(nico, n("tea_nico", 0.10))

func _heal(a: Actor, share: float) -> void:
	a.hp = mini(a.max_hp, a.hp + roundi(a.max_hp * share))
	room.float_text(a.position + Vector2(0, -60), short("sx_tea"), Color(0.62, 0.90, 0.62))

func _lights(out: bool) -> void:
	if out:
		_dark = 480
		Audio.sfx("breaker_off", -5.0)
		room.vis.set_darkness(n("dark", 0.45), 0.5)
		if not is_instance_valid(_lamp) and is_instance_valid(arthur.him):
			_lamp = Node2D.new()
			arthur.him.add_child(_lamp)
			room.vis.add_follow_light(arthur.him, 120.0, Color(1.0, 0.80, 0.50), 0.55, Vector2(0, -8), true)
			_lamp.set_meta("glow", room.vis.glows[-1])
	else:
		if _dark > 0:
			Audio.sfx("breaker", -8.0)
		_dark = 0
		room.vis.set_darkness(1.0, 0.5)
		if is_instance_valid(_lamp):
			var g: Dictionary = _lamp.get_meta("glow")
			room.vis.glows.erase(g)
			if is_instance_valid(g.spr):
				g.spr.queue_free()
			_lamp.queue_free()
		_lamp = null

func _relief() -> void:
	Audio.sfx("gong_soft", -2.0)
	for i in mini(2, FIVE - standing().size()):
		_crew_from_side(CREW[(i + 1) % 2], 1 if i == 0 else -1)

# ---------------------------------------------------------------- the men
func _known(e: Enemy, opts: Dictionary) -> Enemy:
	if mode in ["615", "drill"]:
		e.defeated.connect(func(who_):
			if who_.last_attacker == nico and mode == "615":
				_fallen += 1
			if ruling:
				_to_sit.append([log.ticks + 96, who_.position.x, who_.char_id]))
	return super(e, opts)

func _crew(id: String, at: Vector2) -> Enemy:
	return put(id, at, {"hp_mult": n("drill_hp" if mode == "drill" else "hp_mult", 0.8)})

func _crew_from_side(id: String, side: int) -> Enemy:
	return send(id, side, {"hp_mult": n("drill_hp" if mode == "drill" else "hp_mult", 0.8)})

## There is always somebody left who has a train to defend. But a relief that is not in the timetable costs a minute, too: whoever only
## knocks down whoever is nearest makes him late as well, just not as fast.
func _top_up() -> void:
	var free := standing().filter(func(e): return not _has_job(e)).size()
	var want := int(line.own().num.arthur.crew[phase - 1]) - 1
	_alone = _alone + 1 if free < want and standing().size() < FIVE - 1 and not stopped else 0
	if _alone > (int(n("fresh", 420.0)) if free > 0 else 90):
		_alone = 0
		if _fallen > 0:
			_fallen -= 1
			var r := _row(now, "RELIEF")
			r.merge({"state": "done", "mend": 1, "ends": 240, "cost": phase}, true)      # in the rush hour nobody can be spared: two
			rows.push_front(r)
			lose(phase, str(arthur.words().arthur_row_late[1]))
			if over:
				return
		_crew_from_side(CREW[randi() % CREW.size()], 1 if randf() < 0.5 else -1)

## Whoever has gone down sits up at the wall, says thank you and watches the rest.
func _sit_down() -> void:
	for s in _to_sit.duplicate():
		if int(s[0]) > log.ticks:
			continue
		_to_sit.erase(s)
		var x := clampf(s[1], span().x + 60.0, span().y + 60.0)
		for i in 14:
			var at := x + (i + 1) / 2 * (30.0 if i % 2 == 0 else -30.0)
			if at < span().x + 50.0 or at > 1690.0 or SPOT.values().any(func(q): return absf(q - at) < 24.0) or seats.any(func(q): return is_instance_valid(q) and absf(q.position.x - at) < 28.0):
				continue
			if seats.size() >= 6:                      # six have room at the wall; the first of them goes and puts the kettle on
				var first = seats.pop_front()
				if is_instance_valid(first):
					room.remove_npc(first)
			var p: NPC = room.spawn_npc("sx_seat_%d" % log.ticks, str(s[2]), Vector2(at, 221), {"talk": false, "pose": "sit_wall", "facing": 1 if nico.position.x > at else -1})
			p.modulate.a = 0.0
			p.create_tween().tween_property(p, "modulate:a", 1.0, 0.4)
			seats.append(p)
			if randf() < 0.45:
				var words: Array = line.own().says_more.beaten
				room.call_out(p, str(words[randi() % words.size()]), 1.8)
			break

# ---------------------------------------------------------------- 6:15, and she is on time
## He has reached the telephone: as every evening for seventeen years. Everybody waits until he has hung up. Then one more service.
func _call() -> void:
	stopped = true
	calls += 1
	rows.map(_forget)
	rows.clear()
	room.clear_lane_hazards()
	_lights(false)
	for e in standing():
		e._release_token()
		e.hold = true
	arthur.him.scripted_anim = "phone"
	arthur.him.facing = -1
	Audio.sfx("phone_click", -2.0)
	flaps.rows([[LineFlaps.time(TILL), "TELEPHONE", "ON TIME", true]])
	var said: Array = arthur.words().arthur_call
	for i in 2:
		arthur.say(str(said[i]))
		if not await wait(int(Act4Part.reading(str(said[i])) * 60.0) + 30) or over:
			return
	while now > TILL - BACK[mini(calls - 1, 1)]:
		now -= 1
		flaps.clock(now)
		if not await wait(5) or over:
			return
	arthur.say(str(said[2]))
	hand = mini(hand, AGAIN[mini(calls - 1, 1)])
	_lamps(hand)
	sub = 0.0
	Audio.play_from("timetable", 0.0)
	for e in standing():
		e.hold = false
	stopped = false
	_shown = []
	_rush_hour(false)

# ---------------------------------------------------------------- LATE
var _skip := false

## A stretch of the scene; whoever has seen it taps it away.
func _beat(ticks: int) -> bool:
	if not _skip:
		await until(func(): return _skip, ticks)
	return alive()

func _speaks(who: String) -> Actor:
	if who == "arthur":
		return arthur.him
	var near: NPC = boggs
	for p in people + seats:
		if is_instance_valid(p) and p != boggs and absf(p.position.x - room.cam_x) < 300.0 and (near == boggs or p.rest_pose == "attention"):
			near = p
	return near

func _line(i: int) -> bool:
	var row: Array = arthur.words().arthur_late[i]
	var secs := Act4Part.reading(str(row[1])) + 0.3
	if _skip:
		return alive()
	if str(row[0]) == "otis":
		room.call_from(Vector2(PHONE, 176), str(row[1]), secs, Color(0.86, 0.94, 1.0))
	else:
		var who := _speaks(str(row[0]))
		if is_instance_valid(who):
			line.make_room(room, who)
			room.call_out(who, str(row[1]), secs)
	return await _beat(int(secs * 60.0) + 12)

## Everybody who was fighting stands straight and looks at the clock. Nobody has an order for this.
func _at_attention(way_to: float) -> void:
	for e in standing():
		var p := _person("sx_stand_%d" % people.size(), e.char_id, e.position, "attention", 1 if way_to > e.position.x else -1)
		p.position.y = maxf(e.position.y, 226.0)
		room.remove_actor(e)
	men.clear()

func _late() -> bool:
	_won = true
	line.station_open(where())                     # before the first word, as everywhere: whoever breaks off here has made him late all the same
	rows.map(_forget)
	rows.clear()
	room.clear_lane_hazards()
	room.withdraw("arthur")
	room.clear_arena()
	_lights(false)
	_at_attention(1000.0)
	_lamps(0)
	Audio.run_down(2.0)
	var skipper := Things.Skipper.new()
	skipper.room = room
	skipper.quiet = true
	skipper.pressed.connect(func(): _skip = true)
	add_child(skipper)
	var ok := await _late_scene()
	skipper.queue_free()
	return ok

func _late_scene() -> bool:
	var a := arthur.him
	var away := absf(a.position.x - PHONE) < 300.0             # too near to be late: while the flaps race he is on his way to somewhere else
	flaps.rows([[LineFlaps.time(TILL), "TELEPHONE", "", true]])
	a.scripted_anim = "stand"
	_walk_him(1000.0 if away else a.position.x, 78.0)
	while now < TILL:
		now += 1
		flaps.clock(now)
		if not await _beat(10):
			return false
	if not await _beat(24) or not await until(func(): return not _walks or _skip, 700) and not alive():
		return false
	_look(a, 1000.0)                                          # the clock, the watch, the office
	if not await _beat(40):
		return false
	a.scripted_anim = "watch"
	if not await _line(0):
		return false
	_look(a, PHONE)
	a.scripted_anim = "stand"
	for i in [1, 2, 3]:
		if not await _line(i):
			return false
	if not await _beat(120):
		return false
	for m in [1, 2]:
		now = TILL + m
		flaps.clock(now)
		flaps.rows([[LineFlaps.time(TILL), "TELEPHONE", _late_word(m), true]])
		Audio.sfx("clack", -4.0)
		if not await _beat(50):
			return false
	if not await _rings() or not await _picks_up():
		return false
	a.scripted_anim = "cap_off"
	flaps.words = ""                                          # nothing in hand any more, and nobody counts
	for i in 12:                                              # and behind him, row for row
		flaps.rows([0, 1, 2].map(func(k): return [LineFlaps.time(TILL + 15 * (i + k + 1)), "SERVICE", "LATE" if k == 0 else "", false]))
		Audio.sfx("clack", -5.0, 0.03, 1.0 - 0.02 * i)
		if not await _beat(9):
			return false
	flaps.rows([0, 1, 2].map(func(k): return [LineFlaps.time(TILL + 15 * (k + 12)), "SERVICE", "LATE", false]))
	room.big_word("LATE", Vector2(room.cam_x, 150.0), 1.5)
	Audio.sfx("gong_soft", -1.0)
	return await _beat(110)

func _look(a: Actor, x: float) -> void:
	if absf(x - a.position.x) > 3.0:
		a.facing = 1 if x > a.position.x else -1

var _walks := false

## He walks beside whatever else goes on.
func _walk_him(x: float, speed: float) -> void:
	var a := arthur.him
	if absf(a.position.x - x) > 2.0:
		_walks = true
		await line.walk(room, a, Vector2(x, 236.0), speed, "run" if speed > 100.0 else "walk")
		_walks = false
		if is_instance_valid(a):
			_look(a, PHONE)
			a.scripted_anim = "stand"

## It has never done that. Nico can hold the receiver out of the hatch, or wait: after eight seconds Arthur goes by himself, and he runs.
func _rings() -> bool:
	var got := [false]
	var at := Vector2(PHONE, 236)
	nico.set_calm({"speed": 125.0, "keys": ["punch", "kick"]})
	room.offer("answer", short("sx_answer"), short("sx_answer"), at, func(): got[0] = true, Vector2(40, 60))
	var ring := CombatMarks.Zone.new()
	ring.position = at
	ring.look(CombatMarks.USE_COL, 26.0, 10.0, 0.5)
	ring.z_index = -4
	room.add_child(ring)
	if is_instance_valid(_edge):
		_edge.ask = func(): return [[PHONE, short("sx_answer")]]
	line.hint("sx_hint_answer", 6.0)
	var before := maxi(nico.last_press.punch, nico.last_press.kick)
	var said := 0
	for t in 480:
		if t % 100 == 0 and not _skip:
			Audio.sfx("phone_ring", -2.0)
		if t in [50, 190] and not _skip:
			var row: Array = arthur.words().arthur_late[4 + said]
			said += 1
			var who := _speaks("insp")
			line.make_room(room, who)
			room.call_out(who, str(row[1]), 2.0)
		if absf(nico.position.x - PHONE) < 40.0 and maxi(nico.last_press.punch, nico.last_press.kick) > before:
			got[0] = true
		if (got[0] and t > 60) or not await _beat(1) or _skip:
			break
	if is_instance_valid(ring):                    # the room may be gone by now
		ring.queue_free()
	if not alive():
		return false
	room.withdraw("answer")
	if is_instance_valid(_edge):
		_edge.ask = Callable()
	nico.set_calm({"speed": 0.0, "pose": "offer" if got[0] else ""})
	if got[0]:
		nico.position = Vector2(PHONE + 2.0, 236.0)
		nico.facing = 1
		Audio.sfx("phone_click", -3.0)
	return true

func _picks_up() -> bool:
	var a := arthur.him
	var x := PHONE + (26.0 if absf(nico.position.x - PHONE) < 34.0 else 12.0)
	if _skip:
		a.position = Vector2(x, 236.0)
	elif not await line.walk(room, a, Vector2(x, 236.0), 175.0, "run") or not alive():
		return false
	if not is_instance_valid(a):
		return false
	a.facing = -1
	nico.set_calm({"speed": 0.0})
	Audio.sfx("phone_click", -3.0)
	a.scripted_anim = "phone"
	for i in [6, 7, 8]:
		if not await _line(i):
			return false
	nico.set_calm({})
	return true

# ---------------------------------------------------------------- the drill
## "I should like to practice being late.": 5:45 to 6:15 once, and no end at nought.
func _drill() -> bool:
	room.set_arena(span().x, maxf(span().y, nico.position.x + 20.0))
	if After.parts.arthur.stands_at == Vector2.INF:               # as this platform's guard he asks for it here
		arthur.goal = clampf(nico.position.x - 120.0, span().x + 40.0, span().y - 40.0)
		arthur.him.position.x = arthur.goal
		arthur.say(str(line.own().arthur.arthur_drill[0]))
		if not await wait(130):
			return false
	mode = "drill"
	_rule(true)
	line.hint("sx_hint_drill", 6.0)
	if not await until(func(): return over):
		return false
	rows.map(_forget)
	rows.clear()
	room.clear_lane_hazards()
	room.withdraw("arthur")
	_lights(false)
	_at_attention(1000.0)
	Audio.sfx("gong_soft", -2.0)
	var fresh := late > best
	best = maxi(best, late)
	line.book("line_ever")["late"] = best
	if late >= 15:
		GameState.set_flag("sx_late15")
	var a := arthur.him                                           # he writes it on the board himself, a little proud
	a.position.y = 236.0
	a.scripted_anim = "write_book"
	Audio.sfx("page_turn", -6.0)
	flaps.tally("")
	var both := [["6:15", "TODAY", _late_word(late), true], ["", short("sx_ever"), _late_word(best), fresh]]
	for i in 2:
		flaps.rows(both.slice(0, i + 1))
		Audio.sfx("clack", -4.0)
		if not await wait(40):
			return false
	arthur.say(str(line.own().arthur.arthur_drill[2 if late >= 15 else 1]))
	a.scripted_anim = "watch" if fresh else "write_book"
	return await wait(130)

# ---------------------------------------------------------------- a rush, a quiet day
func work(e: Enemy, i: int) -> void:
	e.scripted_anim = ["look_up", "attention", "cap_fix", "watch", "lift"][i % 5] if e.has_pose("cap_fix") else ""

## Nobody fights: four stand on their painted soles and practice the step, one listens at a shutter, one looks at the clock, Mr. Boggs has
## his cap in his hands, and one of the shutters moves by a hand and thinks better of it.
func quiet() -> bool:
	arthur.him.position = Vector2(900, 236)
	arthur.him.scripted_anim = "watch"
	for i in 4:
		_person("sx_quiet_%d" % i, "insp_blocker", Vector2(1284 + 25 * i, 240), "attention", 1)
	_person("sx_quiet_4", "insp_brawler", Vector2(1160, 226), "look_up", -1)
	_person("sx_quiet_5", "insp_flanker", Vector2(1034, 226), "cap_fix", -1)
	_person("sx_quiet_6", "insp_brawler", Vector2(690, 226), "sit_wall", 1)
	var said := {}
	var more: Array = line.own().says_more.cleared
	var last := [0]
	return await until(func():
		last[0] += 1
		if last[0] == 200 and not line.day():
			room.vis.rise(["shutter3"], -9.0, 0.9)
			Audio.sfx("shutter_rise", -12.0)
		elif last[0] == 330 and not line.day():
			room.vis.rise(["shutter3"], 9.0, 0.5)
			Audio.sfx("slam", -14.0)
		for p in [[1600.0, boggs, str(more[2])], [1300.0, people[-7], short("sx_step")], [900.0, arthur.him, _any("arthur_on_time")], [690.0, people[-1], str(more[0])]]:
			if not said.has(p[0]) and absf(nico.position.x - p[0]) < 70.0:
				said[p[0]] = true
				room.call_out(p[1], p[2], 2.0)
		return nico.position.x < span().x + 60.0, 1800) or alive()

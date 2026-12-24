extends LaneKind
## PUT THAT BACK: they carry somebody's things out of a door and into a van. A man who is struck drops his piece; it can be kicked home, or
## carried (ACTION), and when nobody of theirs is near somebody of the house runs out for it. The big piece needs two of them. Four blows
## on the van and something slides out again. With four pieces in, the engine starts: ten seconds. Won when all of them are down.
##
## Row: door, van (x), pieces (the first one is big, an asterisk marks the one that slides), pics = its pictures, "name" or "name:frame",
## house = the sheet of whoever runs out, says = {out drop bang empty house}, talks = {piece: [what it says on the way]}.

const SIZES := {"haul_counter": Vector2(64, 34), "haul_tvbig": Vector2(36, 32), "haul_tvon": Vector2(36, 32), "haul_radios": Vector2(36, 32),
	"haul_antenna": Vector2(36, 32), "haul_armchair": Vector2(54, 44), "haul_box": Vector2(36, 32), "haul_tub": Vector2(64, 40), "haul_mat": Vector2(20, 16),
	"haul_soap": Vector2(20, 16), "haul_tubstool": Vector2(20, 16), "haul_duck": Vector2(20, 16), "haul_towel": Vector2(20, 16), "haul_pond": Vector2(64, 26),
	"haul_bear": Vector2(44, 58), "haul_aunt": Vector2(32, 52), "haul_chair": Vector2(22, 34), "haul_radio": Vector2(20, 14)}
const TINTS := [Color("8a6a4a"), Color("5f7f8f"), Color("9fc4d4"), Color("a8783c"), Color("6f8f5a"), Color("b0604a")]
const LANE := 262.0

class Piece:
	var name := ""
	var pic := ""
	var frame := 0
	var size := Vector2(30, 30)
	var tint := Color.WHITE
	var big := false
	var slides := false
	var state := "shop"              # shop, arms (theirs), ground, van, nico, house (somebody of the house has it)
	var thing: AfterThing = null
	var who: Array = []              # the Jobs that have it or come for it
	var t := 0
	var v := 0.0                     # it slides
	var talked := 0

class Job:
	var e: Enemy
	var phase := "go"                # go, lift, load, mad (he has been struck and looks for Nico)
	var piece: Piece = null
	var t := 0
	var pace := 80.0
	var lane := 0.0

var pieces: Array = []
var jobs: Array = []
var van: AfterThing
var _side := -1                      # where the van is open: towards the door
var _door := Vector2.ZERO
var _tail := Vector2.ZERO
var _came := 0                       # movers so far
var _guards := 0
var _next := 40
var _bangs := 0
var _rest := 0
var _leave := -1                     # ticks until the van leaves
var _gone := false
var _arm: Armful = null
var _mine: Piece = null
var _helper: NPC = null
var _helps: Piece = null
var _t := 0
var _home_again := 0

func dress(_r: Node) -> void:
	_side = 1 if float(row.door) > float(row.van) else -1
	_door = Vector2(float(row.door), 240)
	van = AfterThing.put(room, "van", Vector2(float(row.van), 246), {"size": Vector2(140, 74), "solid": Vector2(126, 26), "deep": 40.0, "color": Color("c9b98a"),
		"hit": func(_who): _bang(), "use": [short("call act haul"), short("call act haul"), _bang, Vector2(92, 46)]})
	van.flip = _side > 0
	if SpriteLib.has_thing("van"):
		van.y_sort_enabled = true
		for p in [["van_ramp", Vector2(-88, -11)], ["van_leaf", Vector2(-96, -17)]]:
			var part := Wing.new()
			part.pic = p[0]
			part.flip = _side > 0
			part.off = p[1]
			part.position = Vector2(p[1].x * (-1.0 if part.flip else 1.0), p[1].y)
			van.add_child(part)
	_tail = Vector2(float(row.van) + _side * 116.0, 254)
	mark(_door + Vector2(0, 6), 34.0, 12.0, 0.4)
	var pics: Array = row.get("pics", [])
	for i in row.pieces.size():
		var p := Piece.new()
		p.name = str(row.pieces[i]).trim_suffix("*")
		p.slides = str(row.pieces[i]).ends_with("*")
		p.big = i == 0
		var bits := str(pics[i]).split(":") if i < pics.size() else PackedStringArray(["haul_box"])
		p.pic = bits[0]
		p.frame = int(bits[1]) if bits.size() > 1 else 0
		p.size = SIZES.get(p.pic, Vector2(30, 30))
		p.tint = TINTS[i % TINTS.size()]
		pieces.append(p)
	_full()
	room.token_cap = maxi(1, tokens() - 1)      # there are many of them, and most have their hands full
	_guard()
	for i in most() - 1:
		_mover(_door + Vector2(-_side * (30.0 + 40.0 * i), 20.0 + 18.0 * i))
	var j: Job = jobs[0]                  # they are at it already: the first thing he sees is a man with somebody's stool
	j.e.position = room.clamp_ground(Vector2(float(row.at) + _side * 120.0, 270))
	j.piece = pieces[3]
	j.piece.who.append(j)
	_lift(j.piece)
	j.piece.t = 40

## Whoever carries is not stuck because nobody hits him; only those who look for Nico start afresh.
func stirred() -> void:
	for j in jobs:
		if j.phase == "mad" and is_instance_valid(j.e):
			j.e.start_afresh()

func _of(state: String) -> Array:
	return pieces.filter(func(p): return p.state == state)

# ---------------------------------------------------------------- who is there
func also() -> String:
	return "K" if heat >= 5 else ""

func ahead() -> Array:
	return super() + row.get("pics", []).map(func(p): return "thing:" + str(p).get_slice(":", 0))

func _movers() -> int:
	return int(row.get("movers", n("movers")))

func _guard() -> void:
	_guards += 1
	var e := put(one("K" if heat >= 5 else "B"), _tail + Vector2(_side * 34.0, 34.0), {"group": 1, "hold": true, "loud": _guards == 1})
	e.facing = _side

func _mover(at: Vector2) -> void:
	_came += 1
	var e := put(crew(3)[(_came - 1) % 3], at, {"group": 0, "power_mult": n("power", 0.55)})      # he is here to carry, not to fight
	var j := Job.new()
	j.e = e
	j.pace = e.ai_speed
	j.lane = float([0.0, 22.0, 44.0, 12.0][_came % 4])
	jobs.append(j)

func _more() -> void:
	_next -= 1
	if _next > 0 or _gone:
		return
	if standing(1).is_empty() and _guards < 2 and standing().size() < most():
		_guard()
		rouse(1)
		_next = 90
	elif _came < _movers() and standing().size() < most():
		_mover(_tail + Vector2(0, 6))
		Audio.sfx("car_door", -8.0)
		_next = 110

# ---------------------------------------------------------------- a man at work
func _work(j: Job) -> void:
	if not is_instance_valid(j.e) or j.e.dead or j.e.counted or j.e.leaving != 0:
		_drop(j)
		jobs.erase(j)
		return
	if j.phase != "mad" and j.t > 0 and j.e.seek_spot == Vector2.INF:       # that was a blow
		_drop(j)
		j.phase = "mad"
		j.t = 0
		j.e.ai_speed = j.pace
		return
	j.t += 1
	match j.phase:
		"mad":
			if (j.t > int(n("mad", 260.0)) and j.e.position.distance_to(nico.position) > 110.0 and j.e.state in ["idle", "walk"] and not _choice(j).is_empty()):
				j.phase = "go"
				j.t = 0
		"go":
			_go_for(j)
		"lift":
			j.e.seek_spot = j.e.position
			if j.piece == null or (j.piece.state in ["van", "nico", "house"]):
				_leave_it(j)
			elif j.t > 34 and _enough(j.piece):
				_lift(j.piece)
			elif j.t == 60 and j.piece.big:
				room.call_out(j.e, short("call haul other end"), 1.5)
			elif j.t > 1200:             # nobody takes the other end: something smaller then
				_leave_it(j)
				j.set_meta("small", true)
		"load":
			_load(j)

## What he may fetch now: what lies about, then what is still inside. The big one only with somebody for the other end.
func _choice(j: Job) -> Array:
	var free := func(p: Piece) -> bool: return p.who.size() < (2 if p.big else 1) and absf(p.v) < 1.0 and not (p.big and (j.has_meta("small") or jobs.size() < 2))
	var lies := _of("ground").filter(free)
	return lies if not lies.is_empty() else _of("shop").filter(free)

func _go_for(j: Job) -> void:
	if j.piece == null:
		var list := _choice(j)
		if list.is_empty():
			j.phase = "mad"
			j.t = 0
			j.e.seek_spot = Vector2.INF
			j.e.ai_speed = j.pace
			return
		j.piece = list[0]
		j.piece.who.append(j)
	var p := j.piece
	if not p.state in ["shop", "ground"]:
		_leave_it(j)
		return
	var at := _door if p.state == "shop" else p.thing.position
	if p.big and p.who.size() > 1:
		at.x += 24.0 if p.who[0] == j else -24.0
	j.e.ai_speed = n("empty")
	j.e.scripted_anim = ""
	j.e.seek_spot = at + Vector2(0, 4)
	if j.e.position.distance_to(j.e.seek_spot) < 16.0:
		j.phase = "lift"
		j.t = 1

func _enough(p: Piece) -> bool:
	return p.who.size() >= (2 if p.big else 1) and p.who.all(func(j): return j.phase == "lift")

func _lift(p: Piece) -> void:
	p.state = "arms"
	p.t = 0
	if p.thing == null:
		_make(p, _door)
		p.talked = 0
	p.thing.on_hit = Callable()
	room.withdraw("piece:%d" % p.get_instance_id())
	for j in p.who:
		j.phase = "load"
		j.t = 1
		j.e.seek_spot = j.e.position
	Audio.sfx("wood_knock", -12.0)

func _make(p: Piece, at: Vector2) -> void:
	p.thing = AfterThing.put(room, p.pic, at, {"size": p.size, "color": p.tint, "frame": p.frame, "deep": 20.0})

func _load(j: Job) -> void:
	var p := j.piece
	if p == null or p.state != "arms":
		_leave_it(j)
		return
	var lead: Job = p.who[0]
	j.e.ai_speed = n("big") if p.big else n("loaded")
	j.e.scripted_anim = "carry_walk"
	if j == lead:
		j.e.seek_spot = Vector2(_tail.x, _tail.y + j.lane * 0.4)
		if absf(j.e.position.x - _tail.x) < 14.0:
			_in(p)
	else:
		j.e.seek_spot = lead.e.position + Vector2(_side * 48.0, 1.0)
		j.e.ai_speed = n("big") * (1.6 if j.e.position.distance_to(j.e.seek_spot) > 10.0 else 1.0)

func _leave_it(j: Job) -> void:
	if j.piece != null:
		j.piece.who.erase(j)
	j.piece = null
	j.phase = "go"
	j.t = 0
	j.e.scripted_anim = ""

## A man who is struck lets go. If two have it, it is down for both.
func _drop(j: Job) -> void:
	var p := j.piece
	j.piece = null
	if p == null:
		return
	p.who.erase(j)
	if p.state != "arms":
		return
	for o in p.who.duplicate():
		o.e.seek_spot = o.e.position
		_leave_it(o)
	_ground(p)
	Audio.sfx("tin_hit" if p.pic.contains("duck") else "crate_fall", -4.0)
	room.big_word(p.name + "!", p.thing.position + Vector2(0, -66), 1.1, Color(1.0, 0.86, 0.32), 18)

func _ground(p: Piece) -> void:
	p.state = "ground"
	p.t = 0
	p.v = 0.0                        # what was on its way when somebody took it does not go on when he lets go
	p.thing.lift = 0.0
	p.thing.position = room.clamp_ground(p.thing.position)
	p.thing.on_hit = func(_who): _kick(p)
	room.offer("piece:%d" % p.get_instance_id(), short("call act carry"), short("call act carry"), p.thing, func(): _nico_takes(p), Vector2(34, 30))

func _in(p: Piece) -> void:
	p.state = "van"
	for j in p.who.duplicate():
		j.e.seek_spot = j.e.position
		j.remove_meta("small")
		_leave_it(j)
	p.thing.gone()
	p.thing = null
	Audio.sfx("wood_knock", -4.0)
	tess("in" if _of("van").size() == 1 else "half")
	_full()

## The van's picture: what is in it. Four are enough for them.
func _full() -> void:
	var k := _of("van").size()
	van.frame = clampi(4 - k, 0, 4)
	if k >= int(n("full", 4.0)) and _leave < 0:
		_leave = int(n("leaves") * 60.0)
		Audio.sfx("ride_motor")
	elif k < int(n("full", 4.0)):
		_leave = -1

# ---------------------------------------------------------------- what he can do about it
## PUNCH or KICK sends it home over the ground; the one with the asterisk goes a long way and takes whoever stands there along.
func _kick(p: Piece) -> void:
	if p.state != "ground":
		return
	p.v = _side * (330.0 if p.slides else 190.0)
	p.t = 0
	Audio.sfx("barrel_roll" if p.slides else "whoosh", -6.0)

func _slide(p: Piece) -> void:
	p.thing.position.x += p.v / 60.0
	p.v = move_toward(p.v, 0.0, (3.2 if p.slides else 5.6))
	if p.slides:
		for e in standing():
			if absf(e.position.x - p.thing.position.x) < 24.0 and absf(e.position.y - p.thing.position.y) < 18.0 and e.state in ["idle", "walk", "attack"]:
				e.take_damage_and_react(nico, {"knockdown": true, "kb": 80, "launch": 110}, e.max_hp * 0.2, _side, true)
	if (p.thing.position.x - _door.x) * _side > -26.0:
		_home(p)

func _home(p: Piece) -> void:
	p.state = "shop"
	p.v = 0.0
	p.t = 0
	for j in p.who.duplicate():
		_leave_it(j)
	if p.thing != null:
		room.withdraw("piece:%d" % p.get_instance_id())
		p.thing.gone()
		p.thing = null
	pieces.erase(p)                  # to the back of the queue: they have to carry it all the way again
	pieces.append(p)
	Audio.sfx("door_bell", -8.0)
	room.float_text(_door + Vector2(0, -50), short("call haul home"), Color(0.7, 1.0, 0.7))
	_home_again += 1
	if _home_again % 2 == 0:             # every second piece somebody inside says thank you with a bun
		room.spawn_heal(int(GameState.max_hp() * n("bun", 0.12)), _door + Vector2(_side * -30.0, 24.0))

func _nico_takes(p: Piece) -> void:
	if p.state != "ground" or _arm != null:
		return
	for j in p.who.duplicate():
		_leave_it(j)
	room.withdraw("piece:%d" % p.get_instance_id())
	p.thing.gone()
	p.thing = null
	p.state = "nico"
	_mine = p
	_arm = Armful.new(self, "carry_piece", p.pic, p.size)
	_arm.color = p.tint
	_arm.frame = p.frame
	_arm.fell = _not_mine
	_arm.set_down = _not_mine
	_arm.take()

func _not_mine() -> void:
	var p := _mine
	p.thing = _arm.thing
	_arm = null
	_mine = null
	_ground(p)

func _bang() -> void:
	if _gone:
		return
	van.shake_t = 8
	Audio.sfx("metal_clang", -6.0)
	if _rest > 0:
		return
	_bangs += 1
	if _bangs < int(n("bang")):
		return
	_bangs = 0
	_rest = int(n("bang_rest"))
	var inside := _of("van")
	if inside.is_empty():
		Audio.sfx("meow")
		room.call_from(_tail + Vector2(0, -60), "Meow.", 1.4)
		return
	var p: Piece = inside.back()
	_make(p, _tail + Vector2(_side * 8.0, 14.0))
	_ground(p)
	p.v = _side * 150.0
	Audio.sfx("crate_fall")
	room.big_word(p.name + "!", _tail + Vector2(0, -76), 1.1, Color(1.0, 0.86, 0.32), 18)
	_leave = -1
	_full()

# ---------------------------------------------------------------- somebody of the house
func _house() -> void:
	if _helper == null:
		for p in _of("ground"):
			var near := standing().any(func(e): return e.position.distance_to(p.thing.position) < 90.0)
			p.t = 0 if near or absf(p.v) > 1.0 else p.t + 1
			if p.t > int(n("home")) and _helper == null and p.who.is_empty():
				_helps = p
				_helper = room.spawn_npc("house", str(row.get("house", "towna")), _door + Vector2(0, -14), {"mode": "home", "on_job": true, "talk": false})
				later(20, _helper, says("house"))
		return
	var p := _helps
	var h := _helper
	if p != null and p.state == "ground":
		if standing().any(func(e): return e.position.distance_to(h.position) < 46.0):
			room.call_out(h, short("call haul nope"), 1.0)
			_helps = null
		elif h.position.distance_to(p.thing.position) < 14.0:
			p.state = "house"
			p.thing.on_hit = Callable()
			room.withdraw("piece:%d" % p.get_instance_id())
			for j in p.who.duplicate():
				_leave_it(j)
		else:
			_run(h, p.thing.position, 120.0)
			return
	elif p != null and p.state == "house":
		h.scripted_anim = "carry_walk"
		p.thing.position = h.position + Vector2(0, 1)
		p.thing.lift = 44.0
		if standing().any(func(e): return e.position.distance_to(h.position) < 40.0):
			_ground(p)
			_helps = null
			room.call_out(h, short("call haul nope"), 1.0)
			return
	elif p != null:
		_helps = null
	if h.position.distance_to(_door) < 14.0:
		if _helps != null and _helps.state == "house":
			_home(_helps)
		room.remove_npc(h)
		_helper = null
		_helps = null
		return
	if _helps == null:
		h.scripted_anim = ""
	_run(h, _door, 66.0 if _helps != null else 130.0)

func _run(h: NPC, to: Vector2, pace: float) -> void:
	h.vel = (to - h.position).normalized() * pace
	h.facing = 1 if to.x > h.position.x else -1

# ---------------------------------------------------------------- every tick
func tick() -> void:
	common()
	_t += 1
	_rest = maxi(0, _rest - 1)
	if standing(1).any(func(e): return not e.hold or absf(e.position.x - nico.position.x) < 150.0):
		rouse(1)
	for j in jobs.duplicate():
		_work(j)
	for p in pieces.duplicate():
		if p.state == "arms":
			var lead: Job = p.who[0]
			var mid: Vector2 = lead.e.position if p.who.size() < 2 else (lead.e.position + p.who[1].e.position) * 0.5
			p.thing.position = mid + Vector2(0, 1.0)
			p.thing.lift = 20.0 if p.big else 44.0
			_talk(p)
		elif p.state == "ground" and absf(p.v) > 0.5:
			_slide(p)
	_house()
	_more()
	if _arm != null:
		_arm.tick()
		if _arm != null and absf(nico.position.x - _door.x) < 34.0:
			var p := _mine
			_arm.gone()
			_arm = null
			_mine = null
			_home(p)
	if _leave > 0:
		_leave -= 1
		if _leave % 60 == 0:
			Audio.sfx("countdown_tick", -6.0)
	if _came >= _movers() and standing().size() == 1:
		tess("last")

## Some of the pieces have something to say about the way they are carried.
func _talk(p: Piece) -> void:
	p.t += 1
	var words: Array = row.get("talks", {}).get(p.name, [])
	if p.t % 230 == 70 and not words.is_empty():
		room.call_from(p.thing.position + Vector2(0, -p.size.y - p.thing.lift - 8.0), str(words[p.talked % words.size()]), 2.0)
		p.talked += 1

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		if _leave == 0:
			await _drives_off()
			return "lost"
		if _came >= _movers() and _guards >= 2 and standing().is_empty():
			return "won"
	return "lost"

func _drives_off() -> void:
	_gone = true
	Audio.sfx("bus_leave")
	room.call_from(_tail + Vector2(0, -70), says("off"), 2.0)
	van.footprint = Vector2.ZERO
	van.move_to(van.position.x - _side * 700.0, 210.0)
	await wait(110)

func care() -> Array:
	return [short("call bell haul"), 1 if _of("van").is_empty() else 0]

func counter() -> Array:
	if _leave > 0:
		var far := van.position.x - nico.position.x
		var bang := short("call haul bang")
		return [short("call haul leaves", ceili(_leave / 60.0)), bang if absf(far) < 150.0 else bang + "  >>" if far > 0.0 else "<<  " + bang]
	return [short("call count haul", _of("van").size()), short("call left", _movers() + 2 - down())]

func share() -> float:
	return clampf(down() / (_movers() + 2.0), 0.0, 1.0)

## What is still inside comes out by itself: the driver has gone, too.
func after(won: bool) -> void:
	if not won:
		return
	for p in _of("van"):
		_make(p, _tail + Vector2(_side * randf_range(10.0, 80.0), randf_range(0.0, 50.0)))
	van.frame = 4
	room.call_from(_door + Vector2(0, -58), says("home"), 1.8)
	await wait(108)                      # (the sheet would cut what he says in two)

func clear() -> void:
	super.clear()
	if _arm != null:
		_arm.gone()
	if is_instance_valid(_helper):
		room.remove_npc(_helper)

## The ramp and the open door of the van: things of their own, each sorted by its own foot (as on Velvet Street in Act IV).
class Wing extends Node2D:
	var pic := ""
	var off := Vector2.ZERO
	var flip := false
	func _draw() -> void:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1.0 if flip else 1.0, 1.0))
		SpriteLib.draw_thing(self, pic, 0, -off)

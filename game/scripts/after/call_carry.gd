extends LaneKind
## THIS SIDE UP: something that must not break, in both arms, through one to three streets. A blow in front makes it wobble; too many while
## it does (own.num.carry.hits, hits_4 from heat 4 on; a fall counts for two) are a crack, and with three cracks it is lost. ACTION sets it
## down and takes it up again; on a bench, a crate, a step nobody touches it, on the ground one of them kicks it. PUNCH and KICK shove, GUARD turns his back. Walking onto it takes it up again after a fall.
##
## Row: path, thing (cake clock ship plates tomato lobster swan: each has a nature of its own), says = {crack near home and more}.
## Form B: a second one waits on a shelf of the last street, and somebody has seen it.

const LANE := 280.0
const SIZES := {"cake": Vector2(30, 34), "clock": Vector2(24, 58), "plates": Vector2(24, 44), "ship": Vector2(36, 26), "tomato": Vector2(24, 40),
	"lobster": Vector2(26, 34), "swan": Vector2(34, 36)}
const SOUNDS := {"cake": "whoosh", "clock": "gong_soft", "plates": "plates", "ship": "bottle_clink", "tomato": "cloth", "lobster": "splash", "swan": "icicle"}

var arm: Armful
var cracks := 0
var trips := 1                       # how many are still to be brought
var _what := ""
var _groups: Array = []              # [room, x, men, how far along]
var _wobble := 0                     # ticks until it stands still again ..
var _last := -99
var _hits := 0                       # .. and how many blows it has had since
var _safe := 0                       # a crack was enough for this moment
var _shelves: Array = []             # [x, ring]
var _on_shelf := false
var _down := 0                       # ticks it stands on the ground
var _by_hand := false                # he has set it down himself: walking over it does not take it up
var _door: CombatMarks.Zone
var _run := 0
var _turns: Array = []
var _faced := 0
var _spun := -999                    # when the plates have last rattled because he turned
var _t := 0
var _second: Armful = null
var _pinch := 0
var _boot: CombatMarks.Zone
var _booted: Dictionary = {}         # groups whose man has had his kick: one of each
var _alone := 0
var _dong = null                     # the bubble of the clock: it goes where the clock goes

func dress(_r: Node) -> void:
	if _what == "":
		_what = str(row.thing)
		trips = 2 if form() == "B" else 1
		_place_groups()
	if arm == null:
		arm = _new_one()
	if not room.nico_hit.is_connected(_hit):
		room.nico_hit.connect(_hit)
	arm.take()
	room.token_cap = maxi(1, tokens() - 1)      # with both hands full one at a time is enough
	_on_shelf = false
	_shelves = []
	for x in street().get("shelves", []):
		if (float(x) - from_x()) * dir() > 30.0 and (to_x() - float(x)) * dir() > 30.0:
			_shelves.append([float(x), mark(Vector2(float(x), 242), 30.0, 10.0, 0.3)])
	_boot = mark(Vector2.ZERO, 26.0, 10.0, 0.6, Color(1.0, 0.45, 0.25))
	_boot.visible = false
	for i in _groups.size():
		if _groups[i][0] == path()[leg][0]:
			crowd(i, float(_groups[i][1]), int(_groups[i][2]) + (1 if heat >= 3 else 0), {"hp_mult": lerpf(n("hp", 0.7), n("hp_10", 0.9), hotter()),
				"power_mult": lerpf(n("power", 0.75), n("power_10", 0.8), hotter())})      # a shove is not a punch
	for e in standing():                  # nobody hits a man with a cake as eagerly as he would like to
		e.aggression *= lerpf(n("eager", 0.6), n("eager_10", 0.9), hotter())
	if last_leg():
		_door = mark(Vector2(to_x(), 268), 34.0, 30.0, 0.4)
		if trips == 2 and not _shelves.is_empty():
			_second = _new_one()
			_second.put_down(Vector2(_shelves.back()[0] if dir() < 0 else _shelves[0][0], 234), 14.0)

func _new_one() -> Armful:
	var a := Armful.new(self, "carry_" + _what, "carry_" + _what, SIZES[_what])
	a.fell = _fell
	a.set_down = _set_down
	a.hit = func(_who): _take_up(true)
	return a

func _place_groups() -> void:
	for i in 3:
		var at := length() * float([0.25, 0.55, 0.80][i])
		for p in path():
			var here := absf(float(p[2]) - float(p[1]))
			if at <= here:
				var x := float(p[1]) + (at if float(p[2]) > float(p[1]) else -at)
				_groups.append([str(p[0]), clampf(x, 80.0, float(Content.room(str(p[0])).width) - 80.0), 3 if i == 2 else 2])
				break
			at -= here

# ---------------------------------------------------------------- cracks
func _hit(_attacker: Actor, result: String, floored: bool, _blow: Dictionary) -> void:
	if not arm.held or result == "back":
		return
	if _t - _last < 40 and not floored:         # one flurry is one blow
		return
	_last = _t
	_hits += 2 if floored else 1
	_wobble = int(n("wobble", 200.0))
	var most_hits := n("hits_4") if heat >= 4 else float(row.get("hits", n("hits")))
	if _hits >= int(most_hits):
		crack()
	elif _safe <= 0:
		room.float_text(nico.position + Vector2(0, -84), short("call carry wobble %d" % mini(_hits, 2)), Color(1.0, 0.85, 0.45))
		Audio.sfx("bottle_clink" if _what in ["ship", "plates"] else "creak", -8.0)

func crack(by_itself: bool = false) -> void:
	if (_safe > 0 and not by_itself) or cracks >= 3:
		return
	cracks += 1
	_wobble = 0
	_hits = 0
	_safe = int(n("grace", 120.0))
	arm.frame = mini(cracks, 3)
	var at := _place()
	Audio.sfx(SOUNDS[_what])
	room.shake(4)
	room.float_text(at + Vector2(0, -78), _count(), Color(1.0, 0.62, 0.35))
	var words := says("crack")
	if words != "":
		room.call_from(at + Vector2(0, -92), words, 2.0)
	tess("crack")
	if _what == "clock":
		_strike()

func _place() -> Vector2:
	return arm.thing.position if is_instance_valid(arm.thing) else nico.position

## What is left of it, as the counter says it: CANDLES 50.
func _count() -> String:
	var left = (row.get("left", [3, 2, 1, 0]) as Array)[mini(cracks, 3)]
	return short("call carry " + _what, left if left is String else int(left))

# ---------------------------------------------------------------- down and up again
func _fell() -> void:
	_by_hand = false
	_on_shelf = false
	_down = 0

func _set_down() -> void:
	_by_hand = true
	_down = 0
	_on_shelf = false
	for s in _shelves:
		if absf(s[0] - nico.position.x) < 44.0 and nico.position.y < 290.0:
			_on_shelf = true
			arm.put_down(Vector2(s[0], 234), 14.0)
			Audio.sfx("wood_knock", -8.0)
	if last_leg() and absf(to_x() - nico.position.x) < 44.0:      # on the doorstep nobody touches it either
		_on_shelf = true
	room.offer("take", short("call act carry"), short("call act carry"), arm.thing, func(): _take_up(false), Vector2(34, 60 if _on_shelf else 34))

## A blow takes it up as well, unless one of them is so close that the blow was meant for him.
func _take_up(by_blow: bool) -> void:
	if arm.held or not alive() or not nico.state in ["idle", "walk", "run", "attack"]:
		return
	if by_blow and standing().any(func(e): return e.position.distance_to(nico.position) < 74.0):
		return
	room.withdraw("take")
	arm.take()
	_boot.visible = false
	for e in standing():
		if e.has_meta("boot"):
			e.remove_meta("boot")
			e.errand = {}
			e.errand_spot = Vector2.INF
			e.scripted_anim = ""

func _on_the_ground() -> void:
	_down += 1
	if _down == 20 and not _by_hand:
		room.offer("take", short("call act carry"), short("call act carry"), arm.thing, func(): _take_up(false), Vector2(34, 34))
	var d := nico.position - arm.thing.position
	if _by_hand and not _on_shelf and absf(d.x) > 24.0 and awake().is_empty():      # he has gone from it and nobody is left: he walks onto it, as the top of the screen says
		_by_hand = false
	if not _by_hand and _down > 30 and absf(d.x) < 20.0 and absf(d.y) < 16.0 and nico.state in ["idle", "walk", "run"]:
		_take_up(false)
		return
	var boots := standing().filter(func(e): return e.has_meta("boot"))
	_boot.visible = not boots.is_empty()
	_boot.position = arm.thing.position
	if _on_shelf or _what == "tomato" or _down < 70 or not boots.is_empty() or _down % 60 != 0:
		return
	var free := awake().filter(func(e): return not _booted.has(int(e.get_meta("group"))) and e.errand.is_empty() and not e.token and e.state in ["idle", "walk"])
	var e := nearest(free, arm.thing.position)
	if e != null:
		e.set_meta("boot", true)
		_booted[int(e.get_meta("group"))] = true
		room.errand_done.erase("call:0")
		var side := 1.0 if e.position.x > arm.thing.position.x else -1.0
		e.errand = {"kind": "call", "spots": [[arm.thing.position.x + side * 20.0, arm.thing.position.y]], "ticks": int(n("kick")), "anim": "victory", "facing": int(-side)}
		room.call_out(e, short("call carry boot"), 1.4)

func errand(e: Enemy, event: String, _i: int) -> void:
	e.remove_meta("boot")
	if event == "done" and not arm.held and not _on_shelf and is_instance_valid(arm.thing) and e.position.distance_to(arm.thing.position) < 60.0:
		crack()
		arm.thing.position = room.clamp_ground(arm.thing.position + Vector2(26.0 if e.position.x < arm.thing.position.x else -26.0, 0.0))

# ---------------------------------------------------------------- the nature of the thing
func _nature() -> void:
	match _what:
		"cake":
			_run = _run + 1 if arm.held and nico.state == "run" else maxi(0, _run - 2)
			if _run == 24:
				room.float_text(nico.position + Vector2(0, -84), short("call carry lean"), Color(1.0, 0.85, 0.45))
			if _run >= 60:
				_run = 0
				crack()
		"clock":
			if _t % 900 == 600:
				_strike()
		"plates":
			if nico.facing != _faced and arm.held:
				_faced = nico.facing
				_turns = _turns.filter(func(t): return _t - t < 30)
				_turns.append(_t)
				if _turns.size() >= 3 and _t - _spun > int(n("spin", 150.0)):      # there and back in half a second; in a fight one turns all the time
					_turns.clear()
					_spun = _t
					_hit(null, "turn", false, {})
		"ship":
			for e in awake():
				if not e.has_meta("saw") and e.position.distance_to(_place()) < 64.0 and e.state in ["idle", "walk"]:
					e.set_meta("saw", 75)
					e._release_token()
					e.hold = true
					room.call_out(e, says("near"), 1.6)
			for e in standing():
				if int(e.get_meta("saw", 0)) > 0:
					e.set_meta("saw", int(e.get_meta("saw")) - 1)
					e.hold = int(e.get_meta("saw")) > 0 and e.state in ["idle", "walk"]
		"tomato":
			for e in awake():
				if not arm.held and not e.has_meta("saw") and e.position.distance_to(_place()) < 40.0:
					e.set_meta("saw", 1)
					room.call_out(e, says("near"), 1.6)
		"lobster":
			_pinch -= 1
			for e in awake():
				var dx: float = (e.position.x - nico.position.x) * nico.facing
				if arm.held and _pinch <= 0 and dx > 0.0 and dx < 30.0 and absf(e.position.y - nico.position.y) < 14.0 and e.state in ["idle", "walk", "attack"]:
					_pinch = 100
					Audio.sfx("clack")
					room.call_from(nico.position + Vector2(nico.facing * 14.0, -88), says("pinch"), 0.9)
					e.take_damage_and_react(nico, {"hitstun": 30, "kb": 60}, e.max_hp * 0.05, nico.facing, true)
		"swan":
			for at in n_list("melts"):
				if _t == int(at):
					crack(true)

func n_list(key: String) -> Array:
	return calls.own().num.carry.get(key, [])

## It strikes, and whoever hears it comes to look.
func _strike() -> void:
	Audio.sfx("gong_soft", -4.0)
	room.call_from(_place() + Vector2(0, -104), "DONG.", 1.2)
	_dong = room.bubbles.back()
	for g in _groups.size():
		if standing(g).any(func(e): return absf(e.position.x - _place().x) < 400.0) and not roused(g):
			later(60, nearest(standing(g), _place()), says("near"))
			rouse(g)

# ---------------------------------------------------------------- the call
func tick() -> void:
	common()
	if is_instance_valid(_dong):
		_dong.spot = _place() + Vector2(0, -104)
	if arm == null:
		return
	_t += 1
	_wobble = maxi(0, _wobble - 1)
	if _wobble == 0:
		_hits = 0
	_safe = maxi(0, _safe - 1)
	arm.tick()
	for g in _groups.size():
		if standing(g).any(func(e): return not e.hold and not e.has_meta("saw") or absf(e.position.x - nico.position.x) < n("step_out")):
			if not roused(g) and _what in ["cake", "lobster", "swan", "plates"]:
				later(30, nearest(standing(g), nico.position), says("near"))
			rouse(g)
	_nature()
	way(arm.held)
	if not arm.held and is_instance_valid(arm.thing):
		_on_the_ground()
	for s in _shelves:
		s[1].visible = arm.held or (_on_shelf and absf(arm.thing.position.x - s[0]) < 4.0)
	if is_instance_valid(_door):
		_door.look(CombatMarks.USE_COL, 34.0, 30.0, 0.35 + 0.25 * sin(_t * 0.1))
	if along(nico.position.x) > length() * 0.5:
		tess("half")
	if along(nico.position.x) > length() * 0.85:
		tess("last")

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		if calls.state != "call" or get_tree().paused:
			continue
		if cracks >= 3:
			await wait(70)
			return "lost"
		_alone = 0 if still < 60 or nico.vel.length() > 20.0 else _alone + 1
		if _alone > int(n("alone", 3000.0)) and standing().is_empty():      # nobody moves any more: they have come for it themselves
			return "lost"
		if not arm.held:
			continue
		var left := (to_x() - nico.position.x) * dir()
		if last_leg() and left < 24.0 and at_peace():
			if trips <= 1:
				return "won"
			_first_is_there()
		elif not last_leg() and left < 40.0 and at_peace():
			if not await next_street():
				return "lost"
	return "lost"

## Form B: one is at the door, the other one still stands on its shelf, and two men have seen it.
func _first_is_there() -> void:
	trips = 1
	arm.put_down(Vector2(to_x(), 236))
	var first := arm
	arm = _second if _second != null else arm
	if _second == null:
		return
	first.thing.on_hit = Callable()
	arm.frame = mini(cracks, 3)
	_on_shelf = false
	_by_hand = false
	_down = 0
	room.big_word(short("call carry one more"), nico.position + Vector2(0, -100), 1.2, Color(1.0, 0.86, 0.32), 22)
	for i in 2:
		send(one("B"), -dir(), {"group": 8})

func care() -> Array:
	return [short("call bell carry"), 1 if cracks == 0 else 0]

func counter() -> Array:
	if arm == null:
		return ["", ""]
	if not arm.held and not _on_shelf and is_instance_valid(arm.thing):
		var way := arm.thing.position.x - nico.position.x
		return [_count(), short("call carry pick") if absf(way) < 60.0 else short("call carry east" if way > 0.0 else "call carry west")]
	return [_count(), short("call carry shelf") if not arm.held else short("call carry wobbles") if _wobble > 0 else ""]

func share() -> float:
	return clampf(along(nico.position.x) / length(), 0.0, 1.0) if nico != null else 0.0

func after(won: bool) -> void:
	if not won:
		return
	arm.put_down(Vector2(to_x(), 238))
	arm.thing.on_hit = Callable()
	room.call_from(Vector2(to_x(), 176), says("home"), 1.8)
	await wait(108)                      # (the sheet would cut what is said in two)

func clear() -> void:
	super.clear()
	room.withdraw("take")
	if room.nico_hit.is_connected(_hit):
		room.nico_hit.disconnect(_hit)
	for a in [arm, _second]:
		if a != null:
			a.gone()

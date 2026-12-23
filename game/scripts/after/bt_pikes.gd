extends BtGuest
## Rhea and Lou Pike, yellow rain hats (docs/after_hours/2_bigtop.md 8.3). Each of them has a copy of this script; they find each other by
## b.partner or by name. FRESH FISH!: they run to both ends of the ring and a forty-pound tuna called Brenda flies between them, 15 percent
## faster each time. Whoever steps out of the lane or jumps is safe; PUNCH or KICK in time sends her back into the one who threw her.
## Lou leads the trick, both count it. When the first of them is down, ten seconds run in which the other one may follow (star 2c).

const ENDS := [380.0, 900.0]
const RISE := 56.0                   # so far she comes down from over their heads: nobody close to the thrower meets her

var tuna: AfterThing
var strip: LaneHazard
var left := 0                        # of the ten seconds: they run on the one who still stands
var alone := false

func setup() -> void:
	super()
	words = "bt_pikes"

func due() -> int:
	return clock_of("tuna")

## The other one; null = she is not here.
func sister() -> BtGuest:
	var s: Boss = b.partner if is_instance_valid(b.partner) else null
	for a in room.actors:
		if s == null and a is Boss and a != b and a.boss_id in ["rhea", "lou"]:
			s = a
	return s.brain if s != null and s.brain is BtGuest else null

## Nobody plays catch by herself.
func marks() -> Array:
	return super() if sister() != null else []

func tick() -> bool:
	var s := sister()
	if not out and (s == null or s.out):
		clock = 1 << 30
		if s != null and not alone:
			_alone()
	elif s != null and b.boss_id == "rhea" and not out:
		tricks = s.tricks
		clock = 1 << 30
		if b.hp <= _mark() and tricks < marks().size():
			s.clock = mini(s.clock, 30)
	return super()

## Without her sister she is faster, and both of them can throw.
func _alone() -> void:
	alone = true
	b.aggression = 1.0
	b.ai_speed *= 1.2
	b.walk_speed = b.ai_speed
	b.react = 5
	b.throw_item = "fish"

func moves() -> Array:
	return super() + ([["e_throw", 2.0, 90, 300]] if alone and b.boss_id == "rhea" else [])

func ready() -> bool:
	var s := sister()
	return super() and s != null and not s.out and s.act == "" and s.b.state in ["idle", "walk"] and s.b.z <= 0.0

func clear() -> void:
	super()
	away(tuna)
	away(strip)
	tuna = null
	strip = null
	if b == null or not is_instance_valid(b) or b.boss_id != "lou":
		return
	var s := sister()
	if s != null and s.trick_on:
		s.clear()
		s.trick_on = false

# ---------------------------------------------------------------- ten seconds
func tap_out() -> void:
	super()
	var s := sister()
	if s == null or visit >= 0:
		return
	if not s.out:
		s._ten_seconds()
	elif left > 0:
		show.count("both")

func _ten_seconds() -> void:
	left = int(tn("tuna", "both_within", 600.0))
	show.air("clock")
	var hud: Node = world.hud
	while left > 0:
		if left % 60 == 0:
			hud.set_timer(str(left / 60), str(tent.own().get("stars", {}).get("bt_2c", "")))
			Audio.sfx("countdown_tick", -6.0, 0.0)
		if not await ticks(1):
			break
		left -= 1
	if is_instance_valid(hud):
		hud.set_timer("")

# ---------------------------------------------------------------- FRESH FISH!
func trick() -> void:
	var s := sister()
	if s == null:
		return
	s.trick_on = true
	var y := clampf(nico().position.y, 234.0, 330.0)
	var west := b.position.x < s.b.position.x
	_run_to(self, float(ENDS[0 if west else 1]), y, 1 if west else -1)
	_run_to(s, float(ENDS[1 if west else 0]), y, -1 if west else 1)
	if not await when(func(): return arrived() and s.arrived(), 200) and over():
		return
	safe = false
	s.safe = false
	b.heavy = false
	s.b.heavy = false
	act = "stand"
	s.act = "stand"
	pose = "carry"
	b.overhead = 20.0
	tuna = AfterThing.put(room, "tuna", b.position + Vector2(0, 1), {"size": Vector2(44, 16), "color": Color("6d8fb0"), "lift": 50.0})
	tell(0)
	Audio.sfx("tell_heavy", -4.0, 0.0)
	var half := tn("tuna", "lane", 14.0)
	strip = LaneHazard.strip(room, Rect2(edge(-1), y - half, edge(1) - edge(-1), half * 2.0), {"warn": pair("tuna", "warn"), "look": "gold",
			"act": "mark", "active": 1 << 20, "arrow": Vector2(look, 0)})
	tent.hint_once("bt_hint_2")
	while strip.t < strip.warn:
		if not await ticks(1):
			return
		tuna.position = b.position + Vector2(0, 1)
		if not _stands(self):
			await _drops()                # floored with a tuna in her arms
			return
	await _catch(s)

func _run_to(g: BtGuest, x: float, y: float, faces: int) -> void:
	g.spot = Vector2(x, y)
	g.gait = 220.0
	g.look = faces
	g.pose = ""
	g.safe = true
	g.b.heavy = true
	g.act = "go"

func _stands(g: BtGuest) -> bool:
	return is_instance_valid(g.b) and not g.out and g.b.state in ["idle", "walk", "run", "hurt"]

## To and fro, faster each time, until somebody misses her.
func _catch(s: BtGuest) -> void:
	var from: BtGuest = self
	var to: BtGuest = s
	var v := tn("tuna", "speed", 200.0)
	for n in int(tn("tuna", "crossings", 4.0)):
		from.pose = "throw"
		from.b.overhead = 0.0
		Audio.sfx("throw")
		var end := await _fly(from, to, v)
		if end == "over":
			return
		if end == "back":
			await _returned(from, v * tn("returns", "speed", 1.3))
			return
		if end == "hit" or not _stands(to):
			await _drops()
			return
		from.pose = ""
		Audio.sfx("tuna_slap")
		to.pose = "carry"
		if to.b.boss_id == "rhea":
			to.pose = "swing"
			if n == 0:
				tell(1, 1.0)
		var next := from
		from = to
		to = next
		v *= tn("tuna", "gain", 1.15)
	tuna.lift = 50.0                      # and Lou has her again
	tuna.position = from.b.position + Vector2(0, 1)
	from.pose = "carry"
	if await ticks(30):
		away(tuna)

## One crossing. "there" she has arrived, "back" Nico has struck her in time, "hit" she met him, "over" the fight is over.
func _fly(from: BtGuest, to: BtGuest, v: float) -> String:
	var dir := 1 if to.b.position.x > from.b.position.x else -1
	var x0 := from.b.position.x
	var x := x0 + dir * 16.0
	var goal := to.b.position.x - dir * 14.0
	tuna.position.y = strip.position.y + 1.0
	tuna.flip = dir < 0
	tuna.frame = 0
	strip.arrow = Vector2(dir, 0)
	var half := tn("tuna", "lane", 14.0)
	while (goal - x) * dir > 0.0:
		if not await ticks(1):
			return "over"
		x += dir * v * Actor.DT
		tuna.position.x = x
		var high := 1.0 - minf(absf(x - x0) / RISE, 1.0)
		tuna.lift = 18.0 + 34.0 * high * high
		if high > 0.0:
			continue
		var p := nico()
		var ahead := (p.position.x - x) * dir
		if absf(p.position.y - strip.position.y) > half or ahead > tn("returns", "reach", 64.0) or ahead < -20.0:
			continue
		if ahead > -8.0 and p.facing == -dir and _struck(p):
			return "back"
		if absf(ahead) < 20.0 and p.z < 14.0:
			var res := hit_nico(tn("tuna", "hit", 0.08), dir, {"sfx": "tuna_slap"}, from.b)
			if res != "miss":
				return "hit"
	return "there"

## PUNCH or KICK a moment ago, as in the rule of the evening (own.num.returns).
func _struck(p: Player) -> bool:
	return p.control_enabled and not p.dead and not p.state in ["knockdown", "getup", "hurt", "dizzy"] \
			and p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) <= int(tn("returns", "window", 14.0))

## Return to sender.
func _returned(to: BtGuest, v: float) -> void:
	show.count("tuna")
	show.air("return")
	tell(2, 1.2)
	Audio.sfx("tuna_slap", 2.0)
	Audio.sfx("bat_crack", -4.0)
	room.spawn_fx("hit_heavy", Vector2(tuna.position.x, tuna.position.y - 24.0), 0.0)
	room.do_hitstop(6)
	var dir := 1 if to.b.position.x > tuna.position.x else -1
	tuna.flip = dir < 0
	strip.arrow = Vector2(dir, 0)
	while (to.b.position.x - tuna.position.x) * dir > 8.0:
		if not await ticks(1):
			return
		tuna.position.x += dir * v * Actor.DT
	if not to.out:
		cost(to.b, tn("tuna", "back", 0.12), dir, {"sfx": "tuna_slap"})
	show.answer(to.b.boss_id)
	crowd()
	if not await when(func(): return to.b.lying or to.b.state in ["idle", "walk"], 60) and over():
		return
	tell(3 if to.b.boss_id == "lou" else 4)
	await _drops()

## She lies there, one eye on Nico.
func _drops() -> void:
	away(strip)
	tuna.frame = 1
	tuna.lift = 0.0
	Audio.sfx("tuna_slap", -6.0, 0.1)
	room.spawn_fx("dust", tuna.position, 0.0)
	var s := sister()
	if s != null and s.trick_on:
		s.clear()
	act = ""
	pose = ""
	await ticks(60)

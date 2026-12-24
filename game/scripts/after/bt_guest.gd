class_name BtGuest
extends Act4Boss
## A guest of the Big Top: an old friend or foe with a hat and one trick of his own. A guest is a script
## res://scripts/after/bt_<name>.gd with `extends BtGuest`. The body is the ordinary Boss: he walks, guards and hits with his old moves
## (Boss.MOVESETS), his numbers stand in own.guests. What is added here: his level, the clock of his own trick, the marks his health
## stops at until the trick has been played, and the end: nobody is knocked out in the tent, he taps out (min_hp 1).
##
## A guest overrides trick() and, where he needs them, the functions of Act4Boss (call super in setup, tick and was_hit).
##
##   func trick() -> void:                      his own trick, from the word in capitals to the end; it may wait:
##       say("ORDER UP!")
##       if not await ticks(20): return             false = the fight is over, leave at once
##       ..
##       show.count("pancake"); show.answer(id)

const HATS := {"duke": ["chef", 1.19], "rhea": ["rain", 1.02], "lou": ["rain", 1.0], "otto": ["bowler", 1.16], "jett": ["goggles", 1.0],
	"kowal": ["nightcap", 1.05], "mae": ["feathers", 1.0], "birdie": ["crown51", 1.08], "benny": ["towel_neck", 1.12]}

## What the body does while a trick runs, or while he stands wide open, is said with `act`; the brain sees to it in every tick, also after a
## blow. Whatever a trick has changed or put into the ring is put right in clear(), which is called on every way out of it.
##
##       act = "go"; spot = at; gait = 220.0        he runs there (arrived()), then stands there in `pose`
##       if not await open_for(90, "dizzy"): return    he stands and can be hit, whatever happens to him
##       tell(2)                                    row 2 of his own bubbles (`words`), whoever has to say it
##       cost(b, 0.12, 1)                           a share of his health, and he falls; hit_nico(0.08, dir) the same for Nico, who may guard

const TIRED := {"duke_spin": 40, "otto_slam": 36, "jett_dash": 26, "jett_flip": 18}      # ticks without a new attack after these, as ever

var id := ""
var words := ""                      # his row of bubbles, "bt_duke"
var clock := 420                     # ticks of free fight until his trick is due
var pace := 1.0                      # times his clocks: shorter in the open ring
var visit := -1                      # 0 or more: he only looks in (evening 8): his trick comes once, short, after so many ticks
var tricks := 0                      # how often it has been played
var trick_on := false
var out := false                     # he has tapped out
var act := "":                       # "" he fights, "stand", "go" (to `spot`, `gait` units a second), "off" (the trick moves him itself)
	set(v):
		if (v == "") != (act == "") and is_instance_valid(b):
			if v != "":
				_guard = b.guard_chance
				b.guard_chance = 0.0
			else:
				b.guard_chance = _guard
		act = v
var pose := ""                       # .. how he stands there
var look := 0                        # .. which way he faces; 0 = towards Nico
var spot := Vector2.ZERO
var gait := 80.0
var safe := false                    # nobody can touch him
var firm := false                    # blows hurt him, but he does not fall
var _guard := 0.0
var _waits := 0
var show: BtShow:
	get: return After.parts.bigtop.show
var tent: AfterPart:
	get: return After.parts.bigtop

# ---------------------------------------------------------------- to be overridden
func trick() -> void:
	pass

## The one place that tidies up after trick(), however it ended: things out of the ring, the body as it was. Call super.
func clear() -> void:
	act = ""
	pose = ""
	look = 0
	safe = false
	firm = false
	if is_instance_valid(b):
		b.scripted_anim = ""
		b.heavy = false
		b.overhead = 0.0

## Ticks until the next one: own.num.<group>.first and .every (clock_of), shorter in the open ring ("guest_clock").
func due() -> int:
	return 720

func clock_of(group: String) -> int:
	return int(tn(group, "first" if tricks == 0 else "every", 720.0) * pace)

## Both must be on their feet before he begins; a guest who needs more (a sister, an empty curb) says so here.
func ready() -> bool:
	return b.state in ["idle", "walk"] and b.z <= 0.0 and nico().state in ["idle", "walk", "run", "guard", "attack"]

# ---------------------------------------------------------------- coming and going
## Through the curtain to his place, hat on. The words of the first time and Birdie's call are bigtop.gd's. After AGAIN he stands there
## already. False = the evening is over.
func enter(r: int) -> bool:
	var to := Vector2(b.position.x, 264.0)
	b.hold = true
	if tent.tries == 0:
		b.modulate.a = 0.0
		if not await _stride(to, 64.0, r):
			return false
		if not await _hat_right(r):
			return false
	b.position = to
	b.facing = 1 if nico().position.x > to.x else -1
	return tent.mine(r)

## A scene holds everybody still, also whoever is just falling: these two still have to get up.
func _stir(on: bool) -> void:
	for x in [b, b.partner if is_instance_valid(b) else null]:
		if x != null and is_instance_valid(x):
			x.set_meta("cutscene_active", on)

func _both_stand() -> bool:
	return [b, b.partner if is_instance_valid(b) else null].all(func(x): return x == null or not is_instance_valid(x) or x.state in ["idle", "walk"])

## It is over, and nobody has lost much: he lies there for a moment, gets up, puts the hat straight and gives Nico his hand. Any button
## makes it shorter.
func goodbye(r: int) -> bool:
	b.hold = true
	_stir(true)
	if not b.state in ["idle", "walk"] and not await tent.tap_wait(70.0 / 60.0, r) or not is_instance_valid(b):
		return false
	b.lie_time = 0
	if b.partner != null and is_instance_valid(b.partner):      # the sisters get up together
		b.partner.hold = true
		b.partner.lie_time = 0
	await tent.until(room, _both_stand, 2.5)
	_stir(false)
	if not tent.mine(r) or not await _hat_right(r):
		return false
	var p := nico()
	await tent.until(room, func(): return p.state in ["idle", "walk", "run", "guard"], 1.5)
	if not tent.mine(r):
		return false
	var side := 1 if p.position.x >= b.position.x else -1
	if b.partner != null and is_instance_valid(b.partner):      # never between the two sisters
		side = 1 if b.position.x > b.partner.position.x else -1
	if absf(b.position.x + side * 27.0 - 640.0) > 280.0:
		side = -side
	await room.walk_to(p, room.clamp_ground(b.position + Vector2(side * 27.0, 1.0)), 130.0)
	if not tent.mine(r) or not is_instance_valid(b):
		return false
	p.facing = -side
	b.facing = side
	tent.pose(p, "offer")
	tent.pose(b, "offer" if b.has_pose("offer") else "talk")
	Audio.sfx("cloth", -4.0)
	var ok: bool = await tent.tap_wait(0.8, r, 20)
	if is_instance_valid(p):
		tent.pose(p, "")
	if is_instance_valid(b):
		tent.pose(b, "")
	return ok

## He walks by himself, whatever his head would rather do.
func _stride(to: Vector2, speed: float, r: int) -> bool:
	b.scripted_anim = "walk"
	var least := INF
	var held_up := 0                     # Nico stands where he wants to go: two bodies do not share a place, so he is there when he gets no nearer
	while is_instance_valid(b) and b.position.distance_to(to) > 1.0 and held_up < 40:
		if not b.get_tree().paused:
			b.position = b.position.move_toward(to, speed / 60.0)
			b.modulate.a = minf(1.0, b.modulate.a + 0.08)
			var far := b.position.distance_to(to)
			held_up = 0 if far < least - 0.2 else held_up + 1
			least = minf(least, far)
		await b.get_tree().physics_frame
		if not is_instance_valid(b) or not b.is_inside_tree() or not tent.mine(r):
			return false
	b.scripted_anim = ""
	b.modulate.a = 1.0
	return tent.mine(r)

## One hand to the hat: it hops, and sits.
func _hat_right(r: int) -> bool:
	if b.hat == "":
		return tent.mine(r)
	var size := b.hat_size
	Audio.sfx("cloth", -10.0)
	for i in 14:
		b.hat_size = size * (1.0 + 0.16 * sin(PI * (i + 1) / 14.0))
		await b.get_tree().physics_frame
		if not is_instance_valid(b) or not b.is_inside_tree() or not tent.mine(r):
			return false
	b.hat_size = size
	return true

# ---------------------------------------------------------------- the common part
func setup() -> void:
	id = b.boss_id
	b.min_hp = 1
	b.combo_limit = 6
	if tent.no < 1 or tent.no > 8:
		pace = tn("open", "guest_clock", 1.0)

func begin() -> void:
	clock = due() if visit < 0 else visit

## His old moves. A guest who has given one up for his new trick leaves it out here.
func moves() -> Array:
	return Boss.MOVESETS.get(b.script_id, [])

func tick() -> bool:
	if out:
		_lies()
		return false
	b.min_hp = _mark()
	if b.evade_cd > 0:
		b.evade_cd -= 1
	if not tent.fighting():
		return true
	if safe:
		b.invuln = maxi(b.invuln, 2)
	if b.hp <= b.min_hp and tricks < marks().size():
		clock = mini(clock, 30)
	if act != "":
		_carry_out()
		return false
	if trick_on:
		return true
	if b.hp <= 1 and tricks >= marks().size():
		tap_out()                    # it was not a blow of the usual kind that finished him
		return false
	if clock > 0:
		clock -= 1
		_waits = 0
	elif ready():
		_waits += 1
		if _waits > 600 or not _somebody_elses_turn():
			_play()
	return act == ""

## One trick at a time in the ring: a second word in capitals would only drown the first.
func _somebody_elses_turn() -> bool:
	for a in room.actors:
		if a != b and a is Boss and a.brain is BtGuest and a.brain.trick_on:
			return true
	return false

func _carry_out() -> void:
	b.evade_cd = maxi(b.evade_cd, 2)
	b.pending_attack = ""
	if b.state == "guard":
		b.set_state("idle")
	if act == "off" or not b.state in ["idle", "walk", "run"]:
		return
	b.intent = "approach"
	if act == "go" and not arrived():
		b.scripted_anim = ""
		b._move_toward(spot, gait)
		if gait > 130.0 and b.state == "walk":
			b.set_state("run")
		return
	b.vel = b.vel.move_toward(Vector2.ZERO, 900.0 * Actor.DT)
	b.facing = look if look != 0 else (1 if nico().position.x >= b.position.x else -1)
	b.scripted_anim = pose

func arrived() -> bool:
	return b.position.distance_to(spot) <= 5.0

## He has tapped out: as long as his partner fights on he stays where he fell, then he gets up.
func _lies() -> void:
	if b.state in ["idle", "walk", "run"]:
		b.vel = b.vel.move_toward(Vector2.ZERO, 900.0 * Actor.DT)
	var other: Boss = b.partner if is_instance_valid(b.partner) else null
	b.lie_time = 1 << 20 if tent.fighting() and other != null and other.brain is BtGuest and not other.brain.out else 34

func update() -> void:
	if b.tired > 0:
		b.tired -= 1
		b.pending_attack = ""
		if b.tired % 20 == 0:
			room.spawn_fx("sweat", Vector2(8, -b.height), 0.0, b, 20)

func attack_over(what: String) -> void:
	b.tired = int(TIRED.get(what, 0))

func _play() -> void:
	trick_on = true
	tricks += 1
	show.air("trick")
	await trick()
	clear()
	trick_on = false
	clock = due() if visit < 0 else 1 << 30

## Whoever lies there and is out is left alone.
func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	return -1.0 if out else raw

func soften(d: Dictionary) -> Dictionary:
	if not firm:
		return d
	var light := d.duplicate()
	light.erase("knockdown")
	light.erase("guard_break")
	light["kb"] = 0
	b.combo_hits = 0
	return light

func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	if not out and b.hp <= 1 and tricks >= marks().size():
		tap_out()

## Shares of his health at which he stops until his trick has been played once more: every main event shows it three times. Whoever only
## looks in shows it once, however quickly he is beaten.
func marks() -> Array:
	return [tn("company", "visit_at", 0.4)] if visit >= 0 else tent.own().get("num", {}).get("trick_at", [])

func _mark() -> int:
	return int(b.max_hp * float(marks()[tricks])) if tricks < marks().size() else 1

func tap_out() -> void:
	out = true
	trick_on = false
	b.hold = true
	b.pending_attack = ""
	tent.guest_out(self)

# ---------------------------------------------------------------- tools for a trick
## Is the fight over, for him or for Nico? Whoever waits in trick() asks through ticks().
func over() -> bool:
	return out or b == null or not is_instance_valid(b) or not b.is_inside_tree() or room == null or not tent.fighting()

## The fight stands still: a menu, a box, the moment of a hard blow.
func _still() -> bool:
	return b.get_tree().paused or room.hitstop > 0 or world.is_sim_paused()

## Waits so many ticks of play. False = the fight is over: leave trick() at once.
func ticks(count: int) -> bool:
	var i := 0
	while i < count:
		if over():
			return false
		if not _still():
			i += 1
		await b.get_tree().physics_frame
	return not over()

## Waits until something holds, at most `limit` ticks. False = the fight is over, or it took too long (over() says which).
func when(cond: Callable, limit: int) -> bool:
	for i in limit:
		if over():
			return false
		if not _still() and cond.call():
			return true
		await b.get_tree().physics_frame
	return false

## He stands there for so many ticks and can be hit; if he is floored he gets up and goes on standing.
func open_for(count: int, how: String = "") -> bool:
	pose = how
	act = "stand"
	return await ticks(count)

## A number of the tent: own.num.<group>.<key>; pairs are [normal, relaxed].
func tn(group: String, key: String, fallback: float = 0.0) -> float:
	return tent.num(group, key, fallback)

## The same as it stands in the data, a pair for LaneHazard.
func pair(group: String, key: String) -> Variant:
	return tent.own().get("num", {}).get(group, {}).get(key, 70)

## Where the curb is, on the side of -1 or 1.
func edge(side: int) -> float:
	var ring: Array = tent.own().get("lists", {}).get("ring", [344, 936])
	return float(ring[0] if side < 0 else ring[1])

## Row `i` of his bubbles, said by the one whose name stands there. It is heard even when three others are talking.
func tell(i: int, secs: float = 1.8) -> void:
	var rows: Array = Content.bubbles.get(words, [])
	if i >= rows.size():
		return
	var who: Actor = nico() if str(rows[i][0]) == "nico" else null
	for a in room.actors:
		if who == null and a is Boss and a.boss_id == str(rows[i][0]):
			who = a
	if who == null:
		return
	var text := Story.format_text(str(rows[i][1]))
	if who.state == "knockdown":           # a bubble leaves whoever falls: said from the floor it belongs to the place
		room.call_from(who.position + Vector2(0, -24), text, secs)
		return
	var open: Array = room.bubbles.filter(func(x): return is_instance_valid(x) and not x.is_queued_for_deletion() and x.who != who)
	if open.size() >= 3:
		open[0].queue_free()
	room.call_out(who, text, secs)

## Takes a share of somebody's full health and floors him, whatever he is doing just now.
func cost(who: Actor, part: float, dir: int, how: Dictionary = {}) -> void:
	who.invuln = 0
	var d := {"power": 0.0, "knockdown": true, "unblockable": true, "kb": 130, "launch": 190, "hitstun": 30, "sfx": "punch_heavy", "fx": "hit_heavy", "hitstop": 6, "shake": 3}
	d.merge(how, true)
	who.receive_hit(room.hazard_actor, d, who.max_hp * part / maxf(who.defense_factor() * who.incoming_mult(), 0.05), dir)

## His own trick reaches Nico: "hit", "block" (he may guard), "perfect" or "miss".
func hit_nico(part: float, dir: int, how: Dictionary = {}, from: Actor = b) -> String:
	var p := nico()
	var d := {"power": 0.0, "knockdown": true, "kb": 150, "launch": 170, "hitstun": 30, "sfx": "punch_heavy", "fx": "hit_heavy", "hitstop": 5, "shake": 3}
	d.merge(how, true)
	return p.receive_hit(from, d, p.max_hp * part / maxf(p.defense_factor() * p.incoming_mult(), 0.05), dir)

## The tiers jump up, or clap, and sit down again.
func crowd(what: String = "up") -> void:
	Audio.sfx("crowd_ooh" if what == "up" else "crowd_cheer", -4.0)
	if room.vis != null and room.vis.life != null:
		for side in ["crowd_w", "crowd_e"]:
			room.vis.life.play(side, what, "sit")

## Out of the ring with it, if it is still there (it may have been freed: no type for the argument).
static func away(thing) -> void:
	if is_instance_valid(thing):
		if thing is AfterThing:
			thing.gone()
		elif thing is LaneHazard:
			thing.cancel()
		elif thing is Node:
			thing.queue_free()

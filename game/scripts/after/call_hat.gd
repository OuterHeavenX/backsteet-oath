class_name CallHat
extends CallKind
## A MAN IN A HAT: one of eight, and each has one idea that lives in his hat (hat_man.gd, hat_<xx>.gd). Two men stand with him, two more come at
## two thirds of his health and two at one third. The last blow takes his hat, he sits down on the curb and says what nobody told him, and one
## gesture on one button ends it: ZIPPER, WIPE IT OFF, PULL IT, CLAP, SCREW IT IN, SALUTE, PULL HIM UP, SIT DOWN. Then he keeps the lamp
## (kind.keeper). When he is met again he has fewer words, and Nico holds out the pencil.

const BRAIN := "res://scripts/after/hat_%s.gd"
## Which prize lies on the shelf afterwards (own.prizes in lamps.json).
const SHELF := {"oq": "burger", "cm": "admiral", "iy": "whistle", "nm": "mirror", "ul": "candles", "fr": "corporal", "bw": "lobster", "up": "swan"}
const SLOW := 30

var man: Boss = null
var brain: HatMan = null
var on := false                      # the fight runs
var fallen := false
var again := false                   # he has been here before
var due := 0                         # men who are on their way
var hat: LooseHat = null             # the one that lies in front of Nico
var _waves := 0
var _gap := 0
var _side := 1

func code() -> String:
	return str(row.id).get_slice("_", 2)

func ahead() -> Array:
	return super() + Ahead.of("hat_" + code()) + ["foe:" + boss_id()]

func also() -> String:
	return "BF"

func boss_id() -> String:
	return str(row.comes[0])

func strength() -> Dictionary:
	var s := super.strength()
	s["drops"] = []
	return s

## His health grows with Nico, and only a little with the heat: a fight lasts a minute and a half to three at any heat, no longer than the
## record (own.num.hat.health_<xx>).
func dress(r: Node) -> void:
	again = int(calls.known(str(row.id))[0]) > 0
	var tier := int(Pay.foes(int(Content.enemies.district_tier.get(str(r.district), 1)), 0).tier)
	var at := Vector2(float(row.x[0]), 272)
	man = put(boss_id(), at, {"brain": BRAIN % code(), "hat": "", "hold": true, "no_ng": true,
		"power_mult": Content.tier_mult("power", int(super.strength().tier)) * n("power", 0.75),
		"hp_mult": Content.tier_mult("hp", tier) * n("health_" + code(), 1.0) * (1.0 + heat * n("health_heat", 0.05)) / float(super.strength().hp_mult)})
	brain = man.brain
	man.wear_hat(brain.wears())
	man.facing = 1 if float(row.at) > at.x else -1
	var ids := gang(2)
	for i in ids.size():
		put(ids[i], at + Vector2(46.0 if i == 0 else -46.0, 20.0 if i == 0 else -16.0), {"hold": true})
	brain.dress(r)

## His men: at most two sheets.
func gang(count: int) -> Array:
	var ids: Array = []
	for i in count:
		ids.append(one("B" if (i + _waves) % 2 == 0 else "F"))
	return ids

func play() -> String:
	var a0 := float(row.arena[0])
	var a1 := float(row.arena[1])
	await until(func(): return _seen(), int(n("waits", 900.0)))
	if not alive():
		return "lost"
	await _meet()
	if not alive():
		return "lost"
	var x: float = nico.position.x
	room.set_arena(minf(a0, x - 40.0), maxf(a1, x + 40.0))
	calls.world.boss_bar([man])
	Audio.sfx("boss_intro", -8.0)
	on = true
	room.token_cap = maxi(1, tokens() - 1)       # one of those who may strike at once is he
	notice()
	brain.start()
	if not await until(func(): return fallen):
		return "lost"
	await wait(SLOW)
	Engine.time_scale = 1.0
	return "won" if alive() else "lost"

func decided() -> bool:
	return fallen

## Nico is close, or has struck somebody, or thrown something.
func _seen() -> bool:
	return absf(nico.position.x - man.position.x) < n("sees", 140.0) or men.any(func(e): return is_instance_valid(e) and e.hp < e.max_hp)

func _meet() -> void:
	nico.vel = Vector2.ZERO
	man.facing = 1 if nico.position.x > man.position.x else -1
	if again:
		speak(man, str(row.comes[2]))
	else:
		await calls.world.say_lines([row.comes])

## A bubble over somebody's head that is long enough to be read; the oldest of the others makes room for it.
func speak(who: Actor, text: String) -> void:
	calls.make_room(room, who)
	room.call_out(who, Story.format_text(text), calls.reading(text))

func tick() -> void:
	if not on or not is_instance_valid(man):
		return
	var f := float(man.hp) / maxf(1.0, man.max_hp)
	if _waves < 2 and f <= [0.667, 0.334][_waves]:
		_waves += 1
		due += 2
	_gap -= 1
	if due > 0 and _gap <= 0 and standing().size() < most():
		due -= 1
		come()

## One of his men walks in. He has his supper in his pocket.
func come() -> Enemy:
	_gap = 50
	_side = -_side
	return send(gang(2)[due % 2], _side, {"drops": [{"heal": int(GameState.max_hp() * n("snack", 0.18))}]})

## What a glance at the top tells: how many candles still burn, how often he has been removed.
func counter() -> Array:
	return [brain.counts() if brain != null else "", ""]

## With him it is three, and no more at any heat.
func most() -> int:
	return mini(3, super.most())

func share() -> float:
	return 1.0 - float(man.hp) / maxf(1.0, man.max_hp) if is_instance_valid(man) else 0.0

# ---------------------------------------------------------------- the last blow
## His health is gone: slow motion, the hat turns through the air and lands in front of Nico.
func fell() -> void:
	if fallen:
		return
	fallen = true
	on = false
	due = 0
	room.set_cutscene(true)
	room.clear_lane_hazards()
	room.clear_arena()
	for e in men:
		if is_instance_valid(e):
			e.set_meta("cutscene_active", true)
	man.counted = true
	man.team = Actor.TEAM_NEUTRAL
	man.lie_time = 30
	brain.end()
	if brain.topples() and man.state != "knockdown":
		man.set_state("knockdown")
		man.z = maxf(man.z, 0.5)
		man.vz = 130.0
	if brain.flies():
		throw_hat()
	Audio.sfx("ko", -4.0)
	calls.world.boss_bar(null)
	Engine.time_scale = 0.4

## The hat turns over in the air and comes down in front of Nico.
func throw_hat(id: String = "", from: Vector2 = Vector2.INF) -> void:
	var what := id if id != "" else man.hat
	if id == "":
		man.wear_hat("")
	var at: Vector2 = from if from != Vector2.INF else man.position
	var to: Vector2 = room.clamp_ground(nico.position + Vector2(nico.facing * 26.0, 6.0))
	hat = LooseHat.fly(room, what, at, 46.0, (to - at) / 1.04, 230.0, -1)

# ---------------------------------------------------------------- what comes after it
func after(won: bool) -> void:
	if not won or not alive() or not is_instance_valid(man):
		return
	keeper = man
	room.set_cutscene(true)
	room.focus_camera(brain.curb().x)
	await brain.sit()
	if not alive():
		return
	var falls: Array = row.get("falls", [])
	if again:
		var his := falls.filter(func(l): return str(l[0]) == boss_id())
		await calls.world.say_lines(his.slice(his.size() - 1))
	else:
		await calls.world.say_lines(falls)
	if not alive() or not await until(func(): return brain.seated, 150) and not alive():
		return
	if again:
		await _pencil()
	else:
		await brain.act(str(row.act))
	if not alive():
		return
	hands(false)
	if not GameState.has_prize(SHELF[code()]):
		After.prizes.give(SHELF[code()])
	if is_instance_valid(hat):
		Audio.sfx("pickup")
		room.remove_thing(hat)
	if not again:
		await calls.world.say_lines(row.get("after", []))
	if alive() and is_instance_valid(man):
		room.release_camera()
		man.scripted_anim = ""

## His hands are free for the gesture (true), or the scene goes on (false).
func hands(free: bool, nicos: String = "") -> void:
	room.set_cutscene(not free)
	nico.set_calm({"speed": 0.0, "pose": nicos, "keys": [], "drop": false} if free else {})
	if not free:
		nico.scripted_anim = nicos

## The second time he knows how it ends.
func _pencil() -> void:
	hands(true, "offer")
	if not await gesture(short("hat pencil"), man.position):
		return
	Audio.sfx("paper")
	man.scripted_anim = "one_knee"
	await wait(30)

func clear() -> void:
	Engine.time_scale = 1.0
	if brain != null:
		brain.end()
		brain.out = true
	if calls.world.hud != null:
		calls.world.boss_bar(null)

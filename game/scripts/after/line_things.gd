class_name LineKit
extends LineStop
## What the stops of ticket checks, barriers, trunks, lost people, tea, dark and levers have in common (stop_check gate trunks lost tea dark
## box .gd extend this instead of LineStop): the small end before the coins fly, poses for people who wait, words a little later, lights and
## marks that go again, a blow into the air as a tap on a shoulder, the shelf of hats.
##
##   pose(e, "watch")                 he is busy with that until he is struck or notice() is called
##   await ending()                   the last ones on the floor sit up, put their caps straight and say goodbye. False = this try is over
##   later(50, e, "It suits you.")    words over a head (or at a place, a Vector2) in so many ticks
##   if struck_air():                 he has pressed PUNCH or KICK since the last time somebody asked
##   mark(at, 40, 14)  glow(e, 60)    a ring on the floor, a light: clear() takes them away
##   words("lost", "again")           own.stop_says.<stop>.<key>
##
## A stop that overrides tick() or clear() calls super.

const HATS := ["bowler", "bonnet", "fez", "boater", "tophat", "nightcap", "lampshade", "sailor"]
const LAMP := Color(1.0, 0.85, 0.55)

var t := 0                           # ticks of play since it began
var figures: Array = []              # people who do not fight: NPC
var _said_later: Array = []
var _marks: Array = []
var _glows: Array = []
var _things: Array = []
var _press := -1
var _dark := -1.0                    # how light it was before we changed it

func tick() -> void:
	t += 1
	for row in _said_later.duplicate():
		row[0] -= 1
		if row[0] <= 0:
			_said_later.erase(row)
			if row[1] is Vector2:
				room.call_from(row[1], row[2])
			elif is_instance_valid(row[1]) and not row[1].dead:
				room.call_out(row[1], row[2], 1.8)

func clear() -> void:
	for z in _marks:
		if is_instance_valid(z):
			z.queue_free()
	for g in _glows:
		if g.has("spr") and is_instance_valid(g.spr):
			g.spr.queue_free()
			room.vis.glows.erase(g)
	for a in _things:
		if is_instance_valid(a):
			a.gone()
	for f in figures:
		_fade(f)
	if _dark >= 0.0:
		room.vis.set_darkness(_dark, 0.5)
	Story.world.hud.set_timer("")

func _fade(f) -> void:
	if not is_instance_valid(f) or f.is_queued_for_deletion():
		return
	var r: Node = f.room
	r.npcs.erase(f)                      # nobody can speak to him any more
	var tw: Tween = f.create_tween()
	tw.tween_property(f, "modulate:a", 0.0, 0.45)
	tw.tween_callback(func(): r.remove_actor(f))

# ---------------------------------------------------------------- words
func words(stop: String, key: String) -> Variant:
	return line.own().get("stop_says", {}).get(stop, {}).get(key, "")

func later(ticks: int, who: Variant, text: String) -> void:
	_said_later.append([ticks, who, text])

## One of own.says_more, whoever says it; never the same twice in a stop while there are others.
func one_of(key: String) -> String:
	var all: Array = line.own().get("says_more", {}).get(key, [])
	var left := all.filter(func(x): return not said.has(x))
	var res := str((left if not left.is_empty() else all).pick_random())
	said[res] = true
	return res

func timer(id: String, k: Variant) -> void:
	Story.world.hud.set_timer(short(id, k))

# ---------------------------------------------------------------- people
func pose(a: Actor, what: String) -> void:
	if a.has_pose(what):
		a.scripted_anim = what

func notice(group: int = -1) -> void:
	for e in standing(group):
		if e.hold or e.seek_spot != Vector2.INF:
			e.scripted_anim = ""
	super(group)

## Somebody who does not fight. He stands where he is put and does nothing by himself.
func figure(id: String, sheet: String, at: Vector2, opts: Dictionary = {}) -> NPC:
	var o := {"mode": "still", "talk": false, "on_job": true}
	o.merge(opts, true)
	var f: NPC = room.spawn_npc(id, sheet, at, o)
	figures.append(f)
	return f

## The fighter is one no longer: the same person stands (or lies) there, and nobody strikes him.
func stand_in(e: Enemy) -> NPC:
	var f := figure("line_%d" % figures.size(), e.char_id, e.position, {"facing": e.facing})
	f.wear_hat(e.hat, e.hat_size)
	f.set_meta("gang", e.gang)
	f.set_meta("down", e.dead or e.lying or e.state in ["knockdown", "thrown"])
	if f.get_meta("down"):
		pose(f, "beaten")
	men.erase(e)
	room.remove_actor(e)
	return f

## A step of `f` towards `to`, once in a tick; true = he is there. Whatever stands in his way holds him up for half a second at most.
func step(f: Actor, to: Vector2, speed: float, anim: String = "walk") -> bool:
	var d := to - f.position
	if d.length() <= speed / 60.0 + 0.5:
		f.position = to
		return true
	f.scripted_anim = anim
	if absf(d.x) > 2.0:
		f.facing = int(signf(d.x))
	var go := d.normalized() * speed / 60.0
	var was := f.position
	f.position = room.move_actor(f, go)
	var stuck := int(f.get_meta("stuck", 0))
	stuck = stuck + 1 if f.position.distance_to(was) < go.length() * 0.4 else maxi(0, stuck - 1)
	if stuck > 24:
		f.position = was + go
	f.set_meta("stuck", stuck)
	return false

# ---------------------------------------------------------------- the small end
## Whoever has just gone down sits up, puts his cap straight, and one of them sees Nico off. Fare dodgers get up and pay.
func ending(text: String = "") -> bool:
	if not alive():
		return false
	var up: Array = []
	for i in range(men.size() - 1, -1, -1):
		var e = men[i]
		if up.size() < 3 and is_instance_valid(e) and e.is_inside_tree() and e.dead and e.state == "dead" and e.state_t < 70:
			up.append(stand_in(e))
	return await rise(up, text)

func rise(up: Array, text: String = "") -> bool:
	var ours: bool = up.is_empty() or up[0].get_meta("gang", "insp") == "insp"
	if text == "":
		text = one_of("cleared") if ours else str(line.own().dodgers.dodge_beaten.pick_random())
	if not await wait(20):
		return false
	for f in up:
		pose(f, "sit_wall" if f.has_pose("sit_wall") else "one_knee")
	if not await wait(26):
		return false
	for f in up:
		f.scripted_anim = ""
		pose(f, "cap_fix")
	Audio.sfx("cloth", -10.0)
	if up.is_empty():
		room.call_from(at(30, 196), text)
	else:
		room.call_out(up[0], text, 1.7)
	if not await wait(44):
		return false
	for f in up:
		pose(f, "salute" if ours else "talk")
	return await wait(26)

# ---------------------------------------------------------------- hands
## PUNCH or KICK since the last time somebody asked: a tap on a shoulder, a hand on a lever.
func struck_air() -> bool:
	var last := maxi(int(nico.last_press.punch), int(nico.last_press.kick))
	var res := last > _press and _press >= 0
	_press = last
	return res

# ---------------------------------------------------------------- lights, marks, things
func mark(where: Vector2, rx: float, ry: float, k: float = 0.5, col: Color = CombatMarks.USE_COL) -> CombatMarks.Zone:
	var z := CombatMarks.Zone.new()
	z.position = where
	z.look(col, rx, ry, k)
	z.z_index = -14
	room.add_child(z)
	_marks.append(z)
	return z

## A light somebody carries (`off` is measured the way he looks), or one that stands somewhere. Its "energy" may be changed.
func glow(on: Variant, radius: float, energy: float, off: Vector2 = Vector2.ZERO, col: Color = LAMP, ground: bool = true) -> Dictionary:
	var had: int = room.vis.glows.size()
	room.vis.add_follow_light(on if on is Actor else nico, radius, col, energy, off, ground)
	if room.vis.glows.size() == had:
		return {}
	var g: Dictionary = room.vis.glows.back()
	if on is Vector2:
		g.erase("follow")
		g.erase("off")
		g["flicker"] = "none"
		g.x = on.x
		g.y = on.y
		g.spr.position = on
	_glows.append(g)
	return g

func thing(id: String, where: Vector2, opts: Dictionary = {}) -> AfterThing:
	var a := AfterThing.put(room, id, where, opts)
	_things.append(a)
	return a

func dim(level: float, secs: float = 0.6) -> void:
	if _dark < 0.0:
		_dark = room.vis._dark_target
	room.vis.set_darkness(level, secs)

## Not into the pocket yet: he holds the envelope up and looks at it for a second.
func envelope() -> void:
	Audio.sfx("paper_slide")
	nico.set_calm({"speed": 0.0, "pose": "hold_prize", "keys": [], "act": false})
	var e := thing("hand_envelope", nico.position + Vector2(nico.facing * 9.0, 0.5), {"size": Vector2(18, 14), "lift": 0.0})
	await wait(70)
	if is_instance_valid(e):
		e.gone()
	if nico != null:
		nico.set_calm({})

## What the bun of Mrs. Finch does: he eats it by himself when he has less than a quarter left. True = it is gone. For whoever carries the bag.
static func eat_bun(p: Player) -> bool:
	if p == null or p.dead or p.hp <= 0 or p.hp >= p.max_hp * 0.25:
		return false
	p.hp = mini(p.max_hp, p.hp + roundi(p.max_hp * 0.2))
	Audio.sfx("eat")
	p.room.float_text(p.position + Vector2(0, -62), short("sx_bun"), Color(0.6, 1.0, 0.6))
	return true

extends LineKit
## SOMEBODY LOST: one of ten people who took a wrong turn (own.lost) wants to get to the lamp in the west, where a rope ladder hangs. He
## walks by himself, stops as long as one of them is near, and sits down when he is hit; for good nobody hurts him. After 75 seconds he
## has had enough and runs the rest. Who has been found before knows it, and would rather nobody else did.

const GOAL := 40.0

var who: NPC
var row: Dictionary = {}
var home := false                    # he is at the ladder
var _again := false
var _sits := 0
var _walked := 0
var _guard: NPC
var _on := false                     # he has said what he had to say
var _lane := 281.0

func setup() -> void:
	row = line.lost_next()
	_again = row.id in line.book("line_ever").get("lost", [])
	_lane = clampf(284.0, room.walk_top + 20.0, room.walk_bot - 20.0)
	who = figure("lost_" + row.id, row.sheet, room.clamp_ground(at(560, _lane)), {"escort": true, "facing": 1, "hp": 9999})
	who.min_hp = 1
	who.passes = true                    # Nico may wait for him in his lane, or right where the ladder hangs
	if row.has("hat"):
		who.wear_hat(row.hat)
	who.damaged.connect(func(_a, _d): _ow())
	var top: float = room.walk_top
	thing("rope_ladder" if not SpriteLib.thing("rope_ladder").is_empty() else "crew_ladder", Vector2(ox + GOAL, top + 2.0), {"size": Vector2(20, 80)})
	mark(Vector2(ox + GOAL, top + 22.0), 30.0, 11.0, 0.7)
	glow(Vector2(ox + GOAL, top + 14.0), 74.0, 0.42)
	_guard = figure("ladder", "insp_flanker", Vector2(ox + GOAL + 30.0, top + 6.0), {"facing": 1})
	pose(_guard, "attention")
	var all := ids(mini(crew(), 5))
	for i in all.size():
		if dodging():                    # two old gangs, himself and the one at the ladder: more than six different figures are too many
			all[i] = all[i % 3]
		var g := 0 if i < ceili(all.size() / 2.0) else 1
		var e := put(all[i], room.clamp_ground(at([400, 190][g] + 26 * (i % 2), [250, 316, 282][i % 3])), {"hold": true, "group": g})
		e.facing = 1
		pose(e, ["stand", "watch"][i % 2])

func play() -> Dictionary:
	if not await wait(16):
		return {}
	if _again:
		room.call_out(who, str(words("lost", "again")), 2.4)
	else:
		await line.say(room, "lost_" + row.id)
	if not alive():
		return {}
	_on = true
	if not await until(func(): return home):
		return {}
	return await _up()

func tick() -> void:
	super()
	if not is_instance_valid(who):
		return
	who.hp = who.max_hp
	if home or not _on:
		return
	_walked += 1
	for g in 2:
		var near := standing(g)
		if not said.has("group%d" % g) and near.any(func(e): return not e.hold or minf(absf(e.position.x - nico.position.x), absf(e.position.x - who.position.x)) < 135.0) and near.any(func(e): return e.hold):
			said["group%d" % g] = true             # once: later they may stand still because a record has their ear
			notice(g)
			shout(near[0])
	_sits -= 1
	var late: bool = _walked > int(n("secs", 75.0) * 60.0)
	if late:                             # now nobody stops him any more
		who.invuln = maxi(who.invuln, 4)
	if not who.state in ["idle", "walk"]:
		return
	if _sits > 0 and not late:
		who.vel = Vector2.ZERO
		pose(who, "cower")
		return
	var foe := standing().any(func(e): return e.position.distance_to(who.position) < n("near", 110.0))
	if foe and not late:
		who.scripted_anim = ""
		who.vel = Vector2.ZERO
		return
	if _walked > 120 and not said.has("walk") and s_of(who) < 420.0:
		said["walk"] = true
		room.call_out(who, str(words("lost", "walk").get(row.id, "...")), 2.0)
	var speed := n("late", 150.0) if late else n("speed", 62.0) * (1.5 if standing().is_empty() else 1.0)
	home = step(who, Vector2(ox + GOAL, _lane if s_of(who) > 110.0 else room.walk_top + 20.0), speed, "run" if late else "walk")

func _ow() -> void:
	if not home:
		_sits = int(n("sits", 120.0))

func _up() -> Dictionary:
	who.escort = false
	who.team = Actor.TEAM_NEUTRAL
	who.scripted_anim = ""
	for e in standing():                 # it was never about him
		var f := stand_in(e)
		pose(f, "cap_off")
	room.call_out(_guard, str(words("lost", "ladder")), 1.8)
	if not await wait(34):
		return {}
	if not _again:
		await line.say(room, "lost_%s_done" % row.id)
		if not alive():
			return {}
	var letter: bool = line.letter_in("lost")
	pose(_guard, "salute")
	who.facing = -1
	for i in 54:                         # hand over hand, and gone
		if not await wait(1):
			return {}
		who.vz = 0.0
		who.z = i * 1.1
		who.modulate.a = clampf((54 - i) / 24.0, 0.0, 1.0)
		if i % 12 == 0:
			Audio.sfx("creak", -12.0, 0.1)
	if letter:
		await envelope()
	for f in figures:
		if f != who and f != _guard:
			pose(f, "salute")
	if not await wait(20):
		return {}
	var res := {"coins": 2, "found": row.id}
	if letter:
		res["letter"] = true
	return res

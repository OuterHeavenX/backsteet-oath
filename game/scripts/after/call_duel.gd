extends CallKind
## YOU AND HIM: a ring of chalk, one man, and his friends all round it, who push back whoever comes too near the edge, both of them. He
## has a name, a habit that opens him up (habits below), and a big blow that he announces. Every fifteen seconds somebody in the crowd
## cheats: a foot across the edge, or a stick that falls into the middle and belongs to whoever is quicker. The house rule is drawn by
## lot; breaking it costs the bell and a "BOO!". At ten percent he sits down and holds out his hand.
## Form A: the first, second, third man in turn. Form B: all three, one after the other. From heat 4 on two friends do not accept it.

const Y := 281.0
const HALF := Vector2(170, 60)
const RULES := ["jump", "guard", "throw", "hands", "feet", "shake"]
const SPAN := {"wide": 300, "shoes": 420, "drops_left": 170, "crowd": 260, "counts": 230, "threes": 200, "threes_back": 200, "thanks": 220, "blinks": 230, "fish": 300, "clinch": 280}

var ring := 0.0
var queue: Array = []                # who is still to come: rows of `men`
var man: Enemy = null
var habit := ""
var rule := ""
var kept := true
var all_in := 1                      # how many men this evening
var _crowd: Array = []               # the six of them: NPC
var _plan: Array = []                # what he is about to do: steps {say, wait, pose, atk, def, open}
var _step_t := -1
var _rest := 120                     # ticks until the next plan
var _open := 0                       # ticks he is wide open
var _open_pose := ""
var _blows := 0
var _was := ""
var _held := 0                       # `clinch`: ticks he has Nico in his arms
var _taps := 0
var _thanked := 0
var _cheat := 0
var _cheat_foot := true
var _stick: Pickup = null
var _pushed: Dictionary = {}         # who is on his way back into the ring: [ticks, direction]
var _greet := 0                      # house rule `shake`: ticks he waits for the hand
var _sat := false
var _t := 0
var _going := false                  # the round has begun

func ahead() -> Array:
	return super() + row.get("men", []).map(func(m): return "foe:" + str(m[1]))

func also() -> String:
	return "F"

func dress(_r: Node) -> void:
	ring = float(row.ring)
	room.set_arena(ring - HALF.x, ring + HALF.x)
	var chalk := Chalk.new()
	chalk.position = Vector2(ring, Y)
	chalk.z_index = -11
	room.add_thing(chalk, room)
	var men_rows: Array = row.men
	if form() == "B":
		queue = men_rows.duplicate()
	else:
		queue = [men_rows[int(calls.known(str(row.id))[0]) % men_rows.size()]]
	all_in = queue.size()
	rule = RULES[randi() % RULES.size()]
	_cheat = int(n("cheat", 900.0) * 0.8)
	var hat := str(GANGS.get(place(), ["", ""])[1])
	for i in 6:
		var at := Vector2(ring + [-108.0, -38.0, 38.0, 108.0][i], 221.0) if i < 4 else Vector2(ring + (-186.0 if i == 4 else 186.0), Y + 4.0)
		var c: NPC = room.spawn_npc("nc_crowd%d" % i, one("B") if i % 2 == 0 else one("F"), at, {"talk": false, "facing": 1 if at.x < ring else -1})
		if hat != "":
			c.wear_hat(hat)
		_crowd.append(c)
	_next_man()
	nico.position = room.clamp_ground(Vector2(ring - 90.0 if row.at < ring else ring + 90.0, Y))
	nico.facing = 1 if row.at < ring else -1

func _next_man() -> void:
	var who: Array = queue.pop_front()
	habit = str(who[2])
	var side := 1.0 if row.at < ring else -1.0
	man = put(str(who[1]), Vector2(ring + side * 80.0, Y), {"name": str(who[0]), "attacks": [["e_jab", 2], ["e_cross", 1]], "drops": [], "group": all_in - queue.size()})
	var k := clampf(1.0 + n("hp_level", 0.05) * (GameState.level - 18), n("hp_min", 0.8), n("hp_max", 1.6))
	man.max_hp = int(n("hp", 900.0) * k * float(strength().hp_mult) * (1.0 - calls.num("crowd", "hot", 0.05) * heat) * (1.0 if all_in == 1 else n("hp_three", 0.4)))
	man.hp = man.max_hp
	man.min_hp = maxi(1, int(man.max_hp * n("sits_at", 0.1) * 0.5))
	man.liftable = false
	man.aggression = 0.75
	man.combo_limit = 6
	man.damaged.connect(_on_hurt)
	_plan = []
	_step_t = -1
	_rest = 100
	_open = 0
	_blows = 0
	_sat = false
	_was = ""
	_greet = int(n("greet", 300.0)) if rule == "shake" and all_in - queue.size() == 1 else 0
	if _greet > 0:
		man.hold = true
		room.offer("greet", short("call shake"), short("call shake"), man, func(): _greeted(true), Vector2(46, 26))

func play() -> String:
	_going = true
	room.big_word(man.display_name, Vector2(room.cam_x, 140), 1.1)
	while alive():
		if not await until(func(): return _sat):
			return "lost"
		if queue.is_empty():
			break
		tess("half")
		man.lose_heart(short("call next man"))
		if not await wait(50):
			return "lost"
		After.prizes.sip(room)
		_next_man()
		room.big_word(man.display_name, Vector2(room.cam_x, 140), 1.0)
	tess("last")
	if not await _shake_hands():
		return "lost"
	if heat >= 4:
		if not await _sore_losers():
			return "lost"
	return "won"

# ---------------------------------------------------------------- the end of a round
func _on_hurt(who: Actor, amount: int) -> void:
	if who != man or _sat:
		return
	if _greet > 0:
		_greeted(false)
	if _open > 0:                    # open: it counts half as much again
		man.hp = maxi(man.min_hp, man.hp - int(amount * 0.5))
	if habit == "thanks" and _t > _thanked:
		_thanked = _t + 100
		room.call_out(man, short("call habit thank you"), 0.9)
	if man.hp <= man.max_hp * n("sits_at", 0.1):
		_sits()

func _sits() -> void:
	_sat = true
	_let_go()
	_plan = []
	_open = 0
	man.hold = true
	man.team = Actor.TEAM_NEUTRAL
	man.set_ring(Color.WHITE, 0.0)
	room.clear_lane_hazards()
	room.withdraw("greet")
	room.do_hitstop(12)
	Audio.sfx("crowd_ooh")
	for c in _crowd:
		c.scripted_anim = "cower" if randf() < 0.3 else "talk"

func _shake_hands() -> bool:
	var p := nico
	await until(func(): return man.state in ["idle", "walk"], 150)
	if not alive():
		return false
	man.led = Vector2.ZERO
	man.scripted_anim = "one_knee"
	man.facing = 1 if p.position.x > man.position.x else -1
	p.set_calm({"speed": 60.0, "pose": "", "keys": ["punch", "kick", "jump", "guard"], "drop": true})
	var done := [false]
	room.offer("shake", short("call shake"), short("call shake"), p, func(): done[0] = true, Vector2(9999, 9999))
	var t := [0]
	var pressed := func():
		t[0] += 1
		for a in ["punch", "kick", "jump", "guard"]:
			if t[0] > 24 and p.consume(a):
				done[0] = true
		return done[0]
	var shook := await until(pressed, int(n("hand", 420.0)))
	if not alive():
		return false
	room.withdraw("shake")
	p.set_calm({})
	if shook:
		p.facing = 1 if man.position.x > p.position.x else -1
		p.position = room.clamp_ground(man.position + Vector2(-p.facing * 24.0, 0.5))
		man.facing = -p.facing
		man.scripted_anim = "offer" if man.has_pose("offer") else "stand" if man.has_pose("stand") else ""
		p.set_calm({"speed": 0.0, "pose": "offer" if p.has_pose("offer") else "", "act": false})
		GameState.add_cash(int(n("hand_cash", 10.0)))
		room.float_text(man.position + Vector2(0, -60), "+$%d" % int(n("hand_cash", 10.0)), UIKit.CASHC)
		Audio.sfx("cash")
		for c in _crowd:
			c.scripted_anim = "cheer" if c.has_pose("cheer") else "victory"
		await wait(34)
		if not alive():
			return false
		p.set_calm({})
	else:
		man.scripted_anim = ""
		room.call_out(man, short("call no hand"), 1.6)
	room.on_enemy_defeated(man)
	return true

func _sore_losers() -> bool:
	room.call_out(_crowd[4], short("call sore"), 1.6)
	for i in 2:
		var c: NPC = _crowd[4 + i]
		var e := put(c.char_id, Vector2(ring + (-150.0 if i == 0 else 150.0), Y + 4.0), {"group": 8})
		e.facing = c.facing
		room.remove_npc(c)
	_crowd.resize(4)
	return await until(func(): return standing(8).is_empty())

# ---------------------------------------------------------------- every tick

func tick() -> void:
	_t += 1
	_edges()
	if man == null or not is_instance_valid(man) or man.counted:
		return
	calls.world.hud.job.strip(man.display_name, float(man.hp) / man.max_hp, CombatMarks.DANGER_COL, [n("sits_at", 0.1)])
	if _sat or not _going:
		return
	_watch_rule()
	if _greet > 0:
		_greet -= 1
		if _greet == 0:
			_greeted(false)
		return
	_cheating()
	_crowd_moves()
	if _held > 0:
		_clinching()
		return
	_after_blow()
	if _open > 0:
		_open -= 1
		if man.state in ["idle", "walk"]:
			man.hold = true
			man.scripted_anim = _open_pose
		man.set_ring(CombatMarks.USE_COL, 0.9 if _open > 0 else 0.0, 17.0, 2.2)
		if _open == 0:
			_release()
		return
	if not _plan.is_empty():
		_follow_plan()
		return
	_rest -= 1
	if _rest <= 0 and man.state in ["idle", "walk"] and man.seek_spot == Vector2.INF and absf(man.position.x - nico.position.x) < 110.0 and nico.state != "knockdown":
		_rest = int(SPAN.get(habit, 260))
		_plan = _new_plan()
		_step_t = -1

func _release() -> void:
	man.hold = false
	man.scripted_anim = ""
	man.set_ring(Color.WHITE, 0.0)

func _opens(ticks: int, pose: String, words: String = "") -> void:
	_open = ticks
	_open_pose = pose
	if words != "":
		room.call_out(man, words, 1.0)

# ---------------------------------------------------------------- habits
## What he always does, as steps: `say`, `wait` ticks in `pose`, then the blow `atk` (with changes `def`), or `do`.
func _new_plan() -> Array:
	var tell := warn(n("tell", 40.0))
	var big := {"wait": tell, "atk": "e_heavy_punch", "def": {"move": 90, "armor": [0, 0]}}
	match habit:
		"wide":
			return [{"say": short("call habit wide"), "wait": warn(n("tell_wide", 60.0)), "pose": "carry", "atk": "e_heavy_punch", "def": {"move": 130, "power": 14 * 1.6, "armor": [0, 0]}, "open": [36, "dizzy"]}]
		"fish":
			return [{"say": short("call habit fish"), "wait": 30, "pose": "throw", "do": _mackerel}, big.merged({"wait": 86, "pose": "victory"}, true)]
		"clinch":
			return [{"say": short("call habit clinch"), "wait": 36, "pose": "carry", "do": _grab}]
		"counts":
			_blows += 1
			var one_two := [{"say": short("call habit one"), "wait": 30, "pose": "talk"}, {"say": short("call habit two"), "wait": 30, "pose": "talk"}]
			if _blows % 4 == 0:
				return one_two + [{"say": short("call habit forgot"), "wait": 1, "open": [80, "dizzy"]}]
			return one_two + [big.merged({"say": short("call habit three"), "wait": 6}, true)]
		"threes", "threes_back":
			var a := "e_jab" if habit == "threes" else "e_cross"
			var w := "left" if habit == "threes" else "right"
			return [{"say": short("call habit " + w), "wait": 10, "atk": a}, {"say": short("call habit " + w), "wait": 8, "atk": a},
				big.merged({"say": short("call habit big " + ("right" if w == "left" else "left")), "wait": 28, "open": [30, "talk"]}, true)]
		"thanks":
			return [big.merged({"say": short("call habit excuse")}, true)]
		"blinks":
			return [big.merged({"say": short("call habit blinks"), "pose": "cower", "blind": true}, true)]
	return [big.merged({"say": short("call habit big")}, true)]

func _follow_plan() -> void:
	if man.state in ["hurt", "knockdown", "dizzy", "carried", "thrown", "getup"]:     # a blow in time, and it is off
		_plan = []
		_release()
		return
	if man.state == "attack" or man.is_airborne():
		return
	var s: Dictionary = _plan[0]
	if _step_t < 0:
		_step_t = int(s.get("wait", 1))
		if s.has("say"):
			room.call_out(man, str(s.say), maxf(0.7, _step_t / 60.0 + 0.2))
		if _step_t >= 24 and s.has("atk"):
			Audio.sfx("tell_heavy", -5.0, 0.0)
	_step_t -= 1
	man.hold = true
	man.scripted_anim = str(s.get("pose", "victory" if s.has("atk") and int(s.get("wait", 0)) > 24 else ""))
	if not s.get("blind", false):
		man._face_target()
	if man.scripted_anim != "" and s.has("atk"):
		man.set_ring(CombatMarks.DANGER_COL, 0.5 + 0.4 * sin(_t * 0.5), 15.0, 2.0)
	if _step_t > 0:
		return
	_step_t = -1
	_plan.pop_front()
	_release()
	if s.has("do"):
		s.do.call()
	if s.has("atk"):
		man.start_attack(str(s.atk), Content.attack(str(s.atk)).merged(s.get("def", {}), true))
		if s.get("blind", false) and absf(nico.position.y - man.position.y) > 9.0:
			_hits_a_friend()
		elif s.has("open"):
			_plan.append({"wait": 1, "open": s.open})
	elif s.has("open"):
		_opens(int(s.open[0]), str(s.open[1]))

## A blow of his is over: some of them have something to do then.
func _after_blow() -> void:
	var now := man.state
	if _was == "attack" and now != "attack":
		var hit := man.atk_targets > 0
		if not now in ["hurt", "knockdown"]:
			match habit:
				"drops_left":
					_blows += 1
					if _blows % 3 == 0:
						_opens(int(n("open", 40.0)) + 16, "talk", short("call habit drops"))
				"shoes":
					_opens(50, "pickup", short("call habit shoes") if _blows % 2 == 0 else "")
					_blows += 1
				"crowd":
					if hit:
						man.facing = -man.facing
						_opens(50, "victory", short("call habit crowd"))
						Audio.sfx("crowd_cheer", -10.0)
	_was = now

func _hits_a_friend() -> void:
	var c: NPC = _crowd[4 if man.facing < 0 else 5]
	c.scripted_anim = "hurt_high"
	room.call_out(c, short("call habit ow"), 1.2)
	Audio.sfx("punch_heavy", -3.0)
	_plan.append({"wait": 1, "open": [70, "cower"]})

func _mackerel() -> void:
	var s := man.facing
	var far := 260.0
	var h := LaneHazard.strip(room, Rect2(minf(man.position.x, man.position.x + s * far), man.position.y - 12.0, far, 24.0), {"warn": [70, 95], "front": 330.0,
			"arrow": Vector2(s, 0), "jump": 12.0, "team": Actor.TEAM_PLAYER, "share": 0.05, "kb": 70.0, "launch": 110.0, "sfx": "tuna_slap"})
	room.add_thing(Flying.new().along(h))

## His arms round Nico: three presses of anything, and he lets go.
func _grab() -> void:
	var p := nico
	if absf(p.position.x - man.position.x) > 38.0 or absf(p.position.y - man.position.y) > 14.0 or p.is_airborne() or not p.state in ["idle", "walk", "run", "guard", "attack"]:
		_opens(40, "carry")          # into thin air
		return
	_held = int(n("clinch", 90.0))
	_taps = 0
	p.set_state("idle")
	p.set_calm({"speed": 0.0, "pose": "cower", "keys": ["punch", "kick", "jump", "guard", "interact"], "act": false, "drop": false})
	Audio.sfx("grab")
	room.call_out(man, short("call habit clinched"), 1.2)

func _clinching() -> void:
	var p := nico
	_held -= 1
	man.hold = true
	man.scripted_anim = "carry"
	p.position = room.clamp_ground(man.position + Vector2(man.facing * 13.0, 0.5))
	p.facing = -man.facing
	for a in ["punch", "kick", "jump", "guard", "interact"]:
		if p.consume(a):
			_taps += 1
			Audio.sfx("cloth", -4.0)
	if _taps >= 3:
		_let_go()
		man.receive_hit(p, {"power": 0.0, "kb": 160.0, "hitstun": 30, "sfx": "guard_break", "hitstop": 4, "unblockable": true}, 1.0, man.facing * -1)
		_opens(50, "dizzy")
	elif _held <= 0:
		_let_go()
		p.receive_hit(man, {"power": 6.0, "kb": 150.0, "launch": 120.0, "knockdown": true, "unblockable": true, "hitstun": 26, "sfx": "slam", "hitstop": 5}, 6.0 * man.power_mult, man.facing)

func _let_go() -> void:
	if _held > 0 or (nico != null and nico.calm.get("pose", "") == "cower"):
		_held = 0
		nico.set_calm({})
		man.hold = false
		man.scripted_anim = ""

# ---------------------------------------------------------------- the crowd
## Whoever gets into the last steps before the edge is pushed back in, by whoever stands there.
func _edges() -> void:
	var push := n("push", 70.0)
	for a in _pushed.keys():
		if not is_instance_valid(a) or a.dead:
			_pushed.erase(a)
			continue
		_pushed[a][0] -= 1
		a.position = room.move_actor(a, Vector2(_pushed[a][1] * push / 14.0, 0.0))
		if _pushed[a][0] <= 0:
			_pushed.erase(a)
	if _crowd.size() < 6:
		return
	for a in [nico, man]:
		if a == null or not is_instance_valid(a) or a.dead or _pushed.has(a) or a.state == "carried" or (a == man and _sat):
			continue
		var dx: float = a.position.x - ring
		if absf(dx) < HALF.x - 20.0:
			continue
		_pushed[a] = [14, -signf(dx)]
		var c: NPC = _crowd[4 if dx < 0.0 else 5]
		c.set_meta("until", _t + 24)
		c.scripted_anim = "punch_b"
		c.position.y = clampf(a.position.y, 236.0, 330.0)
		Audio.sfx("block", -4.0)

func _crowd_moves() -> void:
	for i in _crowd.size():
		var c: NPC = _crowd[i]
		if _t < int(c.get_meta("until", 0)):
			continue
		c.facing = 1 if man.position.x > c.position.x else -1
		var beat := (_t + i * 53) % 240
		if beat == 0:
			c.scripted_anim = ["victory", "talk", ""][randi() % 3]
		elif beat == 90:
			c.scripted_anim = ""

## A foot, or a stick. Both can be seen coming, and neither asks whose side it is on.
func _cheating() -> void:
	if _stick != null:
		if not is_instance_valid(_stick) or _stick.collected or man.state in ["knockdown", "hurt"]:
			_stick = null
			man.seek_spot = Vector2.INF
		elif man.position.distance_to(_stick.position) < 9.0 and man.state in ["idle", "walk"]:
			var id := _stick.weapon_id
			room.remove_pickup(_stick)
			_stick = null
			man.seek_spot = Vector2.INF
			man.equip_weapon(id, 6)
			man.attack_list = [["e_swing", 3], ["e_jab", 1]]
			Audio.sfx("pickup")
	_cheat -= 1
	if _cheat > 0 or _stick != null:
		return
	_cheat = int(n("cheat", 900.0))
	_cheat_foot = not _cheat_foot
	tess("cheat")
	if not _cheat_foot:
		var side := -1.0 if nico.position.x < ring else 1.0
		var x := ring + side * (HALF.x - 34.0)
		var c: NPC = _crowd[4 if side < 0.0 else 5]
		c.set_meta("until", _t + 110)
		c.scripted_anim = "kick"
		room.call_out(c, short("call cheat foot"), 1.2)
		LaneHazard.strip(room, Rect2(x - 20.0, 226.0, 40.0, 112.0), {"warn": [maxi(70, warn(70)), 95], "share": 0.03, "kb": 60.0, "launch": 90.0, "jump": 10.0, "sfx": "slippers"})
		return
	var kinds: Array = Content.enemies.gangs.get(man.gang, {}).get("weapons", ["bat"])
	_stick = room.spawn_weapon_pickup(str(kinds[0]), Vector2(ring, Y), 6, 60.0)
	var from: NPC = _crowd[randi() % 4]
	room.call_out(from, short("call cheat stick"), 1.2)
	Audio.sfx("throw")
	if man.state in ["idle", "walk"] and _plan.is_empty() and _open <= 0:
		man.hold = false
		man.seek_spot = Vector2(ring, Y)

# ---------------------------------------------------------------- the house rule
func _watch_rule() -> void:
	var p := nico
	if not kept or _t < 20:
		return
	var broke := false
	match rule:
		"jump": broke = p.state == "jump"
		"guard": broke = p.state == "guard" and p.guard_t > 6
		"throw": broke = p.carried_actor != null or room.projectiles.any(func(q): return is_instance_valid(q) and q.team == Actor.TEAM_PLAYER)
		"hands": broke = p.state == "attack" and p.tickc - int(p.last_press.kick) < 4
		"feet": broke = p.state == "attack" and p.tickc - int(p.last_press.punch) < 4
	if broke:
		_boo()

func _greeted(shook: bool) -> void:
	_greet = 0
	room.withdraw("greet")
	man.hold = false
	if shook:
		Audio.sfx("cloth")
		room.call_out(man, short("call greeted"), 1.0)
	else:
		_boo()

func _boo() -> void:
	kept = false
	Audio.sfx("crowd_ooh")
	for i in 2:
		room.call_out(_crowd[randi() % 2 + i * 2], short("call boo"), 1.2)
	tess("cheat")

## The last man sits; from heat 4 on two of his friends are still to come.
func decided() -> bool:
	return _sat and queue.is_empty() and heat < 4

func counter() -> Array:
	return [short("call rule " + rule), ""]

func care() -> Array:
	return [short("call bell rule"), 1 if kept else 0]

func share() -> float:
	if man == null or not is_instance_valid(man):
		return 0.0
	return clampf((all_in - queue.size() - float(man.hp) / man.max_hp) / all_in, 0.0, 1.0)

func clear() -> void:
	if nico != null and _held > 0:
		nico.set_calm({})
	for c in _crowd:
		if is_instance_valid(c):
			room.remove_npc(c)

class Chalk extends Node2D:
	func tick() -> void:
		pass

	func _draw() -> void:
		for k in 2:                  # drawn twice, by hand, in a hurry
			var pts := PackedVector2Array()
			for i in 73:
				var a := TAU * i / 72.0
				var r := 1.0 + 0.012 * sin(a * 5.0 + k * 2.0) - k * 0.012
				pts.append(Vector2(cos(a) * 170.0 * r, sin(a) * 60.0 * r))
			draw_polyline(pts, Color(0.95, 0.93, 0.86, 0.55 - k * 0.2), 2.6 - k, true)

## A mackerel in the front of its strip.
class Flying extends Node2D:
	var h: LaneHazard

	func along(hazard: LaneHazard) -> Flying:
		h = hazard
		visible = false
		return self

	func tick() -> void:
		visible = is_instance_valid(h) and not h.over_now and h.t > h.warn
		if visible:
			position = Vector2(h.front_x(), h.position.y + 1.0)
			queue_redraw()

	func _draw() -> void:
		var info := SpriteLib.weapon_info("fish")
		var t: Texture2D = info.texture
		var size := t.get_size() * float(info.scale)
		draw_set_transform(Vector2(0, -20), h.t * 0.35 if is_instance_valid(h) else 0.0)
		draw_texture_rect(t, Rect2(-size * 0.5, size), false)
		draw_set_transform(Vector2.ZERO)

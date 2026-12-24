class_name Enemy
extends Actor
## Data-driven street fighter AI. Enemies take an "attack token" from the room before committing,
## so only a manageable number attack at once; others hold lanes at a distance, reposition or taunt.

var enemy_id := ""
var gang := ""
var arche_id := ""
var arche: Dictionary = {}
var tier := 1
var power_mult := 1.0
var xp_reward := 10
var cash_range: Array = [2, 5]
var ai_speed := 70.0
var react := 14
var guard_chance := 0.1
var aggression := 0.5
var keep := 80.0
var attack_list: Array = []
var ranged := false
var flank := false
var counter_attacks := false
var acrobat := false
var drilled := false

var target: Actor = null
var token := false
var intent := "approach"
var decide_cd := 0
var lane_offset := 0.0
var side := 1
var pending_attack := ""
var react_t := 0
var guard_hold := 0
var taunt_t := 0
var named := ""
var drops: Array = []
var wave_id := ""
var boss_id := ""
var ally := false
var entering := false
var counted := false
var cooldowns: Dictionary = {}
var throw_item := "bottle"
var counter_pending := 0
var stuck_t := 0
var hang_t := 0            # .. of these so many right beside his target, with something in the way (_steer)
var aim_t := 0                       # how long a boss or a friend has been walking up for the blow he has chosen now
var leash := false
var hold := false                 # scripted: stand where you are and do not attack until released
var protect: Enemy = null         # bodyguard: while waiting, stand between the target and this ally
var seek_spot := Vector2.INF      # scripted: walk to this spot and stay there (a tagger at Kiki's wall) until hit

# Act IV manners and errands (see Manners)
var queues := false               # stands in line behind the first man of the gang
var landing := false                # jumps down from above (Room._drop_in)
var announces := false            # calls every move before it comes, bows when it lands
var keen := 0                     # ticks in which he takes the next chance to attack
var calling := 0                  # ticks until the announced move starts
var call_for := ""
var bow_t := 0
var errand: Dictionary = {}       # busy with something until somebody hits him, see _run_errand()
var errand_t := 0
var errand_spot := Vector2.INF
var errand_i := -1
var errand_stuck := 0
var errand_near := INF            # so close he has come to the spot already
var leaving := 0                  # he has had enough and goes home, that way (lose_heart)

func setup_enemy(id: String, district_tier: int, opts: Dictionary = {}) -> void:
	enemy_id = id
	# districts top out at tier 6 (New Game+ adds one, still capped at 6); content that asks for a higher tier
	# directly (courier ambushes, late grinding) gets up to the last row of the tier tables
	tier = mini(maxi(6, district_tier), district_tier + (1 if GameState.ng_cycle > 0 else 0))
	tier = mini(tier, Content.max_tier())
	var E: Dictionary = Content.enemies
	if E.get("bosses", {}).has(id):
		_setup_boss(id, E.bosses[id].merged(opts.get("boss", {}), true) if opts.has("boss") else E.bosses[id])
	else:
		var parts := id.split("_")
		gang = parts[0]
		arche_id = parts[1]
		var g: Dictionary = E.gangs.get(gang, {})
		arche = E.archetypes[arche_id].merged(g.get("as", {}).get(arche_id, {}), true)      # what this gang does in its own way
		setup_visual(str(opts.get("sprite", id)))      # a named fighter can have a look of their own
		max_hp = int(round(float(arche.hp) * Content.tier_mult("hp", tier)))
		if banded():
			tier = mini(tier + int(GameState.band_value("tier", 0.0)), Content.max_tier())
			max_hp = int(round(float(arche.hp) * Content.tier_mult("hp", tier)))
		defense = Content.tier_mult("def", tier)
		power_mult = Content.tier_mult("power", tier)
		xp_reward = int(round(float(arche.xp) * Content.tier_mult("xp", tier)))
		var cr: Array = arche.get("cash", [2, 5])
		var cm := Content.tier_mult("cash", tier)
		cash_range = [int(round(cr[0] * cm)), int(round(cr[1] * cm))]
		ai_speed = float(arche.speed) * (1.0 + 0.03 * (tier - 1))
		react = maxi(6, int(arche.react) - (tier - 1) - (int(GameState.band_value("react", 0.0)) if banded() else 0))
		guard_chance = float(arche.get("guard", 0.1)) + (GameState.band_value("guard", 0.0) if banded() else 0.0)
		aggression = float(arche.get("aggression", 0.5))
		keep = float(arche.get("keep", 80))
		attack_list = arche.get("attacks", [])
		ranged = arche.get("ranged", false)
		flank = arche.get("flank", false)
		counter_attacks = arche.get("counter", false)
		liftable = arche.get("liftable", true)
		armor_light = int(arche.get("armor", 0)) > 0
		height = float(arche.get("height", 46))
		acrobat = g.get("acrobat", false)
		drilled = g.get("drilled", false)
		queues = opts.get("queue", g.get("queue", false)) and not flank and not ranged
		announces = g.get("announce", false)
		throw_item = g.get("throw", "bottle")
		display_name = g.get("name", gang.capitalize())
		if arche_id == "heavy":
			kb_scale = 0.55
			combo_limit = 7
			half_w = 12.0
		if arche_id == "flanker" and acrobat:
			attack_list = attack_list + [["e_jump_kick", 2]]
		if arche.get("weapon", false):
			var pool: Array = g.get("weapons", ["bat"])
			equip_weapon(opts.get("weapon", pool[randi() % pool.size()]))
	if opts.has("attacks"):
		attack_list = opts.attacks          # a named fighter with moves of their own: [[id, weight], ..]
	min_hp = int(opts.get("min_hp", min_hp))
	if opts.has("weapon") and held == "" and opts.weapon != "":
		equip_weapon(opts.weapon)
	hp = max_hp
	named = opts.get("name", "")
	if named != "":
		display_name = named
	if GameState.ng_cycle > 0 and not opts.get("no_ng", false):
		var bossy := is_boss
		var more := GameState.ng_mult("boss_hp" if bossy else "hp")
		if bossy and E.bosses[id].get("band", false):
			more = maxf(1.0, more / GameState.band_value("boss_hp", 1.0))      # the larger of the two, never both
		max_hp = int(round(max_hp * more))
		power_mult *= GameState.ng_mult("boss_power" if bossy else "power")
		xp_reward = int(round(xp_reward * GameState.ng_mult("reward")))
		cash_range = [int(round(cash_range[0] * GameState.ng_mult("reward"))), int(round(cash_range[1] * GameState.ng_mult("reward")))]
		hp = max_hp
	errand = opts.get("errand", {}).duplicate()
	drops = opts.get("drops", [])
	wave_id = opts.get("wave", "")
	ally = opts.get("ally", false)
	if ally:
		team = TEAM_PLAYER
	else:
		team = TEAM_ENEMY
	lane_offset = randf_range(-34, 34)
	side = 1 if randf() < 0.5 else -1
	walk_speed = ai_speed
	getup_invuln = 20
	decide_cd = randi_range(10, 30)

func _setup_boss(id: String, b: Dictionary) -> void:
	boss_id = id
	is_boss = true
	setup_visual(b.get("sprite", id))
	tier = int(b.get("tier", tier))
	max_hp = int(b.hp)
	if Settings.difficulty == "relaxed":
		max_hp = int(max_hp * 0.85)
	if b.get("band", false):
		max_hp = int(round(max_hp * GameState.band_value("boss_hp", 1.0)))
	defense = float(b.get("def", 0))
	power_mult = float(b.get("power", 1.0))
	xp_reward = int(b.get("xp", 100))
	cash_range = [int(b.get("cash", 0)), int(b.get("cash", 0))]
	ai_speed = float(b.get("speed", 80))
	react = 8
	aggression = 0.8
	keep = 70.0
	height = float(b.get("height", 48))
	display_name = b.get("name", id)
	liftable = false
	combo_limit = 6
	dizzy_threshold = 99999.0
	kb_scale = 0.7
	lie_time = 34
	getup_invuln = 30
	if b.has("weapon"):
		equip_weapon(b.weapon)

## Act IV: these fighters take into account how strong the save was when the act began (GameState.band_value). The evenings after it
## have a scale of their own (Pay.foes): there it would count twice.
func banded() -> bool:
	return not GameState.busy_evening and (gang in ["desk", "strands"] or (room != null and str(room.get("district")) in ["uptown", "boardwalk"]))

# ---------------------------------------------------------------- AI
func think() -> void:
	for k in cooldowns.keys():
		cooldowns[k] = int(cooldowns[k]) - 1
		if cooldowns[k] <= 0:
			cooldowns.erase(k)
	if state == "guard":
		guard_hold -= 1
		if counter_pending > 0:
			counter_pending -= 1
			if counter_pending == 0:
				_face_target()
				start_attack(_counter_attack())
				return
		if guard_hold <= 0:
			set_state("idle")
		return
	if not can_act():
		if token and state in ["hurt", "knockdown", "dizzy", "carried", "thrown", "dead"]:
			_release_token()
		return
	if room == null:
		return
	if hp <= 0 and not is_boss and not hold:
		# no health left and on his feet again (he wriggled out of a grip, a scene moved him): nobody could hit him any more
		_release_token()
		set_state("knockdown")
		z = maxf(z, 0.5)
		vz = 90.0
		return
	if leaving != 0:
		_go_home()
		return
	if hold:
		# a held fighter must not sit on an attack token, or nobody else could attack
		if token:
			_release_token()
		pending_attack = ""
		vel = vel.move_toward(Vector2.ZERO, 600 * DT)
		return
	target = room.pick_target(self)
	if target == null:
		vel = vel.move_toward(Vector2.ZERO, 600 * DT)
		return
	if landing:
		_land()
		return
	if entering:
		_enter_screen()
		return
	if seek_spot != Vector2.INF:
		if token:
			_release_token()
		pending_attack = ""
		intent = "approach"
		if position.distance_to(seek_spot) > 5.0:
			_move_toward(_past(seek_spot), ai_speed)
		else:
			vel = vel.move_toward(Vector2.ZERO, 600 * DT)
		return
	if not errand.is_empty():
		_run_errand()
		return
	if bow_t > 0 or calling > 0:
		_perform()
		return
	if keen > 0:
		keen -= 1
	if leash and not room.on_screen(self, -10):
		_move_toward(_past(Vector2(clampf(position.x, room.cam_left() + 30, room.cam_right() - 30), position.y)), ai_speed)
		return
	boss_update()
	if state != "idle" and state != "walk" and state != "run":
		return
	decide_cd -= 1
	if decide_cd <= 0:
		_decide()
	_steer()

## Hook for bosses (phase changes, summons, arena hazards).
func boss_update() -> void:
	pass

func _decide() -> void:
	decide_cd = randi_range(12, 28)
	if is_boss or ally:
		intent = "attack" if randf() < aggression + 0.15 else "wait"
		if intent == "attack" and pending_attack == "":
			pending_attack = choose_attack()
			react_t = react
			aim_t = 0
		return
	if token:
		intent = "attack"
		return
	if queues and room.manners.place(self) > 0:
		intent = "wait"          # it is not his turn yet
		pending_attack = ""
		return
	if (keen > 0 or randf() < aggression) and room.request_token(self):
		token = true
		intent = "attack"
		pending_attack = choose_attack()
		react_t = react
		return
	intent = "wait"
	pending_attack = ""
	if randf() < 0.18:
		lane_offset = randf_range(-40, 40)
	if randf() < 0.08 and taunt_t <= 0:
		taunt_t = 50

func choose_attack() -> String:
	if attack_list.is_empty():
		return "e_jab"
	var dist := absf(target.position.x - position.x) if target else 999.0
	var total := 0.0
	var opts: Array = []
	for pair in attack_list:
		var id: String = pair[0]
		var w := float(pair[1])
		if cooldowns.has(id):
			continue
		if id == "e_throw" and dist < 70:
			w *= 0.2
		if id == "e_jump_kick" and dist < 50:
			w *= 0.3
		if id == "e_charge" and dist < 90:
			w *= 0.2
		if id == "e_swing" and held == "":
			continue
		opts.append([id, w])
		total += w
	if opts.is_empty():
		return "e_jab"
	var r := randf() * total
	for o in opts:
		r -= float(o[1])
		if r <= 0.0:
			return o[0]
	return opts[0][0]

func _attack_range(id: String) -> Vector2:
	var d: Dictionary = Content.attack(id)
	if d.get("projectile", false):
		return Vector2(80, 230)
	if id in ["e_charge", "otto_charge", "rook_dash", "jett_dash", "sabine_bash"]:
		return Vector2(60, 200)
	if id in ["e_jump_kick", "jett_flip", "lou_hop"]:
		return Vector2(46, 110)
	var xr: Array = d.get("x", [4, 28])
	return Vector2(maxf(float(xr[0]), 6.0), float(xr[1]) - 3.0)

func _steer() -> void:
	var tp := target.position
	var dx := position.x - tp.x
	if absf(dx) > 2.0:
		side = 1 if dx > 0 else -1
	side = _open_side(side)
	if taunt_t > 0:
		taunt_t -= 1
		vel = vel.move_toward(Vector2.ZERO, 600 * DT)
		_face_target()
		scripted_anim = "victory" if taunt_t > 10 else ""
		if taunt_t <= 0:
			scripted_anim = ""
		return
	scripted_anim = ""
	if ranged and intent == "attack":
		_ranged_behavior()
		return
	if intent == "attack" and pending_attack != "":
		var rng := _attack_range(pending_attack)
		var want_side := side
		if flank and target.facing == -side and absf(dx) < 140:
			want_side = _open_side(-target.facing)  # slip behind the target, unless he has the wall at his back
		elif queues:
			want_side = room.manners.side_for(self)
		var desired := Vector2(tp.x + want_side * (rng.x + rng.y) * 0.5, tp.y)
		var beyond: bool = queues
		var barred := _foot_at(desired).has_area()
		var corner := false                   # neither here nor there: past the corner of it, then
		var run_up := rng.x > 40.0            # a charge or a leap: never from right beside him, whatever stands around
		if barred and run_up:                 # .. so from this side of what is in the way, if there is room for it
			var nearer := Vector2(tp.x + want_side * (rng.x + 8.0), tp.y)
			if not _foot_at(nearer).has_area():
				desired = nearer
				barred = false
		var d: Dictionary = Content.attack(pending_attack)
		var deep := float(d.get("depth", 8))
		var other := Vector2(tp.x - want_side * (rng.x + rng.y) * 0.5, tp.y)
		# in a niche the free side may only be reached through him: whoever has gone to and fro before him for a while takes the front as well
		var beside := not run_up and absf(dx) < 40.0 and absf(position.y - tp.y) > deep - 1.0 and (barred or _foot_at(other).has_area())
		hang_t = hang_t + 1 if beside else maxi(hang_t - 2, 0)
		var hangs := beside and hang_t > 90
		if barred or hangs:                   # a column stands where he would stand: from the other side, then, if there is room
			if not hangs and other.x > room.edge_west() + 12.0 and other.x < room.edge_east() - 12.0 and not _foot_at(other).has_area():
				desired = other
				beyond = true
			else:                             # .. and there something stands too: from the front, then, or from behind
				corner = true
				for off: Vector2 in [Vector2(4, 8), Vector2(-4, 8), Vector2(4, -8), Vector2(-4, -8), Vector2(7, 8), Vector2(-7, 8), Vector2(7, -8), Vector2(-7, -8)]:
					var front := tp + Vector2(off.x * want_side, off.y)
					if front.y > room.walk_top + 1.0 and front.y < room.walk_bot - 1.0 and not _foot_at(front).has_area():
						desired = front
						break
		var depth_ok := absf(position.y - tp.y) <= deep - 1.0
		var adx := absf(dx)
		var in_range := ((barred or corner) and not run_up or adx >= rng.x - 2) and adx <= rng.y + 2
		if pending_attack in ["e_charge", "otto_charge", "rook_dash", "jett_dash", "sabine_bash"]:
			depth_ok = absf(position.y - tp.y) <= 6.0
		elif corner:                          # .. as far as the blow reaches
			depth_ok = absf(position.y - tp.y) <= deep + target.depth_r - 0.5
		if depth_ok and in_range and (room.on_screen(self, 6) or ally):
			vel = vel.move_toward(Vector2.ZERO, 900 * DT)
			_face_target()
			react_t -= 1
			if react_t <= 0:
				var a := pending_attack
				pending_attack = ""
				hang_t = 0
				_launch_attack(a)
			return
		_move_toward(_around(desired) if beyond else _past(desired), ai_speed * (1.15 if flank else 1.0))
		stuck_t += 1
		if stuck_t > 240:
			stuck_t = 0
			_release_token()
			intent = "wait"
		if is_boss or ally:          # they keep what they have chosen until it is done: this one will never be, so another one
			aim_t += 1
			if aim_t > 240:
				aim_t = 0
				pending_attack = ""
		return
	if queues:
		var place: int = room.manners.place(self)
		if place > 0:
			# in line: one step behind the man in front, politely
			var spot: Vector2 = room.manners.spot(self)
			if position.distance_to(spot) > 4.0:
				_move_toward(_around(spot), ai_speed * 1.1)
			else:
				vel = vel.move_toward(Vector2.ZERO, 900 * DT)
				if has_pose("stand"):
					scripted_anim = "stand"
			_face_target()
			return
		lane_offset = 0.0
	# waiting: hold a lane at a distance, on our current side, spread out from friends
	var hold := (keep if not queues else minf(keep, 60.0)) + (20.0 if drilled else 0.0)
	var desired_w := Vector2(tp.x + (room.manners.side_for(self) if queues else side) * hold, tp.y + lane_offset)
	if protect != null and is_instance_valid(protect) and not protect.dead:
		# cover the ally: stand on their lane, a step toward the target, with the guard up when it gets close
		var toward := signf(tp.x - protect.position.x)
		if toward == 0.0:
			toward = -float(side)
		desired_w = Vector2(protect.position.x + toward * 46.0, protect.position.y)
		if absf(dx) < 110 and absf(position.y - tp.y) < 20 and randf() < 0.05 and state in ["idle", "walk"]:
			_face_target()
			set_state("guard")
			guard_t = 99
			guard_hold = 50
			return
	if drilled and room.count_team_near(self, 160) >= 2:
		desired_w.x = tp.x + side * hold * 0.8
	_move_toward(_around(desired_w) if queues else _past(desired_w), ai_speed * 0.7)
	if guard_chance > 0.4 and absf(dx) < 90 and randf() < 0.02:
		set_state("guard")
		guard_hold = 40
	_face_target()

## Side `s` of the target, or the other one if a wall is so close there that nobody fits in between. Without this two people
## in the same corner stood in one spot for ever: one of them wanted to get away from the other, straight through the wall.
func _open_side(s: int) -> int:
	var west: float = target.position.x - room.edge_west()
	var east: float = room.edge_east() - target.position.x
	return -s if (west if s < 0 else east) < 30.0 and (east if s < 0 else west) > 60.0 else s

## Whoever has to get to the other side of his target walks round it, not through it.
func _around(goal: Vector2) -> Vector2:
	var tp := target.position
	if signf(goal.x - tp.x) == signf(position.x - tp.x) or absf(position.x - tp.x) > 120.0:
		return _past(goal)
	var way := 1.0 if position.y >= tp.y else -1.0
	# too close to the edge there: on the other side, unless something bars that way: where he stands, or where his target's body pushes him to
	var dx := position.x - tp.x
	if absf(room.clamp_ground(Vector2(tp.x, tp.y + way * 34.0)).y - tp.y) < 28.0 and not _foot_at(Vector2(position.x, tp.y)).has_area() \
			and not (absf(dx) < 14.0 and _foot_at(Vector2(tp.x + signf(dx) * 14.0, tp.y)).has_area()):
		way = -way
	return _past(Vector2(goal.x, tp.y + way * 34.0))

## A column or a bench on the way: first to the nearer end of its foot, then on. Without this they walk against it for as long
## as the target stands behind it.
func _past(goal: Vector2) -> Vector2:
	var foot := _foot_at(goal)
	if foot.has_area():
		goal.y = _beside(foot, goal.y, goal.y)
	var hw := half_w * 0.7
	for lies: Rect2 in room.feet():           # it lies across, between him and the place he wants to: out to one end of it, then past that
		var from := lies.position.x - hw
		var to := lies.end.x + hw
		if goal.x <= from or goal.x >= to or position.x < from - 30.0 or position.x > to + 30.0:
			continue
		if not (position.y > lies.position.y - 2.0 and goal.y <= lies.position.y - 2.0 or position.y < lies.end.y + 2.0 and goal.y >= lies.end.y + 2.0):
			continue
		if position.x <= from or position.x >= to:
			if _clear_to(goal):
				return Vector2(position.x, goal.y)
			continue
		var ends := [Vector2(from - 3.0, position.y), Vector2(to + 3.0, position.y)]
		if position.x > lies.get_center().x:
			ends.reverse()
		for end: Vector2 in ends:
			if end.x > room.edge_west() + 12.0 and end.x < room.edge_east() - 12.0 and not _foot_at(end).has_area():
				return end
	var way := signf(goal.x - position.x)
	for step in [6.0, 18.0, 30.0]:
		if step > absf(goal.x - position.x):
			break
		foot = _foot_at(Vector2(position.x + way * step, position.y))
		if foot.has_area():
			return Vector2(position.x + way * step, _beside(foot, position.y, goal.y))
	return goal

## Is it worth while to go to that depth right here, and is the way on from there clear? Not if he is as good as there (_move_toward stops
## three units before its goal, and he would stand here for good), and not if the next thing stands at that depth (he would change his mind
## between the two for ever).
func _clear_to(goal: Vector2) -> bool:
	var down := goal.y - position.y
	if absf(down) < 3.5 or _foot_at(Vector2(position.x, position.y + signf(down) * 4.0)).has_area():
		return false
	for step in [6.0, 18.0, 30.0]:
		if step <= absf(goal.x - position.x) and _foot_at(Vector2(position.x + signf(goal.x - position.x) * step, goal.y)).has_area():
			return false
	return true

## The foot of whatever solid thing he would touch at this place (measured like Room.move_actor).
func _foot_at(p: Vector2) -> Rect2:
	var hw := half_w * 0.7
	var box := Rect2(p.x - hw, p.y - 2.0, hw * 2.0, 4.0)
	for foot: Rect2 in room.feet():
		if box.intersects(foot):
			return foot
	return Rect2()

## Past it above or below: on the side on which his goal `to` lies, or on the nearer one if it is neither. (The nearer one for the sake of
## three steps leads into the slot between a post and the wall, and out of there he runs into his target's shoulder, again and again.)
func _beside(foot: Rect2, y: float, to: float) -> float:
	var up := foot.position.y - 3.0
	var down := foot.end.y + 3.0
	if up < room.walk_top + 1.0 or down > room.walk_bot - 1.0:
		return down if up < room.walk_top + 1.0 else up
	if to <= up or to >= down:
		return up if to <= up else down
	return up if y - up < down - y else down

func _anim_for_state() -> Array:
	if frozen and taunt_t > 0 and at_ease():
		# a scene caught them in mid-taunt: the fist does not stay in the air for the whole conversation
		taunt_t = 0
		if scripted_anim == "victory":      # and not a pose the scene has given them
			scripted_anim = ""
	return super._anim_for_state()

func _ranged_behavior() -> void:
	var tp := target.position
	var dx := position.x - tp.x
	var adx := absf(dx)
	var desired := Vector2(tp.x + side * 160.0, tp.y)
	if adx < 70:
		desired.x = tp.x + side * 200.0
	if pending_attack == "" or pending_attack == "e_throw":
		var aligned := absf(position.y - tp.y) < 10
		if aligned and adx > 80 and adx < 240 and room.on_screen(self, 10):
			_face_target()
			vel = vel.move_toward(Vector2.ZERO, 900 * DT)
			react_t -= 1
			if react_t <= 0:
				pending_attack = ""
				stuck_t = 0
				_launch_attack("e_throw")
			return
	elif adx < 40:
		_face_target()
		var a := pending_attack
		pending_attack = ""
		_launch_attack(a)
		return
	# Another choice after a while: soon when he is cornered and has no room for a throw, later when he has chosen his fists and
	# nobody comes near. How long that second while is decides how hard a street is, see tuning.json.
	stuck_t += 1
	var no_room := adx <= 80.0 and pending_attack in ["", "e_throw"]
	if stuck_t > (150 if no_room else int(Content.tune("throwers", "rethink_act4" if banded() else "rethink", 900.0))):
		stuck_t = 0
		pending_attack = choose_attack()
	_move_toward(_past(desired), ai_speed)

func _launch_attack(id: String) -> void:
	if id == "":
		return
	var d: Dictionary = Content.attack(id)
	if d.is_empty():
		_release_token()          # a blow nobody knows: the next one gets his turn, or nobody would ever strike again
		return
	if announces and call_for != id:
		# "Ladies and gentlemen: my elbow!" - the move comes when the sentence is out
		call_for = id
		calling = int(Content.tune("act4", "announce", 26.0))
		var calls: Dictionary = Content.enemies.get("gangs", {}).get(gang, {}).get("calls", {})
		var words: Array = calls.get(id, calls.get("any", []))
		if not words.is_empty():
			room.call_out(self, str(words[randi() % words.size()]), 1.0)
		return
	call_for = ""
	start_attack(id)
	if gang != "" and not announces and team == TEAM_ENEMY:
		room.manners.say(self, "says", 0.35)
	cooldowns[id] = 40 + int(d.get("recovery", 20))
	if d.get("telegraph", false) and team == TEAM_ENEMY:
		# each kind of tell has its own cue; plain heavy attacks only announce the slow ones
		match CombatMarks.tell_kind(d):
			"unblockable": Audio.sfx("tell_unblock", -3.0, 0.0)
			"break": Audio.sfx("tell_break", -4.0, 0.0)
			_:
				if int(d.get("startup", 0)) >= 18:
					Audio.sfx("tell_heavy", -7.0, 0.05)
		if room and CombatMarks.tell_kind(d) == "unblockable":
			room.tutor_arm("unblockable")
	if d.get("air", false):
		vz = 260.0
		z = 0.5
		vel.x = facing * 150.0

## The two pauses of a performer: the call before the move, and the bow after one that landed. Both are open to anybody.
func _perform() -> void:
	vel = vel.move_toward(Vector2.ZERO, 900 * DT)
	if bow_t > 0:
		bow_t -= 1
		scripted_anim = "bow" if has_pose("bow") else "victory"
		if bow_t <= 0:
			scripted_anim = ""
		return
	calling -= 1
	_face_target()
	scripted_anim = "announce" if has_pose("announce") else "victory"
	if calling <= 0:
		scripted_anim = ""
		_launch_attack(call_for)

## He jumped down from above: no steering before his feet are on the ground, then a moment to get up from the crouch.
func _land() -> void:
	vel = Vector2.ZERO
	if is_airborne():
		scripted_anim = "jump" if has_pose("jump") else ""
		return
	landing = false
	scripted_anim = ""
	decide_cd = 16
	room.spawn_fx("dust", position, 2.0)
	Audio.sfx("land", -6.0, 0.1)
	_face_target()

func take_bow() -> void:
	if announces and not dead:
		if room:
			room.manners.say(self, "says", 0.4)
		bow_t = int(Content.tune("act4", "bow", 20.0))
		guard_hold = 0

## He has had enough: he says so, turns round and walks out of the picture, and nobody touches him any more. He counts and pays as if he
## had been beaten.
func lose_heart(say: String = "") -> void:
	if dead or ally or is_boss or leaving != 0 or room == null:
		return
	_release_token()
	errand = {}
	errand_spot = Vector2.INF
	pending_attack = ""
	seek_spot = Vector2.INF
	protect = null
	hold = false
	calling = 0
	bow_t = 0
	scripted_anim = ""
	team = TEAM_NEUTRAL
	leaving = 1 if position.x > room.cam_x else -1
	if room.player and absf(room.player.position.x - position.x) < 200.0:
		leaving = 1 if position.x >= room.player.position.x else -1
	if say != "":
		room.call_out(self, say, 1.6)
	room.on_enemy_defeated(self)

func _go_home() -> void:
	var way := (_past(position + Vector2(leaving * 40.0, 0.0)) - position).normalized() * maxf(ai_speed, 70.0)
	vel = vel.move_toward(Vector2(way.x, way.y * depth_mult), 600 * DT)
	facing = leaving
	if state == "idle":
		set_state("walk")
	if state_t > 860:         # something stands in his way
		modulate.a = maxf(modulate.a - DT * 1.5, 0.0)
	if not room.on_screen(self, -24.0) or position.x < -60.0 or position.x > room.width + 60.0 or state_t > 900:
		room.remove_actor(self)

## Somebody with a job to do: {"kind": "nail", "ticks": 240, "spots": [[460, 232], ..], "speed": 90, "anim": "hammer",
## "again": true, "keep": true}. He walks to the nearest spot nobody else works at, needs `ticks` undisturbed ticks there,
## then Story.on_errand(room, self, "done"). With "again" he goes on to the next spot, otherwise he joins the fight.
## A hit ends the errand (Story.on_errand(.., "broken")), with "keep" he only has to start over.
func _run_errand() -> void:
	if token:
		_release_token()
	pending_attack = ""
	intent = "approach"
	if errand_spot == Vector2.INF and not _pick_errand_spot():
		errand = {}
		scripted_anim = ""
		return
	if position.distance_to(errand_spot) > 5.0:
		scripted_anim = ""
		errand_t = 0
		var far := position.distance_to(errand_spot)
		errand_stuck = 0 if far < errand_near - 0.2 else errand_stuck + 1      # counted by the way he makes: a table stops him, not his speed
		errand_near = minf(errand_near, far)
		if errand_stuck < 90 or far > 40.0:
			if errand_stuck > 16:      # somebody or something is in the way: round it, towards us first, then along the wall
				var side := 30.0 if ((errand_stuck - 16) / 45) % 2 == 0 else -30.0
				_move_toward(position + Vector2(signf(errand_spot.x - position.x) * 12.0, side), float(errand.get("speed", ai_speed)))
			else:
				_move_toward(errand_spot, float(errand.get("speed", ai_speed)))
			return
	errand_stuck = 0
	vel = vel.move_toward(Vector2.ZERO, 900 * DT)
	if errand.has("facing"):
		facing = int(errand.facing)
	var act := str(errand.get("anim", ""))
	if act != "":
		scripted_anim = act if has_pose(act) else "attack_a" if has_pose("attack_a") else ""
	errand_t += 1
	if errand_t < int(errand.get("ticks", 1)):
		return
	var done := errand.duplicate()
	var i := errand_i
	errand_t = 0
	errand_spot = Vector2.INF
	errand_i = -1
	scripted_anim = ""
	room.errand_done["%s:%d" % [done.get("kind", ""), i]] = true
	if not done.get("again", false):
		errand = {}
	Story.on_errand(room, self, done, "done", i)

func _pick_errand_spot() -> bool:
	var spots: Array = errand.get("spots", [])
	var best := INF
	for i in spots.size():
		if room.errand_done.has("%s:%d" % [errand.get("kind", ""), i]):
			continue
		if room.actors.any(func(a): return a is Enemy and a != self and not a.dead and a.errand_i == i and a.errand.get("kind", "") == errand.get("kind", "")):
			continue
		var at := Vector2(float(spots[i][0]), float(spots[i][1]))
		if position.distance_to(at) < best:
			best = position.distance_to(at)
			errand_i = i
			errand_spot = room.clamp_ground(at)
			errand_near = INF
	return best < INF

func on_attack_end() -> void:
	if announces and atk_targets > 0:
		take_bow()
	_release_token()
	if acrobat and randf() < 0.3 and not is_boss:
		vel.x = -facing * 140.0

func _release_token() -> void:
	if token and room:
		room.release_token(self)
	token = false
	intent = "wait"

## Straight in at his own depth, round whatever stands at the edge of the picture.
func _enter_screen() -> void:
	var cam_l: float = room.cam_left()
	var cam_r: float = room.cam_right()
	if position.x < cam_l + 24:
		_move_toward(_past(Vector2(cam_l + 40, position.y)), ai_speed)
		facing = 1
	elif position.x > cam_r - 24:
		_move_toward(_past(Vector2(cam_r - 40, position.y)), ai_speed)
		facing = -1
	else:
		entering = false

## Nothing has happened in this fight for a long time (Room._watch_standstill): he forgets what he was about to do, and if he is
## not in the picture he comes in again, from the other side.
func start_afresh() -> void:
	if dead or hold or is_boss or not errand.is_empty():
		return
	_release_token()
	intent = "approach"
	pending_attack = ""
	decide_cd = 0
	stuck_t = 0
	taunt_t = 0
	seek_spot = Vector2.INF
	protect = null
	scripted_anim = ""
	if room.on_screen(self, 0.0) and not entering:
		return
	var x: float = room.cam_left() - 24.0 if position.x > room.cam_x else room.cam_right() + 24.0
	if x < room.edge_west() + 10.0 or x > room.edge_east() - 10.0:
		x = room.cam_right() + 24.0 if x < room.edge_west() + 10.0 else room.cam_left() - 24.0
	x = clampf(x, room.edge_west() + 10.0, room.edge_east() - 10.0)
	position = Vector2(x, room.free_y(x))
	z = 0.0
	entering = not room.on_screen(self, 20.0)

func _move_toward(p: Vector2, sp: float) -> void:
	var to := p - position
	to.y = clampf(to.y, -200, 200)
	var sep := Vector2.ZERO
	for o in room.actors:
		if o == self or o.team != team or o.dead:
			continue
		var d: Vector2 = position - o.position
		if absf(d.x) < 22 and absf(d.y) < 10:
			sep += Vector2(signf(d.x) if d.x != 0 else randf_range(-1, 1), signf(d.y) if d.y != 0 else randf_range(-1, 1)) * 40.0
	var dir := to
	if dir.length() < 3.0:
		vel = vel.move_toward(sep, 800 * DT)
		return
	dir = dir.normalized()
	var target_v := Vector2(dir.x * sp, dir.y * sp * depth_mult) + sep
	vel = vel.move_toward(target_v, 900 * DT)
	if absf(vel.x) > 10 and intent != "wait":
		facing = 1 if vel.x > 0 else -1
	if state == "idle" and vel.length() > 4:
		set_state("walk")

func _face_target() -> void:
	if target:
		var dx := target.position.x - position.x
		if absf(dx) > 2:
			facing = 1 if dx > 0 else -1

## Called by the room when a hostile starts an attack nearby: blockers raise their guard.
func notice_attack(attacker: Actor) -> void:
	if dead or not can_act() or ally:
		return
	if absf(attacker.position.x - position.x) > 70 or absf(attacker.position.y - position.y) > 16:
		return
	if bow_t > 0 or calling > 0 or not errand.is_empty():
		return
	var front := signf(attacker.position.x - position.x) == float(facing)
	if not front:
		return
	if randf() < guard_chance * (1.0 if not is_boss else 1.0):
		set_state("guard")
		guard_t = 99  # enemies never get perfect guards
		guard_hold = randi_range(24, 44)

func on_blocked(attacker: Actor) -> void:
	if counter_attacks or is_boss:
		if randf() < (0.45 if not is_boss else 0.6) and counter_pending <= 0:
			counter_pending = 6
			guard_hold = maxi(guard_hold, 10)

func _counter_attack() -> String:
	return "e_counter"

func perfect_window() -> int:
	return -1

func calc_raw(d: Dictionary) -> float:
	var p := float(d.get("power", 5)) * power_mult
	if atk_id == "e_swing" and held != "":
		p += float(Content.weapon(held).get("power", 6)) * 0.6 * power_mult
	if room and room.dark_brawl > 0.0 and target is Enemy:
		p *= 0.5                 # they meant somebody else
	return p

func projectile_raw(id: String) -> float:
	return float(Content.weapon(id).get("throw_power", 8)) * 0.75 * power_mult

func spawn_projectile() -> void:
	if room == null:
		return
	var item := throw_item
	if held != "" and Content.weapon(held).get("family", "") == "throwable":
		item = held
		held = ""
		weapon_spr.visible = false
	room.spawn_projectile(self, item, Vector2(position.x + facing * 10, position.y), z + 30.0, facing, 1)

func take_damage_and_react(attacker: Actor, d: Dictionary, raw: float, dir: int, force: bool) -> void:
	if queues and d.get("thrown", false) and not d.get("knockdown", false):
		d = d.duplicate()
		d["knockdown"] = true          # anything thrown into the line bowls it over
	var stood := state != "knockdown"
	super.take_damage_and_react(attacker, d, raw, dir, force)
	if stood and state == "knockdown" and room:
		room.floored.emit(self, attacker, d)
	pending_attack = ""
	hold = false
	seek_spot = Vector2.INF
	calling = 0
	call_for = ""
	bow_t = 0
	scripted_anim = ""
	if not errand.is_empty():
		var was := errand
		var i := errand_i
		errand_t = 0
		if not was.get("keep", false):
			errand = {}
			errand_spot = Vector2.INF
			errand_i = -1
		Story.on_errand(room, self, was, "broken", i)
	if queues and room and state == "knockdown" and team == TEAM_ENEMY and (d.get("bowls", false) or d.get("thrown", false)):
		room.manners.struck(self, dir, attacker)
	if arche_id == "blocker" and state == "knockdown" and attacker and attacker.team == TEAM_PLAYER and room:
		room.tutor_event("guard_broken")
	if token and state in ["knockdown"]:
		_release_token()
	if held != "" and state == "knockdown" and not is_boss:
		drop_weapon(true)

## Nobody raises a hand while the room is hushed.
func start_attack(id: String, def_override: Dictionary = {}) -> bool:
	if room != null and room.hushed and team == TEAM_ENEMY:
		pending_attack = ""
		return false
	return super.start_attack(id, def_override)

func on_defeated() -> void:
	_release_token()
	super.on_defeated()
	if room:
		room.on_enemy_defeated(self)

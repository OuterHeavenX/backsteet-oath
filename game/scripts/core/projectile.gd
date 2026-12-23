class_name Projectile
extends Node2D
## Thrown weapons, bottles, bricks, fish, crates, tires (and Lou's lobbed crates).
## Ground position + z like actors. Lands as a pickup when it should be recoverable.

var room: Node
var owner_actor: Actor
var team := 0
var weapon_id := ""
var kind := "spin"
var raw := 10.0
var durability := 1
var vx := 0.0
var vy := 0.0
var z := 0.0
var vz := 0.0
var half_w := 7.0
var depth_r := 4.0
var hit: Dictionary = {}
var life := 0
var lob := false
var rolling := false
var done := false
var spr: Sprite2D
var shadow: Sprite2D
var knockdown := false
var flat := false            # keeps its height: hit on by a bat
var pierce := false          # goes through everybody in its lane
var bat_side := 0.0          # on which side of it the batter stood at the last tick

func setup(r: Node, owner_a: Actor, id: String, from: Vector2, hz: float, dir: int, dur: int, power: float) -> void:
	room = r
	owner_actor = owner_a
	team = owner_a.team if owner_a else Actor.TEAM_NEUTRAL
	weapon_id = id
	var w: Dictionary = Content.weapon(id)
	kind = w.get("throw", "spin")
	knockdown = w.get("knockdown", false)
	durability = dur
	raw = power
	position = from
	z = hz
	vx = dir * (260.0 if not w.get("carry", false) else 230.0)
	vz = 60.0
	if kind == "roll":
		vz = 0.0
		z = maxf(hz - 30.0, 0.0)
		vx = dir * 210.0
	shadow = Sprite2D.new()
	shadow.texture = Actor._shadow_tex()
	shadow.scale = Vector2(0.6, 0.6) * Actor._shadow_scale
	add_child(shadow)
	spr = Sprite2D.new()
	var wi := SpriteLib.weapon_info(id)
	spr.texture = wi.texture
	spr.scale = Vector2(wi.scale, wi.scale)
	spr.flip_h = dir < 0 and not w.get("carry", false)      # a crate or a sack flies as it lay there, with its lettering the right way round
	add_child(spr)

func setup_lob(r: Node, owner_a: Actor, id: String, from: Vector2, hz: float, to: Vector2, power: float) -> void:
	setup(r, owner_a, id, from, hz, 1, 1, power)
	lob = true
	var t := 0.95
	vx = (to.x - from.x) / t
	vy = (to.y - from.y) / t
	vz = 0.5 * 900.0 * t - hz / t
	kind = "break"

func tick() -> void:
	if done:
		return
	life += 1
	position.x += vx * Actor.DT
	position.y += vy * Actor.DT
	if flat:
		spr.rotation += signf(vx) * 0.6
	elif kind == "roll" and z <= 0.0:
		z = 0.0
		spr.rotation += signf(vx) * 0.25
	else:
		vz -= 900.0 * Actor.DT * (0.55 if not lob else 1.0)
		z += vz * Actor.DT
		if kind == "spin":
			spr.rotation += signf(vx) * 0.45
	position.y = clampf(position.y, room.walk_top, room.walk_bot)
	spr.position = Vector2(0, -z - 4)
	shadow.position = Vector2(0, 0)
	if room.batter != null and not pierce and not lob and team == Actor.TEAM_PLAYER:
		_meet_batter()
	if not room.returns.is_empty() and team == Actor.TEAM_ENEMY:
		_meet_fist()
	if not lob or z < 16.0:
		_check_hits()
	if done:
		return
	var out: bool = position.x < -20 or position.x > room.width + 20
	if flat:
		if out or life > 400 or position.x < room.vis_left() - 60.0 or position.x > room.vis_left() + room.screen_width() + 60.0:
			finish()
		return
	if kind == "roll" and (room.point_blocked(position, 6.0) or position.x < 4 or position.x > room.width - 4):
		_land()
		return
	if z <= 0.0 and kind != "roll":
		z = 0.0
		_land()
		return
	if out or life > 400:
		finish()

## Double Play: a throw that passes Tess is hit on. It flies level through the whole lane, faster and harder, and floors
## everybody it meets.
func _meet_batter() -> void:
	var b = room.batter
	if not is_instance_valid(b) or b.dead or not b.ready_to_bat():
		return
	var side := signf(b.position.x - position.x)
	var passed := bat_side != 0.0 and side != bat_side      # both of them move, so compare sides and not places
	bat_side = side
	if not passed or absf(b.position.y - position.y) > Content.tune("act4", "play_lane", 14.0):
		return
	pierce = true
	flat = true
	knockdown = true
	vx *= Content.tune("act4", "play_flight", 1.6)
	raw *= Content.tune("act4", "play_power", 1.5)
	vz = 0.0
	z = 22.0
	hit.clear()
	b.swing()
	Audio.sfx("weapon_hit_blunt", 2.0, 0.0)
	room.spawn_fx("hit_heavy", Vector2(position.x, position.y - z), 0.0)
	room.float_text(b.position + Vector2(0, -66), "DOUBLE PLAY!", Color(1.0, 0.86, 0.35))
	room.do_hitstop(5)
	room.impulse(Vector2(signf(vx), 0), 1.6)

## Where room.returns is set, a PUNCH or a KICK in time sends what comes flying back to where it came from, faster and harder.
func _meet_fist() -> void:
	var p: Player = room.player
	if p == null or p.dead or not p.control_enabled or p.is_airborne() or lob:
		return
	var ahead := (position.x - p.position.x) * p.facing
	if ahead < 0.0 or ahead > float(room.returns.get("reach", 64.0)) or signf(vx) == float(p.facing) or absf(position.y - p.position.y) > float(room.returns.get("depth", 12.0)):
		return
	if p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) > int(room.returns.get("ticks", 14)):
		return
	team = p.team
	owner_actor = p
	vx = -vx * float(room.returns.get("speed", 1.3))
	raw *= float(room.returns.get("power", 1.5))
	knockdown = true
	flat = kind != "roll"
	vz = 0.0
	hit.clear()
	hit[p.get_instance_id()] = true
	if not Content.weapon(weapon_id).get("carry", false):
		spr.flip_h = not spr.flip_h
	Audio.sfx("weapon_hit_blunt", 0.0, 0.05)
	room.spawn_fx("hit_heavy", Vector2(position.x, position.y - z), 0.0)
	room.float_text(p.position + Vector2(0, -66), "RETURN!", Color(1.0, 0.86, 0.35))
	room.do_hitstop(4)
	room.trick.emit("return", owner_actor, "hit", false)

func _check_hits() -> void:
	for t in room.actors:
		if t.team == team or t.team == Actor.TEAM_NEUTRAL or not t.is_hittable():
			continue
		var key: int = t.get_instance_id()
		if hit.has(key):
			continue
		if absf(t.position.x - position.x) > t.half_w + half_w:
			continue
		if absf(t.position.y - position.y) > 10.0 + t.depth_r + (12.0 if lob else 0.0):
			continue
		if z > t.z + t.cur_height() + 4 or z + 8 < t.z:
			continue
		hit[key] = true
		# Quick Hands: guarding player catches incoming objects
		if t is Player and t.state == "guard" and GameState.has_skill("retrieve") and t.held == "" and signf(position.x - t.position.x) == float(t.facing) and not Content.weapon(weapon_id).get("carry", false):
			t.equip_weapon(weapon_id, durability)
			room.float_text(t.position + Vector2(0, -60), "Caught!", Color(0.5, 1, 1))
			finish()
			return
		# Heavy objects (crates, trash cans, tires, bricks) thrown by the player smash through a raised guard.
		var d := {"power": raw, "kb": 160 if knockdown else 90, "launch": 140, "hitstun": 26, "knockdown": knockdown, "depth": 10,
			"sfx": "weapon_hit_blunt", "fx": "hit_heavy" if knockdown else "hit_spark", "hitstop": 5, "shake": 1, "dizzy": Content.weapon(weapon_id).get("dizzy", 12),
			"guard_break": knockdown and team == Actor.TEAM_PLAYER, "weapon": weapon_id, "thrown": true}
		var attacker: Actor = owner_actor if owner_actor and is_instance_valid(owner_actor) else room.hazard_actor
		var res: String = t.receive_hit(attacker, d, raw, 1 if vx > 0 else -1)
		if attacker is Player and res != "miss":
			room.trick.emit("thrown", t, res, t.dead or t.state == "knockdown")
		if res == "miss" or pierce:
			continue
		match kind:
			"break":
				_break()
				return
			"roll":
				pass
			"bounce":
				vx = -vx * 0.25
				vz = 140.0
			_:
				vx = -vx * 0.2
				vz = 100.0
		if kind != "roll" and kind != "break":
			return
	# breakable props: only the player's throws smash crates, so enemy bottles never destroy the things
	# a room leaves out for the player to use
	if team != Actor.TEAM_PLAYER:
		return
	for p in room.props:
		if p.broken or not (p.breakable or p.on_hit.is_valid()) or hit.has(p.get_instance_id()):
			continue
		if absf(p.position.x - position.x) < p.half_w + 6 and absf(p.position.y - p.depth_r - position.y) < p.depth_r + 8 and z < 30:
			hit[p.get_instance_id()] = true
			if p.breakable:
				p.break_open()
			else:
				p.receive_hit(owner_actor if is_instance_valid(owner_actor) else null, {}, raw, 1 if vx > 0 else -1)      # a thing of a scene that answers blows
			if kind == "break":
				_break()
			else:
				vx = -vx * 0.2
			return

func _land() -> void:
	match kind:
		"break":
			_break()
		_:
			if durability > 0:
				room.spawn_weapon_pickup(weapon_id, room.clamp_ground(position), durability, 0.0)
			finish()

func _break() -> void:
	var w: Dictionary = Content.weapon(weapon_id)
	Audio.sfx(w.get("break_sfx", "bottle_break"))
	room.spawn_debris(w.get("break_fx", "debris_glass"), Vector2(position.x, position.y - z))
	if lob:
		room.shake(2)
		# area damage on landing for lobbed crates
		for t in room.actors:
			if t.team != team and t.team != Actor.TEAM_NEUTRAL and t.is_hittable() and not hit.has(t.get_instance_id()):
				if absf(t.position.x - position.x) < 22 and absf(t.position.y - position.y) < 14:
					var d := {"power": raw, "kb": 150, "launch": 150, "hitstun": 26, "knockdown": true, "depth": 14, "sfx": "crate_break", "fx": "hit_heavy", "hitstop": 5}
					var attacker: Actor = owner_actor if owner_actor and is_instance_valid(owner_actor) else room.hazard_actor
					t.receive_hit(attacker, d, raw, 1 if t.position.x > position.x else -1)
	finish()

func finish() -> void:
	done = true
	room.remove_projectile(self)

class_name NPC
extends Actor
## Neighbors, shopkeepers, followers (Biscuit the dog, escorted Mr. Hollis) and the ally Jett.

var npc_id := ""
var mode := "idle"           # idle, wander, follow, cower, behind_counter, pass (ambient passer-by), leave (a scene walks them off)
var pass_dir := 1
var pass_fade := 1.0
var pass_last_x := 0.0
var pass_stuck := 0
var talkable := true
var shop := ""
var home := Vector2.ZERO
var wander_dir := 1
var wander_t := 0
var follow_target: Actor = null
var follow_gap := 34.0
var escort := false
var on_job := false          # he belongs to the call or the ride that runs: he can be spoken to in a closed street (Room.close_street)
var bark_t := 0
var label_override := ""
var swing_t := 0             # "batter": ticks left of the swing
var bat_side := 1
var bat_turn := 0
var bat_wait := 0            # she stays where she is while the throw is on its way
var bat_spot := Vector2.INF
var strikes := false         # "batter": whoever comes too close to her gets the bat too, now and then (no boss)
var strike_cd := 60
var strikes_boss := 0.0      # .. and a boss, for this share of his health (0 = she leaves him to Nico)

func setup_npc(id: String, sprite_id: String, pos: Vector2, opts: Dictionary) -> void:
	npc_id = id
	setup_visual(sprite_id)
	position = pos
	home = pos
	display_name = Content.character_name(id)
	mode = opts.get("mode", "idle")
	rest_pose = opts.get("pose", "")
	shop = opts.get("shop", "")
	facing = int(opts.get("facing", -1))
	talkable = opts.get("talk", true)
	label_override = opts.get("label", "")
	team = TEAM_NEUTRAL
	walk_speed = 40.0
	if id == "biscuit":
		height = 20.0
		half_w = 8.0
		walk_speed = 110.0
	if mode == "follow":
		walk_speed = 95.0 if id != "biscuit" else 120.0
	if mode == "batter":
		walk_speed = 128.0
	on_job = opts.get("on_job", false)
	if opts.get("escort", false):
		escort = true
		team = TEAM_PLAYER
		max_hp = int(opts.get("hp", 60))
		hp = max_hp
		walk_speed = 70.0
		combo_limit = 2

func is_hittable() -> bool:
	if not escort:
		return false
	return super.is_hittable()

func think() -> void:
	if frozen:
		return
	match mode:
		"idle", "behind_counter":
			vel = vel.move_toward(Vector2.ZERO, 400 * DT)
			if room and room.player and absf(room.player.position.x - position.x) < 70 and mode == "idle" and rest_pose == "" and scripted_anim == "":
				facing = 1 if room.player.position.x > position.x else -1
			elif rest_pose == "play" and scripted_anim == "":
				facing = -1                        # the keys are on the left of everybody who plays
		"wander":
			wander_t -= 1
			if wander_t <= 0:
				wander_t = randi_range(90, 260)
				wander_dir = [-1, 0, 1][randi() % 3]
				if absf(position.x - home.x) > 120:
					wander_dir = -1 if position.x > home.x else 1
			vel = vel.move_toward(Vector2(wander_dir * walk_speed * 0.6, 0), 300 * DT)
			if wander_dir != 0:
				facing = wander_dir
			if room and room.combat_active():
				mode = "cower"
		"follow":
			if follow_target and is_instance_valid(follow_target) and state in ["idle", "walk"]:
				var to := follow_target.position + Vector2(-follow_target.facing * follow_gap, 4) - position
				if escort and room and room.combat_active():
					to = follow_target.position + Vector2(-follow_target.facing * 50, 0) - position
				if to.length() > 10:
					var d := to.normalized()
					var sp := walk_speed * (1.6 if to.length() > 120 else 1.0)
					vel = vel.move_toward(Vector2(d.x * sp, d.y * sp * 0.7), 500 * DT)
					if absf(vel.x) > 5:
						facing = 1 if vel.x > 0 else -1
				else:
					vel = vel.move_toward(Vector2.ZERO, 500 * DT)
			if npc_id == "biscuit":
				bark_t -= 1
				if bark_t <= 0:
					bark_t = randi_range(240, 600)
					Audio.sfx("dog_bark", -8.0)
		"batter":
			_bat_along()
		"pass":
			# ambient passer-by: strolls across, hurries off when a fight starts, leaves off-screen
			var hurry: bool = room != null and room.combat_active()
			var sp := walk_speed * (2.6 if hurry else 0.8)
			vel = vel.move_toward(Vector2(pass_dir * sp, 0), 300 * DT)
			facing = pass_dir
			# blocked by a prop (hydrant, bench...): sidestep toward the street, then carry on
			pass_stuck = pass_stuck + 1 if absf(position.x - pass_last_x) < 0.15 else 0
			pass_last_x = position.x
			if pass_stuck > 12 and room:
				position.y = clampf(position.y + 14.0, room.walk_top + 2.0, room.walk_bot - 2.0)
				pass_stuck = 0
			if room:
				var at_edge: bool = (pass_dir > 0 and position.x >= room.width - 14.0 - half_w) or (pass_dir < 0 and position.x <= 14.0 + half_w)
				if at_edge or (not room.on_screen(self, 40) and ((pass_dir > 0 and position.x > room.cam_right()) or (pass_dir < 0 and position.x < room.cam_left()))):
					pass_fade -= DT * 2.0
					modulate.a = maxf(pass_fade, 0.0)
					if pass_fade <= 0.0:
						room.remove_npc(self)
		"cower":
			vel = vel.move_toward(Vector2.ZERO, 400 * DT)
			if room and not room.combat_active() and state_t > 120:
				mode = "wander" if home != Vector2.ZERO else "idle"

## Tess and her bat. She keeps a step behind Nico; as soon as he holds something to throw she stands ahead of him in his
## lane and taps the bat. Set `room.batter` to her, and every throw that passes her becomes a Double Play (Projectile).
func _bat_along() -> void:
	if room == null or room.player == null:
		return
	var p: Player = room.player
	if swing_t > 0:
		swing_t -= 1
		vel = Vector2.ZERO
		scripted_anim = "swing" if has_pose("swing") else "attack_a" if has_pose("attack_a") else ""
		if swing_t <= 0:
			scripted_anim = ""
		return
	strike_cd -= 1
	if strikes and strike_cd <= 0 and bat_wait <= 0 and not batting() and _strike():
		return
	bat_turn = bat_turn + 1 if p.facing != bat_side else 0
	if bat_turn > 18:              # he only looked round: she does not run to and fro
		bat_side = p.facing
		bat_turn = 0
	var goal := p.position + Vector2(-bat_side * 40.0, 7.0)
	if batting():
		goal = p.position + Vector2(bat_side * Content.tune("act4", "play_lead", 70.0), 0.0)
		bat_spot = goal
		bat_wait = 45
	elif bat_wait > 0:
		bat_wait -= 1
		goal = bat_spot
	goal = room.clamp_ground(Vector2(clampf(goal.x, room.edge_west() + 14.0, room.edge_east() - 14.0), goal.y))
	var to := goal - position
	if to.length() > 5.0:
		var sp := walk_speed * (1.5 if to.length() > 70.0 else 1.0)
		var d := to.normalized()
		vel = vel.move_toward(Vector2(d.x * sp, d.y * sp * 0.8), 700 * DT)
		if absf(vel.x) > 8.0:
			facing = 1 if vel.x > 0 else -1
	else:
		vel = vel.move_toward(Vector2.ZERO, 700 * DT)
		facing = bat_side

## One blow at the nearest man within reach of the bat. It staggers him and costs him a tenth of his health.
func _strike() -> bool:
	var near: Actor = null
	for a in room.actors:
		if a is Enemy and a.team == TEAM_ENEMY and (not a.is_boss or strikes_boss > 0.0) and not a.dead and a.is_hittable() and a.state != "knockdown" \
				and absf(a.position.y - position.y) < 12.0 and absf(a.position.x - position.x) < 38.0:
			if near == null or absf(a.position.x - position.x) < absf(near.position.x - position.x):
				near = a
	if near == null:
		return false
	strike_cd = int(Content.tune("act4", "bat_every", 150.0))
	var side := 1 if near.position.x >= position.x else -1
	swing()
	facing = side
	near.receive_hit(self, {"power": 0.0, "kb": 120, "launch": 90, "hitstun": 30, "hitstop": 3, "shake": 1, "sfx": "weapon_hit_blunt", "fx": "hit_heavy"},
		float(near.max_hp) * (strikes_boss if near.is_boss else Content.tune("act4", "bat_share", 0.10)) / near.defense_factor(), side)
	return true

## Is there something in Nico's hands that is meant to be thrown?
func batting() -> bool:
	return room != null and room.player != null and room.player.held != "" and Content.weapon(room.player.held).get("family", "") in ["throwable", "heavy"]

func ready_to_bat() -> bool:
	return mode == "batter" and swing_t <= 0 and not frozen

func swing() -> void:
	swing_t = 18
	facing = bat_side

## Townspeople and shopkeepers never put their fists up for nothing: they stand at ease whenever nobody is fighting.
func at_ease() -> bool:
	return super.at_ease() or (room != null and not room.combat_active())

func _anim_for_state() -> Array:
	if mode == "cower" and state in ["idle", "walk"]:
		return ["cower", "loop", 0]
	if npc_id == "biscuit":
		if state == "walk":
			return ["walk", "stride", 0]
		if bark_t > 0 and bark_t < 20:
			return ["bark", "fixed", 0]
		return ["idle", "loop", 0]
	return super._anim_for_state()

func on_defeated() -> void:
	defeated.emit(self)
	if escort and room:
		room.escort_down(self)

func _dead_state() -> void:
	vel = Vector2.ZERO
	if state_t == 1:
		on_defeated()

func context_label() -> String:
	if label_override != "":
		return label_override
	if shop != "":
		return "Talk to %s" % display_name
	return "Talk to %s" % display_name

class_name Player
extends Actor
## Nico. Reads InputMap actions (keyboard, gamepad, touch and the test bot all feed the same actions).

const BUFFER_TICKS := 8          # ~133 ms action buffer
const ACTIONS := ["punch", "kick", "jump", "interact", "guard"]
const SPECIAL_COLOR := Color(0.3, 0.95, 1.0)

var tickc := 0
var buf: Dictionary = {}
var input_lock := 0
var need_release: Dictionary = {}
var move_input := Vector2.ZERO
var last_tap := {"move_left": -100, "move_right": -100}
var tap_run := false
var kick_hold := 0
var punch_hold := 0
var charging := false
var charge_btn := ""             # "kick" (Oath Breaker) or "punch" (Dragon Uppercut) while charging
var reversal_flip := false       # a Reversal Throw landed: turn to face the foe it tossed
var perfect_counter_t := 0
var door_push := 0
var control_enabled := true
var context_target: Variant = null
var context_text := ""
var always_run := false          # a chase: the stick alone runs
## What a record of the line gives him (after/line_records.gd), {} = nothing: "pace" "quick" "far" "hurt" are factors for his feet, his
## blows, his throws and what he is dealt; "blow" (target, blow, raw) -> raw and "firm" () -> true, he stays on his feet, are Callables.
var boost: Dictionary = {}
var _ahead := 0.0                # "quick": the share of a tick his blow is ahead
var last_press := {"punch": -100, "kick": -100}      # tickc of the last PUNCH and KICK, whatever became of it

func _init() -> void:
	team = TEAM_PLAYER
	display_name = "Nico"
	combo_limit = 3
	lie_time = 36
	dizzy_threshold = 99999.0
	liftable = false

func refresh_stats() -> void:
	max_hp = GameState.max_hp()
	hp = clampi(GameState.hp, 0, max_hp)
	defense = float(GameState.stat("def"))
	var agi := GameState.stat("agi")
	walk_speed = 92.0 * (1.0 + minf(agi * 0.015, 0.3))
	run_speed = 178.0 * (1.0 + minf(agi * 0.01, 0.2) + GameState.run_bonus())
	getup_invuln = 34 + mini(agi, 30)

## Called every physics tick by the room, even during hit-stop, so presses are never lost.
func poll_input() -> void:
	tickc += 1
	if input_lock > 0:
		input_lock -= 1
	for a in need_release.keys():
		if not Input.is_action_pressed(a):
			need_release.erase(a)
	if not control_enabled:
		move_input = Vector2.ZERO
		return
	for a in ACTIONS:
		if Input.is_action_just_pressed(a) and input_lock <= 0 and not need_release.has(a):
			buf[a] = tickc
			if last_press.has(a):
				last_press[a] = tickc
	move_input = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	if move_input.length() > 0.3:
		Playtest.once("first_move")
	for d in ["move_left", "move_right"]:
		if Input.is_action_just_pressed(d):
			if tickc - int(last_tap[d]) < 16:
				tap_run = true
			last_tap[d] = tickc
	if absf(move_input.x) < 0.2:
		tap_run = false
	if Input.is_action_pressed("kick") and not need_release.has("kick"):
		kick_hold += 1
	else:
		if charging and charge_btn == "kick" and kick_hold >= 45 and GameState.has_skill("oath") and can_act():
			_release_charge("oath_breaker")
			return
		if charge_btn == "kick":
			charging = false
		kick_hold = 0
	if Input.is_action_pressed("punch") and not need_release.has("punch"):
		punch_hold += 1
	else:
		if charging and charge_btn == "punch" and punch_hold >= 45 and GameState.has_skill("dragon") and can_act() and held == "":
			_release_charge("dragon_uppercut")
			return
		if charge_btn == "punch":
			charging = false
		punch_hold = 0

func _release_charge(attack_id: String) -> void:
	charging = false
	charge_btn = ""
	kick_hold = 0
	punch_hold = 0
	start_attack(attack_id)
	_special_flash()

## Blocks gameplay actions until currently-held buttons are released (used after menus/doors/dialogue).
func lock_input(ticks: int = 10) -> void:
	input_lock = ticks
	buf.clear()
	for a in ACTIONS + ["run"]:
		if Input.is_action_pressed(a):
			need_release[a] = true

func consume(a: String) -> bool:
	if buf.has(a) and tickc - int(buf[a]) <= BUFFER_TICKS:
		buf.erase(a)
		return true
	return false

func peek(a: String) -> bool:
	return buf.has(a) and tickc - int(buf[a]) <= BUFFER_TICKS

func held_action(a: String) -> bool:
	return control_enabled and Input.is_action_pressed(a) and not need_release.has(a)

# ---------------------------------------------------------------- think
## A quiet stretch of the story in which the player still steers: {"pose": "stroll_hold", "speed": 70} walks in a pose,
## {"pose": "sit", "speed": 0} only sits there. Nobody punches, kicks, jumps or runs; ACTION works as always unless
## "act" is false. Buttons named in "keys" stay in the buffer for the scene, which asks for them with consume(). {} ends it.
var calm: Dictionary = {}

## After a knock-out that is not the end (a bout, a call): he gets up with this much health and has a moment to look round.
func get_up(health: int) -> void:
	dead = false
	lying = false
	visible = true                       # whoever lies there for long blinks, and may just have been gone
	hp = clampi(health, 1, GameState.max_hp())
	GameState.hp = hp
	set_state("getup")
	invuln = 90
	GameState.stats_changed.emit()

## Nothing of a call, a bout or a ride is left on him: he runs only when he wants to, and what must not break is out of his arms.
func at_rest() -> void:
	boost = {}
	_ahead = 0.0
	always_run = false
	if not calm.is_empty():
		set_calm({})
	if held != "" and Content.weapon(held).has("gentle"):
		held = ""
		weapon_spr.visible = false
		if state == "carry":
			set_state("idle")

func set_calm(c: Dictionary) -> void:
	calm = c
	scripted_anim = ""
	buf.clear()
	charging = false
	charge_btn = ""
	if c.is_empty():
		return
	if held != "" and c.get("drop", true):
		drop_weapon()
	if state in ["run", "guard", "carry"]:
		set_state("idle")

func _calm_control() -> void:
	var sp := float(calm.get("speed", 0.0))
	vel = vel.move_toward(Vector2(move_input.x * sp, move_input.y * sp * depth_mult), 900 * DT)
	if sp > 0.0 and absf(move_input.x) > 0.2:
		facing = 1 if move_input.x > 0 else -1
	scripted_anim = str(calm.get("pose", ""))
	for a in buf.keys():
		if a != "interact" and not a in calm.get("keys", []):
			buf.erase(a)
	if not calm.get("act", true):
		return
	if move_input.y < -0.6 and room and room.door_at(self) != {}:
		door_push += 1
		if door_push > 6:
			door_push = 0
			room.try_door(room.door_at(self))
			return
	else:
		door_push = 0
	if consume("interact"):
		_interact()

func think() -> void:
	if perfect_counter_t > 0:
		perfect_counter_t -= 1
	if not control_enabled or dead:
		if state in ["idle", "walk", "run"]:
			vel = vel.move_toward(Vector2.ZERO, 1200 * DT)
		return
	if not calm.is_empty() and state in ["idle", "walk", "run", "carry", "guard"]:
		_calm_control()
		return
	match state:
		"idle", "walk", "run", "carry":
			_ground_control()
		"jump":
			_air_control()
		"attack":
			_attack_control()
		"guard":
			_guard_control()

func _move_speed() -> float:
	var sp := walk_speed
	if held != "":
		var w: Dictionary = Content.weapon(held)
		sp *= 1.0 - 0.05 * float(w.get("slow", 0))
		if w.has("gentle"):
			sp *= float(w.gentle.get("speed", 0.85))
		elif w.get("carry", false):
			var ht := GameState.upgrade_tier("harness")
			sp *= minf(1.0, 0.68 + 0.08 * mini(ht, 3) + 0.04 * maxi(ht - 3, 0))
	if carried_actor:
		sp *= 0.7
	if charging:
		sp *= 0.4
	return sp

func _ground_control() -> void:
	var mv := move_input
	var soft := gentle()
	var want_run: bool = (held_action("run") or tap_run or always_run) and absf(mv.x) > 0.3 and carried_actor == null and (not is_carrying_heavy() or soft.get("run", false)) and not charging
	var sp: float = (run_speed if want_run else _move_speed()) * float(boost.get("pace", 1.0))
	var target := Vector2(mv.x * sp, mv.y * sp * depth_mult)
	var accel := 1600.0 if mv.length() > 0.1 else 2000.0
	vel = vel.move_toward(target, accel * DT)
	if absf(mv.x) > 0.2:
		facing = 1 if mv.x > 0 else -1
	if state in ["idle", "walk", "run"]:
		if want_run and vel.length() > 20:
			if state != "run":
				set_state("run")
				room.tutor_event("run")
		elif state == "run":
			set_state("walk")
	if not charging and (state in ["idle", "walk"]) and carried_actor == null:
		if kick_hold >= 45 and GameState.has_skill("oath"):
			charging = true
			charge_btn = "kick"
		elif punch_hold >= 45 and GameState.has_skill("dragon") and held == "" and not is_carrying_heavy():
			charging = true
			charge_btn = "punch"
		if charging:
			room.spawn_fx("charge_glow", Vector2(0, -height * 0.5), 0.0, self, 30)
	# door entry by pushing up against a door
	if mv.y < -0.6 and room and room.door_at(self) != {}:
		door_push += 1
		if door_push > 6:
			door_push = 0
			room.try_door(room.door_at(self))
			return
	else:
		door_push = 0
	# actions, in priority order
	if consume("interact"):
		if held_action("guard") and held != "":
			drop_weapon()
			return
		_interact()
		return
	if state == "run" and GameState.has_skill("slide") and carried_actor == null and not is_carrying_heavy() and consume("guard"):
		start_attack("slide_tackle"); _special_flash(); return
	if not soft.is_empty() and held_action("guard"):
		_turn_back()
		return
	if held_action("guard") and carried_actor == null and not is_carrying_heavy():
		if consume("jump") and GameState.has_skill("hurricane"):
			start_attack("hurricane_kick"); _special_flash(); return
		if consume("kick") and GameState.has_skill("rising"):
			start_attack("rising_kick"); _special_flash(); return
		if consume("punch") and GameState.has_skill("sweep"):
			start_attack("spin_sweep"); _special_flash(); return
		set_state("guard")
		vel *= 0.3
		return
	if consume("jump") and carried_actor == null and not is_carrying_heavy():
		set_state("jump")
		vz = 300.0
		z = 0.5
		var air_sp := run_speed if state == "run" or want_run else walk_speed
		vel = Vector2(mv.x * air_sp, mv.y * walk_speed * depth_mult)
		Audio.sfx("jump", -6.0)
		return
	if consume("punch"):
		_punch_action(want_run or state == "run")
		return
	if consume("kick"):
		_kick_action(want_run or state == "run")
		return

func _punch_action(running: bool) -> void:
	if carried_actor:
		if GameState.has_skill("giant"):
			start_attack("giant_spin")
			_special_flash()
		else:
			throw_carried()
		return
	if held != "":
		var w: Dictionary = Content.weapon(held)
		if not gentle().is_empty():
			start_attack("shove")
			return
		if w.get("carry", false) or w.get("attack", "") == "":
			throw_held()
			return
		start_attack(w.attack)
		return
	if running:
		if GameState.has_skill("shoulder"):
			start_attack("shoulder"); _special_flash()
		else:
			start_attack("run_punch")
		return
	start_attack("punch_a")

func _kick_action(running: bool) -> void:
	if carried_actor:
		if GameState.has_skill("backbreaker"):
			start_attack("back_breaker")
			_special_flash()
		else:
			throw_carried()
		return
	if is_carrying_heavy() and gentle().is_empty():
		throw_held()
		return
	if running and not is_carrying_heavy():
		start_attack("dropkick")
		return
	start_attack("kick")

func _air_control() -> void:
	# light air steering
	var mv := move_input
	vel.x = move_toward(vel.x, mv.x * maxf(absf(vel.x), walk_speed), 300 * DT)
	if absf(mv.x) > 0.3:
		facing = 1 if mv.x > 0 else -1
	if air_attack_used:
		return
	if consume("guard") and GameState.has_skill("slam"):
		_start_slam()
		return
	if consume("punch"):
		if held != "" and Content.weapon(held).get("attack", "") == "":
			throw_held()
		elif GameState.has_skill("heel"):
			start_attack("heel_drop"); _special_flash()
		else:
			start_attack("jump_punch")
		return
	if consume("kick"):
		start_attack("jump_kick")

func _start_slam() -> void:
	air_attack_used = true
	start_attack("slam_land")
	atk_t = -999  # wait in the air until landing
	vz = minf(vz, -380.0)
	vel.x *= 0.3
	_special_flash()

func _attack_state() -> void:
	if atk_id == "slam_land" and atk_t < 0:
		if is_airborne():
			vz = minf(vz, -380.0)
			return
		atk_t = 0
		z = 0.0
		room.spawn_fx("shockwave", position, 0.0)
		room.shake(4)
		Audio.sfx("slam")
	if atk_id == "giant_spin":
		_giant_spin_update()
	if atk_id == "back_breaker" and atk_t == int(atk.startup) and carried_actor:
		# the carried foe comes down in front of Nico on the frame the impact lands
		var c := carried_actor
		release_carried()
		c.set_state("idle")
		c.position = position + Vector2(facing * 8, 0)
		c.z = 0.0
		c.vz = 0.0
	super._attack_state()
	if boost.has("quick"):
		_ahead += float(boost.quick) - 1.0
		if _ahead >= 1.0:
			_ahead -= 1.0
			if state == "attack" and not is_airborne():
				super._attack_state()

func _giant_spin_update() -> void:
	if carried_actor == null:
		atk_t = int(atk.startup) + int(atk.active)
		return
	if atk_t % 6 == 0:
		facing = -facing
	if atk_t >= int(atk.startup) + int(atk.active) - 1:
		throw_carried(1.4)

func _attack_control() -> void:
	var c: Dictionary = atk.get("cancel", {})
	if c.is_empty():
		return
	if atk_t < int(atk.get("cancel_from", 99)):
		return
	if atk_targets == 0 and atk_id.begins_with("swing") == false and atk_id != "punch_rapid":
		# combos only continue on contact (whiffed jabs recover normally), but buffered presses keep their window
		if atk_t < int(atk.startup) + int(atk.active) + int(atk.recovery) - 2:
			return
	if peek("punch") and c.has("punch"):
		var nxt: String = c.punch
		if atk_id == "punch_b" and GameState.has_skill("rapid"):
			nxt = "punch_rapid"
		if nxt.begins_with("swing") and held == "":
			return
		consume("punch")
		start_attack(nxt)
		if nxt == "punch_rapid":
			_special_flash()
		return
	var kick_next: String = str(c.get("kick", ""))
	if atk_id == "kick" and GameState.has_skill("triple"):
		kick_next = "kick_b"
	if peek("kick") and kick_next != "":
		consume("kick")
		start_attack(kick_next)
		if kick_next == "kick_triple":
			_special_flash()

## Something in both arms that must not break: a weapon with "carry" and "gentle": {"speed": 0.85, "run": false, "kick": 0.6}. ACTION
## sets it down, PUNCH is a shove with the hip, KICK a weak kick, GUARD turns his back to them so that he gets the blow and not the
## thing; no jump. It falls when he falls. Who gave it to him listens to room.nico_hit and counts the cracks.
func gentle() -> Dictionary:
	return Content.weapon(held).get("gentle", {}) if held != "" else {}

func _turn_back() -> void:
	var near: Actor = null
	for a in room.actors:
		if a is Enemy and a.team == TEAM_ENEMY and not a.dead and (near == null or a.position.distance_to(position) < near.position.distance_to(position)):
			near = a
	if near != null and absf(near.position.x - position.x) > 2.0 and state != "guard":
		facing = -1 if near.position.x > position.x else 1
	if state != "guard":
		set_state("guard")
	vel *= 0.3

func _guard_control() -> void:
	if guard_stun > 0:
		return
	if not gentle().is_empty():
		if not held_action("guard"):
			set_state("idle")
		return
	if perfect_counter_t > 0 and GameState.has_skill("counter") and consume("punch"):
		perfect_counter_t = 0
		start_attack("guard_counter")
		_special_flash()
		return
	if perfect_counter_t > 0 and GameState.has_skill("reversal") and consume("kick"):
		perfect_counter_t = 0
		reversal_flip = false
		start_attack("reversal_throw")
		_special_flash()
		return
	if not held_action("guard"):
		set_state("idle")
		return
	if consume("jump") and GameState.has_skill("hurricane"):
		start_attack("hurricane_kick"); _special_flash(); return
	if consume("kick") and GameState.has_skill("rising"):
		start_attack("rising_kick"); _special_flash(); return
	if consume("punch") and GameState.has_skill("sweep"):
		start_attack("spin_sweep"); _special_flash(); return
	if consume("interact") and held != "":
		drop_weapon()
	if absf(move_input.x) > 0.6:
		var nf := 1 if move_input.x > 0 else -1
		if nf != facing and guard_t > 6:
			facing = nf

func _special_flash() -> void:
	flash = 0.7
	flash_color = SPECIAL_COLOR

# ---------------------------------------------------------------- context actions
func _interact() -> void:
	var here: Dictionary = room.offer_for(self)
	if not here.is_empty():
		here.act.call()
		return
	if carried_actor:
		throw_carried()
		return
	if not gentle().is_empty():
		drop_weapon()
		Audio.sfx("land", -8.0)
		return
	if is_carrying_heavy():
		throw_held()
		return
	var ctx: Dictionary = room.find_context(self)
	match ctx.get("type", ""):
		"npc":
			room.talk_to(ctx.node)
			return
		"door":
			room.try_door(ctx.door)
			return
		"pickup":
			_pick_up(ctx.node)
			return
		"prop":
			_lift_prop(ctx.node)
			return
		"enemy":
			_grab_enemy(ctx.node)
			return
		"light":
			# takes a moment with your back half-turned: switching a light on is a small risk
			room.relight(ctx.node)
			set_state("pickup")
			vel = Vector2.ZERO
			return
	if held != "":
		throw_held()

func _pick_up(p: Node) -> void:
	if not is_instance_valid(p):
		return
	if held != "":
		drop_weapon()
	equip_weapon(p.weapon_id, p.durability)
	p.collect()
	if not GameState.has_skill("retrieve"):
		set_state("pickup")
		vel = Vector2.ZERO

func _lift_prop(p: Node) -> void:
	if not is_instance_valid(p) or not p.liftable:
		return
	if held != "":
		drop_weapon()
	var wid: String = p.lift_weapon
	p.lifted()
	equip_weapon(wid, 1)
	if not GameState.has_skill("retrieve"):
		set_state("pickup")
		vel = Vector2.ZERO

func _grab_enemy(e: Actor) -> void:
	if not is_instance_valid(e) or e.dead:
		return
	if held != "":
		drop_weapon()
	carried_actor = e
	carry_t = 0
	e.carrier = self
	e.lying = false
	e.set_state("carried")
	Audio.sfx("grab")
	set_state("pickup")
	vel = Vector2.ZERO

func throw_carried(mult: float = 1.0) -> void:
	var e := carried_actor
	if e == null:
		return
	release_carried()
	e.thrower = self
	e.atk_hit.clear()
	e.set_state("thrown")
	e.facing = -facing
	e.vel = Vector2(facing * 300.0 * mult * float(boost.get("far", 1.0)), 0)
	e.vz = 170.0
	e.z = maxf(e.z, 20.0)
	e.lying = false
	Audio.sfx("throw")
	set_state("throw")
	room.tutor_event("throw")

func throw_held() -> void:
	if held == "":
		return
	var id := held
	var dur := held_dur
	held = ""
	weapon_spr.visible = false
	var from := Vector2(position.x + facing * 10, position.y)
	var hz := z + (40.0 if Content.weapon(id).get("carry", false) else 28.0)
	var flying: Projectile = room.spawn_projectile(self, id, from, hz, facing, dur)
	if boost.has("far"):
		flying.vx *= float(boost.far)
		flying.pierce = true
	Audio.sfx("throw")
	set_state("throw")
	room.tutor_event("throw")

func spawn_projectile() -> void:
	pass

# ---------------------------------------------------------------- combat math
func calc_raw(d: Dictionary) -> float:
	var atk_s := float(GameState.stat("atk"))
	var tec := float(GameState.stat("tec"))
	var p := float(d.get("power", 5))
	if atk_id.begins_with("swing") and held != "":
		var w: Dictionary = Content.weapon(held)
		var fam: String = w.get("family", "")
		var up := GameState.weapon_upgrade_for_family(fam)
		var m := GameState.mastery_level(fam)
		return (float(w.get("power", 0)) + float(up.power) + p) * (1.0 + atk_s * 0.04 + tec * 0.03) * (1.0 + 0.06 * m)
	if held != "" and is_carrying_heavy():
		p *= float(gentle().get("kick", 1.0))
	if d.get("stat", "atk") == "tec":
		return p * (1.0 + atk_s * 0.03 + tec * 0.05)
	return p * (1.0 + atk_s * 0.06)

func projectile_raw(id: String) -> float:
	var w: Dictionary = Content.weapon(id)
	var fam: String = w.get("family", "")
	var up := GameState.weapon_upgrade_for_family(fam)
	var m := GameState.mastery_level(fam)
	var atk_s := float(GameState.stat("atk"))
	var tec := float(GameState.stat("tec"))
	return (float(w.get("throw_power", 8)) + float(up.power)) * (1.0 + atk_s * 0.04 + tec * 0.04) * (1.0 + 0.05 * m)

func dizzy_mult() -> float:
	return 1.0 + float(GameState.stat("tec")) * 0.03

func incoming_mult() -> float:
	return Settings.incoming_damage_mult() * float(boost.get("hurt", 1.0))

func blow_at(target: Actor, d: Dictionary, raw: float) -> float:
	return float(boost.blow.call(target, d, raw)) if boost.has("blow") else raw

func stays_up() -> bool:
	return boost.has("firm") and hp > 0 and not is_airborne() and boost.firm.call()

func perfect_window() -> int:
	var w := 8 + mini(GameState.stat("tec") / 4, 6)
	if Settings.difficulty == "relaxed":
		w += 4
	return w

func _recovery_ticks() -> int:
	var r := int(atk.get("recovery", 8))
	var cut := mini(GameState.stat("agi") / 6, 4)
	return maxi(4, r - cut)

## Techniques report their use so a "new technique" reminder can retire once the move has been done.
func start_attack(id: String, def_override: Dictionary = {}) -> bool:
	var ok := super.start_attack(id, def_override)
	if ok and room and Tutor.SKILL_ATTACKS.has(id):
		room.tutor_event("skill:" + str(Tutor.SKILL_ATTACKS[id]))
		Playtest.once("first_technique")
	return ok

func on_blocked(_attacker: Actor) -> void:
	room.tutor_event("block")
	Playtest.once("first_block")

func on_hit_landed(target: Node, res: String) -> void:
	if res == "miss":
		return
	if target is Actor:
		Playtest.once("first_hit")
		room.trick.emit(atk_id, target, res, target.dead or target.state in ["knockdown", "thrown"])
	if atk_id in ["punch_c", "kick_c"] and target is Actor:
		room.tutor_event("combo3")
	if atk_id == "reversal_throw" and target is Actor and res == "hit":
		_reverse_toss(target)
	if atk_id.begins_with("swing") and held != "":
		var fam: String = Content.weapon(held).get("family", "")
		if GameState.add_mastery(fam, 1):
			room.float_text(position + Vector2(0, -height - 14), "%s mastery %d!" % [Content.weapon_families[fam].name, GameState.mastery_level(fam)], Color(1, 0.85, 0.3))
		use_weapon_durability()

## Reversal Throw: the caught foe goes over Nico's shoulder. Foes that can be thrown fly as a thrown body (hitting
## their friends and landing hard); the rest are knocked back the other way.
func _reverse_toss(t: Actor) -> void:
	reversal_flip = true
	if t.liftable and t.hp > 0 and not t.dead:
		t.thrower = self
		t.atk_hit.clear()
		t.set_state("thrown")
		t.facing = facing
		t.vel = Vector2(-facing * 250.0, 0)
		t.vz = 230.0
		t.z = maxf(t.z, 16.0)
		t.lying = false
	else:
		t.vel.x = -facing * absf(t.vel.x)
		t.vz = maxf(t.vz, 220.0)

func on_attack_end() -> void:
	if reversal_flip:
		reversal_flip = false
		facing = -facing

func on_perfect_guard(attacker: Actor) -> void:
	super.on_perfect_guard(attacker)
	perfect_counter_t = 26
	room.trick.emit("perfect", attacker, "perfect", false)
	room.tutor_event("perfect")
	room.float_text(position + Vector2(0, -height - 10), "PERFECT!", Color(0.4, 1.0, 1.0))

## While a scene has taken the controls from him nobody can hurt him: a bottle still in the air, a blow already on its way.
func is_hittable() -> bool:
	return super.is_hittable() and not (room != null and room.cutscene)

func receive_hit(attacker: Actor, d: Dictionary, raw: float, dir: int) -> String:
	if state == "guard" and not gentle().is_empty() and is_hittable() and not in_invuln_window():
		last_attacker = attacker
		var got := apply_damage(maxi(1, int(max_hp * 0.04)), attacker)
		damaged.emit(self, got)
		flash = 0.8
		flash_color = Color(1, 0.6, 0.4)
		Audio.sfx("block")
		room.spawn_fx("hit_spark", hit_point(), 0.0)
		room.do_hitstop(2)
		vel.x = dir * 50.0
		invuln = maxi(invuln, 10)
		if hp > 0:
			room.nico_hit.emit(attacker, "back", false, d)
			return "block"
	var res := super.receive_hit(attacker, d, raw, dir)
	if res != "miss" and room:
		room.nico_hit.emit(attacker, res, dead or state in ["knockdown", "thrown"], d)
	return res

func apply_damage(dmg: int, attacker: Actor) -> int:
	var d := super.apply_damage(dmg, attacker)
	GameState.hp = hp
	GameState.stats_changed.emit()
	if room and d > 0:
		room.on_player_damaged(d)
	return d

func on_defeated() -> void:
	var idx := GameState.bag.find("smelling_salts")
	if idx >= 0:
		GameState.remove_from_bag(idx)
		dead = false
		lying = false
		hp = int(max_hp / 2)
		GameState.hp = hp
		GameState.stats_changed.emit()
		set_state("getup")
		invuln = 90
		room.float_text(position + Vector2(0, -60), "Smelling salts!", Color(0.5, 1, 0.5))
		Audio.sfx("heal")
		return
	super.on_defeated()
	if room:
		room.on_player_defeated()

## One word for the touch ACTION button: what pressing it will do right now ("" = nothing special).
func context_short() -> String:
	if room == null or not control_enabled or dead or not calm.get("act", true):      # in a scene that has ACTION for itself nobody is spoken to
		return ""
	var here: Dictionary = room.offer_for(self)
	if not here.is_empty():
		return str(here.word)
	if not gentle().is_empty():
		return "SET DOWN"
	if carried_actor or is_carrying_heavy():
		return "THROW"
	var ctx: Dictionary = room.find_context(self)
	match ctx.get("type", ""):
		"npc":
			return "TALK" if not ctx.node is Prop else ("BUS" if ctx.node.type == "bus_stop" else "LOOK")
		"door":
			return "ENTER"
		"pickup":
			return "PICK UP"
		"prop":
			return "LIFT"
		"enemy":
			return "GRAB"
		"light":
			return "LIGHT"
	if held != "":
		return "THROW"
	return ""

## A pose a scene has left him in while he can move about gives way to whatever he does: a punch looks like a punch.
func _anim_for_state() -> Array:
	if scripted_anim == "" or not control_enabled or state in ["idle", "walk", "run"]:
		return super._anim_for_state()
	var pose := scripted_anim
	scripted_anim = ""
	var pair := super._anim_for_state()
	scripted_anim = pose
	return pair

func current_context_text() -> String:
	if room == null or not control_enabled or not calm.get("act", true):
		return ""
	var here: Dictionary = room.offer_for(self)
	if not here.is_empty():
		return "%s %s" % [InputPrompts.tag("interact"), here.label]
	if carried_actor:
		return "%s Throw" % InputPrompts.tag("interact")
	if not gentle().is_empty():
		return "%s Set it down" % InputPrompts.tag("interact")
	if is_carrying_heavy():
		return "%s Throw" % InputPrompts.tag("interact")
	var ctx: Dictionary = room.find_context(self)
	match ctx.get("type", ""):
		"npc":
			return "%s %s" % [InputPrompts.tag("interact"), ctx.get("label", "Talk")]
		"door":
			return "%s %s" % [InputPrompts.tag("interact"), ctx.get("label", "Enter")]
		"pickup":
			return "%s Pick up %s" % [InputPrompts.tag("interact"), ctx.get("label", "")]
		"prop":
			return "%s Lift %s" % [InputPrompts.tag("interact"), ctx.get("label", "")]
		"enemy":
			return "%s Grab" % InputPrompts.tag("interact")
		"light":
			return "%s %s" % [InputPrompts.tag("interact"), ctx.get("label", "Switch on")]
	return ""

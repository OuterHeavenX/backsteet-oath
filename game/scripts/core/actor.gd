class_name Actor
extends Node2D
## Base fighter for the belt-scroller simulation.
## position = GROUND position (x, depth y). Jump height is `z`, applied only to the visual node,
## so sorting, shadows, lane checks and room bounds always use the ground plane.

signal defeated(actor: Actor)
signal damaged(actor: Actor, amount: int)

enum { TEAM_PLAYER, TEAM_ENEMY, TEAM_NEUTRAL }

const GRAVITY := 900.0
const DT := 1.0 / 60.0
## Actor shader: room light tint, rim light from the nearest light (edge-detected from alpha), hit flash.
const FLASH_SHADER := """shader_type canvas_item;
uniform vec4 flash_color : source_color = vec4(1.0);
uniform float flash_amount = 0.0;
uniform vec3 light_tint = vec3(1.0);
uniform vec4 rim_color : source_color = vec4(1.0, 0.8, 0.6, 1.0);
uniform vec2 rim_dir = vec2(-1.0, -0.3);
uniform float rim_strength = 0.0;
void fragment() {
	vec4 c = COLOR;
	float a2 = texture(TEXTURE, UV + rim_dir * TEXTURE_PIXEL_SIZE * 3.0).a;
	float rim = c.a * (1.0 - a2) * rim_strength;
	vec3 col = c.rgb * light_tint + rim_color.rgb * rim;
	COLOR = vec4(mix(col, flash_color.rgb, flash_amount), c.a);
}
"""
const SHADOW_SHADER := """shader_type canvas_item;
uniform float alpha = 0.25;
void fragment() {
	COLOR = vec4(0.04, 0.02, 0.08, COLOR.a * alpha);
}
"""
static var _shadow_shader: Shader
static var _shader: Shader

var room: Node                      # Room (untyped to avoid a class cycle)
var char_id := ""
var display_name := ""
var team := TEAM_ENEMY
var max_hp := 40
var hp := 40
var defense := 0.0
var height := 46.0
var half_w := 9.0
var depth_r := 4.0
var walk_speed := 80.0
var run_speed := 160.0
var depth_mult := 0.62
var liftable := true
var is_boss := false
var dizzy_threshold := 60.0
var combo_limit := 5                # hits within a short window before a forced knockdown (anti stun-lock)
var getup_invuln := 24
var lie_time := 44
var kb_scale := 1.0
var armor_light := false            # heavies: light hits do not stagger while attacking

var z := 0.0
var vz := 0.0
var vel := Vector2.ZERO
var facing := 1

var state := "idle"
var state_t := 0
var atk_id := ""
var atk: Dictionary = {}
var atk_t := 0
var atk_hit: Dictionary = {}
var atk_targets := 0
var air_attack_used := false
var hitstun := 0
var invuln := 0
var guard_t := 0
var guard_stun := 0
var dizzy_meter := 0.0
var combo_hits := 0
var spent_hits := 0            # blows after the last one: beaten in mid-air, he goes up a little less each time, then he falls
var combo_timer := 0
var lying := false
var overhead := 0.0                 # how high something in the hands stands over the head: words in a bubble stay above it
var heavy := false                  # nobody pushes it aside, they go round it (a trolley, Act IV)
var passes := false                 # he has a way of his own and squeezes past Nico: whoever only stands in it does not stop him (Room._separate_bodies)
var dead := false
var held := ""
var held_dur := 0
var held_max := 0
var carried_actor: Actor = null
var carrier: Actor = null
var carry_t := 0
var thrower: Actor = null
var frozen := false
var scripted_anim := ""             # a pose or movement a scene asks for (Room.act); wins over everything else
var led := Vector2.ZERO            # a scene's stroll: exactly this velocity, whatever their own legs would do (Room.walk_to)
var stepping := false               # a couple moves them the last bit of the way (Couple): they walk it
var rest_pose := ""                 # what somebody does who only waits, e.g. "sit" for a guest on a stool ("" = stand)
var hurt_low := false
var projectile_spawned := false
var telegraph_t := 0
var last_attacker: Actor = null
var bounced := false
var min_hp := 0                     # sparring partners never drop below this (1 = cannot be knocked out)

var visual: Node2D
var body: Sprite2D
var weapon_spr: Sprite2D
var shadow: Sprite2D
var sheet: Dictionary
var anim := "idle"
var anim_frame := 0
var anim_t := 0
var flash := 0.0
var flash_color := Color.WHITE
var mat: ShaderMaterial
var fx_marker: Node2D
var cast: Sprite2D          # directional cast shadow (outdoor rooms)
var refl: Sprite2D          # wet-ground reflection
var cur_frame := 0          # global atlas frame
var loop_t := 0.0           # frames elapsed in time-driven loops
var cycle := 0.0            # cycles elapsed in stride-driven loops
var breath_t := 0.0         # seconds spent holding a single relaxed frame
var rest_t := 99            # ticks since this body last moved
var last_pos := Vector2.ZERO
var land_t := 0
var hurt_kind := "hurt_high"
var vis_facing := 1
var light_tint := Color(1, 1, 1)
var ring: CombatMarks.Ring          # ground ring (readability guide), created on first use
var keyline: CombatMarks.Keyline    # silhouette outline behind the body
var tell: CombatMarks.Tell          # badge above the head during a telegraphed wind-up
var zone: CombatMarks.Zone          # ground area of a surrounding attack
var tell_kind := "heavy"

func setup_visual(id: String) -> void:
	char_id = id
	sheet = SpriteLib.character(id)
	shadow = Sprite2D.new()
	shadow.texture = _shadow_tex()
	shadow.modulate = Color(1, 1, 1, 0.9)
	shadow.z_index = -10
	_shadow_base = _shadow_scale
	shadow.scale = Vector2.ONE * _shadow_base
	add_child(shadow)
	if _shadow_shader == null:
		_shadow_shader = Shader.new()
		_shadow_shader.code = SHADOW_SHADER
	cast = Sprite2D.new()
	cast.centered = false
	cast.region_enabled = true
	cast.z_index = -11
	cast.visible = false
	var cm := ShaderMaterial.new()
	cm.shader = _shadow_shader
	cast.material = cm
	add_child(cast)
	refl = Sprite2D.new()
	refl.centered = false
	refl.region_enabled = true
	refl.z_index = -12
	refl.visible = false
	add_child(refl)
	visual = Node2D.new()
	add_child(visual)
	body = Sprite2D.new()
	body.centered = false
	body.region_enabled = true
	visual.add_child(body)
	weapon_spr = Sprite2D.new()
	weapon_spr.centered = false
	weapon_spr.visible = false
	visual.add_child(weapon_spr)
	if _shader == null:
		_shader = Shader.new()
		_shader.code = FLASH_SHADER
	mat = ShaderMaterial.new()
	mat.shader = _shader
	body.material = mat
	weapon_spr.material = mat
	fx_marker = Node2D.new()
	fx_marker.position = Vector2(0, -height - 8)
	visual.add_child(fx_marker)
	apply_sheet(sheet)
	last_pos = position

## Swaps the character art (used for boss phase changes) without touching gameplay state.
func apply_sheet(s: Dictionary) -> void:
	sheet = s
	body.texture = s.texture
	cast.texture = s.texture
	refl.texture = s.texture
	var sc := float(s.get("scale", 1.0))
	body.scale = Vector2(sc, sc)
	refl.scale = Vector2(sc, -sc)
	_set_frame(cur_frame)

func _set_frame(f: int) -> void:
	var rects: Array = sheet.get("rects", [])
	if rects.is_empty():
		return
	cur_frame = clampi(f, 0, rects.size() - 1)
	var r: Rect2 = rects[cur_frame]
	var o: Vector2 = sheet.offs[cur_frame]
	body.region_rect = r
	body.offset = o
	cast.region_rect = r
	cast.offset = o
	refl.region_rect = r
	refl.offset = o
	_seat_hat()

# ---------------------------------------------------------------- hats
var hat := ""                          # the one on this head ("" = none)
var _hats: Array[Sprite2D] = []        # on the body, in the shadow on the ground and in the wet street
var _hat_sides: Array = []             # its pictures for a head that looks right and one that looks left, if there is something to read on it
var hat_size := 1.0                    # a dog's head is smaller

## Puts on a hat (assets/sprites/hats, drawn by tools/art2/chars/hats.py); "" takes it off. Whoever has a sheet `<id>_hat`, with
## the hair pressed flat, changes into it. A hat follows the head by itself, whatever the body does.
func wear_hat(id: String, size: float = 1.0) -> void:
	hat_size = size
	var h := SpriteLib.hat(id) if id != "" else {}
	var now := id if not h.is_empty() else ""
	if now == hat:
		return
	var flat := char_id + "_hat"
	if SpriteLib.has_sheet(flat) and (now == "") != (hat == ""):
		apply_sheet(SpriteLib.character(flat if now != "" else char_id))
		if GameState.worn(char_id) == "":        # his own hat comes off for every scene: then both sheets stay at hand, to unpack one takes longer than a frame
			SpriteLib.forget_character(char_id if now != "" else flat)
	hat = now
	for s in _hats:
		s.queue_free()
	_hats.clear()
	_hat_sides = []
	if hat == "":
		return
	if h.left != null:
		_hat_sides = [h.texture, h.left]
	for under in [body, cast, refl]:
		var s := Sprite2D.new()
		s.texture = h.texture
		s.centered = false
		s.offset = h.at
		s.use_parent_material = under != refl
		under.add_child(s)
		_hats.append(s)
	_seat_hat()

## The hat comes off and flies away, `dir` to the right (1) or to the left (-1). Null when there is none.
func lose_hat(dir: int = 0, stay: int = 600) -> LooseHat:
	if hat == "" or room == null:
		return null
	var id := hat
	wear_hat("")
	var side := dir if dir != 0 else -facing
	return LooseHat.fly(room, id, position, z + height * 0.95, Vector2(side * randf_range(60.0, 110.0), randf_range(-14.0, 14.0)), randf_range(150.0, 210.0), stay)

## A picture of this person as they are at this moment, hat and all: a sprite whose place is measured from their feet.
func still() -> Sprite2D:
	var s: Sprite2D = body.duplicate(0)
	return s

func _seat_hat() -> void:
	if _hats.is_empty() or cur_frame >= sheet.head.size():
		return
	var at: Vector2 = sheet.head[cur_frame] / float(sheet.get("scale", 1.0))
	for s in _hats:
		s.position = at
		s.rotation = sheet.tilt[cur_frame]
		s.scale = Vector2(hat_size, hat_size)

var _shadow_base := 1.0
var lean := 0.0             # a scene tips them over on their feet (radians, + = to the right): a dip, a head on a shoulder
var spin := 0.0             # ... or turns them on the spot (radians, a full twirl = TAU)
var shadow_w := 1.0         # extra width of the contact shadow (two people in one picture)
var no_shadow := false     # stands on something painted that has its own shadow in the picture

## Room lighting: lightmap tint at the feet, rim light from the nearest glow, cast shadow and reflection.
func _update_lighting() -> void:
	if room == null or not room.has_method("light_at"):
		return
	var lt: Color = room.light_at(position)
	light_tint = lt
	mat.set_shader_parameter("light_tint", Vector3(lt.r, lt.g, lt.b))
	var rim: Dictionary = room.rim_at(position + Vector2(0, -height * 0.6 - z))
	var d: Vector2 = rim.dir
	mat.set_shader_parameter("rim_color", rim.color)
	mat.set_shader_parameter("rim_dir", Vector2(-d.x * float(vis_facing), -d.y).normalized())
	mat.set_shader_parameter("rim_strength", float(rim.strength) if Settings.effects_full() else float(rim.strength) * 0.6)
	var sc := float(sheet.get("scale", 1.0))
	var cs: Dictionary = room.cast_shadow
	var show_cast: bool = not cs.is_empty() and state != "removed" and Settings.effects_full()
	cast.visible = show_cast
	if show_cast:
		var cd: Vector2 = cs.dir
		cast.transform = Transform2D(Vector2(sc * float(vis_facing), 0.0), Vector2(-cd.x * sc, cd.y * sc), Vector2(0, 0))
		(cast.material as ShaderMaterial).set_shader_parameter("alpha", float(cs.alpha) * clampf(1.0 - z / 80.0, 0.0, 1.0))
	var ra: float = room.reflect_at(position)
	refl.visible = ra > 0.0 and state != "removed"
	if refl.visible:
		refl.scale = Vector2(sc * float(vis_facing), -sc)
		refl.position = Vector2(0, z)
		refl.modulate = Color(lt.r * 0.8, lt.g * 0.85, lt.b * 0.95, ra)

static var _shadow_cache: Texture2D
static var _shadow_scale := 1.0
static func _shadow_tex() -> Texture2D:
	if _shadow_cache:
		return _shadow_cache
	var t := SpriteLib.tex("res://assets/fx2/shadow_soft.png")
	if t:
		_shadow_scale = 30.0 / float(t.get_width())
		_shadow_cache = t
		return t
	t = SpriteLib.tex("res://assets/fx/shadow.png")
	if t == null:
		var img := Image.create(24, 8, false, Image.FORMAT_RGBA8)
		for y in 8:
			for x in 24:
				var dx := (x - 11.5) / 12.0
				var dy := (y - 3.5) / 4.0
				var d := dx * dx + dy * dy
				img.set_pixel(x, y, Color(0, 0, 0, clampf(0.45 * (1.0 - d) * 1.6, 0.0, 0.42)))
		t = ImageTexture.create_from_image(img)
	_shadow_cache = t
	return t

# ---------------------------------------------------------------- main tick (called by Room)
func tick() -> void:
	if dead and state == "removed":
		return
	if frozen:
		_update_visual()
		return
	state_t += 1
	if invuln > 0: invuln -= 1
	if combo_timer > 0:
		combo_timer -= 1
		if combo_timer == 0:
			combo_hits = 0
	if dizzy_meter > 0.0 and state != "dizzy":
		dizzy_meter = maxf(0.0, dizzy_meter - 0.35)
	if telegraph_t > 0: telegraph_t -= 1
	think()
	if led != Vector2.ZERO:
		vel = led
	_state_update()
	_physics_step()
	_update_visual()

## Overridden by Player (input) and Enemy (AI).
func think() -> void:
	pass

func set_state(s: String) -> void:
	if state == s:
		return
	_exit_state(state)
	state = s
	state_t = 0
	anim_t = 0
	anim_frame = 0

func _exit_state(old: String) -> void:
	if old == "guard":
		guard_t = 0
	if old == "attack":
		projectile_spawned = false

func can_act() -> bool:
	return not dead and not frozen and state in ["idle", "walk", "run", "carry"]

func is_airborne() -> bool:
	return z > 0.5 or vz > 0.0

func is_hittable() -> bool:
	return not dead and invuln <= 0 and not lying and state not in ["carried", "removed", "getup"] and (hp > 0 or spent_hits < 3)

func cur_height() -> float:
	if lying or state in ["knockdown", "thrown", "carried"]:
		return 14.0
	if state == "dizzy" or (state == "hurt" and hurt_low):
		return height * 0.85
	return height

# ---------------------------------------------------------------- state machine
func _state_update() -> void:
	match state:
		"idle", "walk", "run":
			_locomotion_state()
		"jump":
			_jump_state()
		"attack":
			_attack_state()
		"guard":
			_guard_state()
		"hurt":
			_hurt_state()
		"knockdown":
			_knockdown_state()
		"getup":
			_getup_state()
		"dizzy":
			_dizzy_state()
		"pickup":
			vel = vel.move_toward(Vector2.ZERO, 900 * DT)
			if state_t >= 10:
				set_state("carry" if is_carrying_heavy() else "idle")
		"carry":
			_carry_state()
		"throw":
			vel = vel.move_toward(Vector2.ZERO, 900 * DT)
			if state_t >= 14:
				set_state("idle")
		"carried":
			_carried_state()
		"thrown":
			_thrown_state()
		"dead":
			_dead_state()
		"cutscene", "victory", "talk", "cower":
			vel = vel.move_toward(Vector2.ZERO, 900 * DT)

func _locomotion_state() -> void:
	# subclasses set vel in think(); decide walk/run/idle anim
	if vel.length() < 4.0:
		if state != "idle":
			set_state("idle")
	elif state == "idle":
		set_state("walk")

func _jump_state() -> void:
	if not is_airborne() and state_t > 2:
		_on_land()
		set_state("idle")

func _on_land() -> void:
	z = 0.0
	vz = 0.0
	air_attack_used = false
	land_t = 8
	if room:
		room.spawn_fx("land_dust", Vector2(position.x, position.y + 1), 0.0)
		Audio.sfx("land", -8.0)

func _attack_state() -> void:
	atk_t += 1
	var s: int = int(atk.get("startup", 4))
	var a: int = int(atk.get("active", 3))
	var r: int = _recovery_ticks()
	var air: bool = atk.get("air", false)
	if atk_t <= s:
		if not air:
			vel = vel.move_toward(Vector2.ZERO, 1200 * DT)
	elif atk_t <= s + a:
		if atk.has("move"):
			vel.x = facing * float(atk.move) * (1.0 - float(atk_t - s) / float(a + 4))
			vel.y = 0.0
		if atk.get("projectile", false):
			if not projectile_spawned:
				projectile_spawned = true
				spawn_projectile()
		else:
			_check_hits()
		if atk_t == s + 1:
			CombatFX.arc(room, self)
		if atk_t == s + 1 and atk_targets == 0 and not atk.get("projectile", false):
			Audio.sfx(atk.get("whiff", "whiff"), -6.0, 0.1)
	else:
		if not air:
			vel = vel.move_toward(Vector2.ZERO, 900 * DT)
	if air:
		if not is_airborne() and atk_t > 2:
			_on_land()
			atk_t = maxi(atk_t, s + a)
			if atk_t >= s + a + r or atk_id in ["jump_kick", "jump_punch", "e_jump_kick", "jett_flip"]:
				on_attack_end()
				set_state("idle")
			return
		return
	if atk_t >= s + a + r:
		on_attack_end()
		set_state("carry" if is_carrying_heavy() else "idle")

func _recovery_ticks() -> int:
	return int(atk.get("recovery", 8))

func on_attack_end() -> void:
	pass

func _guard_state() -> void:
	guard_t += 1
	vel = vel.move_toward(Vector2.ZERO, 900 * DT)
	if guard_stun > 0:
		guard_stun -= 1

func _hurt_state() -> void:
	vel = vel.move_toward(Vector2.ZERO, 500 * DT)
	if state_t >= hitstun:
		if dizzy_meter >= dizzy_threshold and not is_boss:
			start_dizzy()
		else:
			set_state("idle")

func _knockdown_state() -> void:
	if is_airborne():
		lying = false
		return
	if not lying:
		if not bounced and absf(vz) > 0.0 and state_t > 2:
			pass
		z = 0.0
		lying = true
		state_t = 0
		vel.x *= 0.35
		Audio.sfx("fall", -2.0)
		if room:
			room.spawn_fx("dust", position + Vector2(0, 1), 0.0)
			room.impulse(Vector2(0, 1), 0.8)
		if held != "" and not is_boss:
			drop_weapon(true)   # bosses keep their signature weapons
	vel = vel.move_toward(Vector2.ZERO, 600 * DT)
	if hp <= 0:
		_begin_death()
		return
	if state_t >= lie_time:
		lying = false
		set_state("getup")

func _getup_state() -> void:
	vel = Vector2.ZERO
	if state_t >= 18:
		invuln = getup_invuln
		set_state("idle")

func start_dizzy() -> void:
	dizzy_meter = 0.0
	set_state("dizzy")
	if room:
		room.spawn_fx("stars", Vector2(0, -height - 4), 0.0, self, 100)

func _dizzy_state() -> void:
	vel = vel.move_toward(Vector2.ZERO, 600 * DT)
	if state_t >= 100:
		set_state("idle")

func _carry_state() -> void:
	# carrying an enemy overhead or a heavy object; movement handled by subclass think()
	if carried_actor and (not is_instance_valid(carried_actor) or carried_actor.carrier != self):
		carried_actor = null
	if carried_actor == null and not is_carrying_heavy():
		set_state("idle")
		return
	if carried_actor:
		carry_t += 1
		if carry_t > 210:
			# the carried enemy wriggles free
			var c := carried_actor
			release_carried()
			c.position = position + Vector2(-facing * 18, 0)
			c.z = 0.0
			c.set_state("idle")

func _carried_state() -> void:
	if carrier == null or not is_instance_valid(carrier) or carrier.carried_actor != self:
		carrier = null
		set_state("knockdown")
		vz = 60.0
		return
	var hp_pt := carrier.hand_point(true)
	position = Vector2(carrier.position.x + hp_pt.x * carrier.facing, carrier.position.y + 1.0)
	z = carrier.z - hp_pt.y - 6.0
	facing = -carrier.facing
	vel = Vector2.ZERO
	vz = 0.0

func _thrown_state() -> void:
	# flying body: hits the thrower's enemies (this actor's friends), then lands hard
	if not is_instance_valid(thrower):
		thrower = null                   # whoever threw is gone already
	if room:
		for t in room.actors:
			if t == self or t == thrower or t.team != team or not t.is_hittable():
				continue
			if atk_hit.has(t.get_instance_id()):
				continue
			if absf(t.position.x - position.x) < 18 and absf(t.position.y - position.y) < 14 and z < t.height:
				atk_hit[t.get_instance_id()] = 1
				var d: Dictionary = Content.attack("thrown_body")
				var raw := 14.0
				if thrower and is_instance_valid(thrower):
					raw = thrower.calc_raw(d)
				var res: String = t.receive_hit(thrower if thrower and is_instance_valid(thrower) else self, d, raw, signf(vel.x))
				if thrower is Player and res != "miss":
					room.trick.emit("thrown_body", t, res, t.dead or t.state == "knockdown")
	if not is_airborne() and state_t > 2:
		var d2: Dictionary = Content.attack("thrown_body")
		var raw2 := 10.0
		if thrower and is_instance_valid(thrower):
			raw2 = thrower.calc_raw(d2) * 0.8
		apply_damage(int(round(raw2 * defense_factor())), thrower)
		if room and is_instance_valid(thrower) and thrower is Player:
			room.trick.emit("thrown_body", self, "hit", true)
		set_state("knockdown")
		lying = false
		vz = 0.0
		z = 0.0
		room.shake(2)

func _dead_state() -> void:
	vel = vel.move_toward(Vector2.ZERO, 600 * DT)
	if state_t == 1:
		on_defeated()
	if state_t > 70 and not has_meta("helped"):      # somebody is on the way to him: he does not fade
		visible = (state_t / 3) % 2 == 0
	if state_t > 100 and team != TEAM_PLAYER:
		state = "removed"
		visible = false
		if room:
			room.remove_actor(self)

func _begin_death() -> void:
	dead = true
	lying = true
	set_state("dead")

func on_defeated() -> void:
	defeated.emit(self)

# ---------------------------------------------------------------- physics
func _physics_step() -> void:
	if state == "carried":
		return
	if is_airborne() or z > 0.0:
		vz -= GRAVITY * DT
		z += vz * DT
		if z <= 0.0:
			z = 0.0
			if vz < 0.0:
				if state == "knockdown" and not bounced and vz < -260.0:
					bounced = true
					vz = -vz * 0.25
					z = 0.1
				else:
					vz = 0.0
	if state != "knockdown" or not is_airborne():
		bounced = bounced if state == "knockdown" else false
	if vel != Vector2.ZERO and room:
		position = room.move_actor(self, vel * DT)

# ---------------------------------------------------------------- attacking
func start_attack(id: String, def_override: Dictionary = {}) -> bool:
	var d: Dictionary = def_override if not def_override.is_empty() else Content.attack(id)
	if d.is_empty():
		return false
	atk_id = id
	atk = d
	atk_t = 0
	atk_hit.clear()
	atk_targets = 0
	projectile_spawned = false
	if d.get("air", false):
		air_attack_used = true
	set_state("attack")
	if d.get("telegraph", false):
		telegraph_t = int(d.get("startup", 10))
		tell_kind = CombatMarks.tell_kind(d)
	if room:
		room.notify_attack(self)
	return true

func attack_phase() -> int:
	var s: int = int(atk.get("startup", 4))
	var a: int = int(atk.get("active", 3))
	if atk_t <= s:
		return 0
	if atk_t <= s + a:
		return 1
	return 2

func in_invuln_window() -> bool:
	if state != "attack" or not atk.has("invuln"):
		return false
	var w: Array = atk.invuln
	return atk_t >= int(w[0]) and atk_t <= int(w[1])

func in_armor_window() -> bool:
	if state != "attack":
		return false
	if atk.has("armor"):
		var w: Array = atk.armor
		return atk_t >= int(w[0]) and atk_t <= int(w[1])
	return armor_light and attack_phase() < 2

func attack_x_range() -> Vector2:
	var xr: Array = atk.get("x", [0, 24])
	if facing >= 0:
		return Vector2(position.x + float(xr[0]), position.x + float(xr[1]))
	return Vector2(position.x - float(xr[1]), position.x - float(xr[0]))

func overlaps_target(t: Node2D, d: Dictionary) -> bool:
	var xr := attack_x_range()
	var thw: float = t.get("half_w") if t.get("half_w") != null else 10.0
	if t.position.x + thw < xr.x or t.position.x - thw > xr.y:
		return false
	var dr: float = t.get("depth_r") if t.get("depth_r") != null else 4.0
	if absf(t.position.y - position.y) > float(d.get("depth", 8)) + dr:
		return false
	var zr: Array = d.get("z", [0, 40])
	var a0: float = z + float(zr[0])
	var a1: float = z + float(zr[1])
	var tz: float = t.get("z") if t.get("z") != null else 0.0
	var th: float = t.cur_height() if t.has_method("cur_height") else 24.0
	return a1 >= tz and a0 <= tz + th

func _check_hits() -> void:
	if room == null:
		return
	var hits_max: int = int(atk.get("hits", 1))
	var interval: int = int(atk.get("interval", 0))
	var multi: bool = atk.get("multi", false)
	var cands: Array = room.hittables_for(self)
	cands.sort_custom(func(a, b): return absf(a.position.x - position.x) < absf(b.position.x - position.x))
	for t in cands:
		var key: int = t.get_instance_id()
		if atk_hit.has(key):
			var rec: Dictionary = atk_hit[key]
			if hits_max <= 1 or int(rec.n) >= hits_max or atk_t - int(rec.t) < interval:
				continue
		elif not multi and atk_hit.size() > 0:
			continue
		if not overlaps_target(t, atk):
			continue
		var res: String = t.receive_hit(self, atk, calc_raw(atk), facing)
		if res == "miss":
			continue
		var n := 1
		if atk_hit.has(key):
			n = int(atk_hit[key].n) + 1
		atk_hit[key] = {"t": atk_t, "n": n}
		atk_targets += 1
		on_hit_landed(t, res)

## Raw damage before the target's defense. Overridden by Player/Enemy.
func calc_raw(d: Dictionary) -> float:
	return float(d.get("power", 5))

func on_hit_landed(_target: Node, _res: String) -> void:
	pass

func defense_factor() -> float:
	return 60.0 / (60.0 + defense * 2.5)

func spawn_projectile() -> void:
	pass

# ---------------------------------------------------------------- receiving hits
## Returns "hit", "block", "perfect", "armor" or "miss".
func receive_hit(attacker: Actor, d: Dictionary, raw: float, dir: int) -> String:
	if not is_hittable() or in_invuln_window():
		return "miss"
	if attacker != null:
		raw = attacker.blow_at(self, d, raw)
	last_attacker = attacker
	var from_front := signf(attacker.position.x - position.x) == float(facing) or absf(attacker.position.x - position.x) < 2.0
	var unblockable: bool = d.get("unblockable", false)
	if state == "guard" and from_front and not unblockable and not (d.get("low", false) and team == TEAM_ENEMY and not is_boss):
		if guard_t <= perfect_window():
			on_perfect_guard(attacker)
			return "perfect"
		if d.get("guard_break", false):
			guard_t = 0
			Audio.sfx("guard_break")
			room.spawn_fx("block_spark", hit_point(), 0.0)
			if team == TEAM_ENEMY and attacker and attacker.team == TEAM_PLAYER:
				room.tutor_event("guard_broken")
			take_damage_and_react(attacker, d, raw * 0.5, dir, true)
			return "hit"
		guard_stun = 10
		vel.x = dir * float(d.get("kb", 60)) * 0.6 * kb_scale
		Audio.sfx("block")
		room.spawn_fx("block_spark", hit_point(), 0.0)
		room.do_hitstop(2)
		on_blocked(attacker)
		return "block"
	if in_armor_window() and not d.get("knockdown", false) and not d.get("guard_break", false):
		var dmg_a := apply_damage(int(round(raw * defense_factor())), attacker)
		flash = 0.8
		flash_color = Color(1, 0.6, 0.4)
		Audio.sfx(d.get("sfx", "punch_light"), -2.0)
		room.spawn_fx("hit_spark", hit_point(), 0.0)
		room.do_hitstop(2)
		damaged.emit(self, dmg_a)
		if hp <= 0:
			spent_hits = -1            # this is still the blow that ends him, not one after it
			take_damage_and_react(attacker, d, 0.0, dir, true)
		return "armor"
	take_damage_and_react(attacker, d, raw, dir, false)
	return "hit"

## Does this person's sheet have a drawn pose of that name (and not only a stand-in)?
func has_pose(pose: String) -> bool:
	return sheet.get("anims", {}).has("getup" if BEATEN.has(pose) else pose)

func perfect_window() -> int:
	return 8

func on_perfect_guard(attacker: Actor) -> void:
	Audio.sfx("perfect_guard")
	room.spawn_fx("perfect_flash", hit_point(), 0.0)
	room.do_hitstop(6)
	if attacker and attacker.state == "attack":
		attacker.set_state("hurt")
		attacker.hitstun = 34
		attacker.vel.x = -attacker.facing * 60.0

func on_blocked(_attacker: Actor) -> void:
	pass

func hit_point() -> Vector2:
	return Vector2(position.x, position.y - z - cur_height() * 0.6)

func take_damage_and_react(attacker: Actor, d: Dictionary, raw: float, dir: int, force_stagger: bool) -> void:
	if carried_actor:
		var c := carried_actor
		release_carried()
		c.set_state("knockdown")
		c.vz = 80.0
	if is_carrying_heavy() and not Content.weapon(held).has("gentle"):
		drop_weapon(true)
	var dmg := int(round(raw * defense_factor() * incoming_mult()))
	if raw > 0.0:
		dmg = maxi(1, dmg)
	spent_hits = spent_hits + 1 if hp <= 0 else 0
	dmg = apply_damage(dmg, attacker)
	damaged.emit(self, dmg)
	flash = 1.0
	flash_color = Color.WHITE
	CombatFX.impact(room, attacker, self, d, dir, dmg)
	Audio.sfx(d.get("sfx", "punch_light"))
	room.do_hitstop(int(d.get("hitstop", 3)))
	if int(d.get("shake", 0)) > 0:
		room.impulse(Vector2(dir, 0.3), float(d.shake) * 0.8)
	combo_hits += 1
	combo_timer = 70
	dizzy_meter += float(d.get("dizzy", 8)) * attacker.dizzy_mult()
	var knock: bool = d.get("knockdown", false) or hp <= 0 or combo_hits >= combo_limit or state == "dizzy" or is_airborne()
	if is_boss and not hp <= 0 and not d.get("knockdown", false):
		knock = combo_hits >= combo_limit
	if knock and stays_up():
		knock = false
	if knock and is_carrying_heavy():
		drop_weapon(true)
	var from_back := dir != 0 and facing == dir
	var low_anim: String = str(attacker.atk.get("anim", "")) if attacker and attacker.state == "attack" else ""
	hurt_kind = "hurt_back" if from_back else ("hurt_low" if low_anim in ["kick", "kick_c", "sweep", "run_punch", "slam"] else "hurt_high")
	facing = -dir if dir != 0 else facing
	if knock:
		combo_hits = 0
		dizzy_meter *= 0.5 if state != "dizzy" else 0.0
		set_state("knockdown")
		lying = false
		bounced = false
		vel = Vector2(dir * maxf(float(d.get("kb", 120)), 120.0) * kb_scale, 0)
		vz = maxf(float(d.get("launch", 130)), 110.0) * (0.8 if is_boss else 1.0) * pow(0.7, spent_hits)
		z = maxf(z, 0.5)
	else:
		set_state("hurt")
		hurt_low = hurt_kind == "hurt_low"
		hitstun = int(d.get("hitstun", 18))
		if force_stagger:
			hitstun = maxi(hitstun, 28)
		vel = Vector2(dir * float(d.get("kb", 60)) * kb_scale, 0)

func incoming_mult() -> float:
	return 1.0

## The last word on how hard a blow of his is that is just landing on `target`, whatever dealt it: a fist, a pipe, something thrown.
func blow_at(_target: Actor, _d: Dictionary, raw: float) -> float:
	return raw

## This blow would floor him. True = he stays on his feet all the same.
func stays_up() -> bool:
	return false

func dizzy_mult() -> float:
	return 1.0

func apply_damage(dmg: int, _attacker: Actor) -> int:
	var before := hp
	hp = maxi(mini(min_hp, before), hp - maxi(dmg, 0))
	return before - hp

# ---------------------------------------------------------------- carrying / weapons
func is_carrying_heavy() -> bool:
	return held != "" and Content.weapon(held).get("carry", false)

func hand_point(carry: bool = false) -> Vector2:
	var hand: Array = sheet.get("hand", [])
	var frame := cur_frame
	if carry:
		var cd := SpriteLib.anim_def(sheet, "carry")
		if cd.frames.size() > 0:
			frame = int(cd.frames[0])
	if frame < hand.size():
		return hand[frame][0]
	return Vector2(10, -30) if not carry else Vector2(0, -48)

## Most sheets draw the raised arms of "carry" behind the head: a box up there would float over the cap. They hold it before the
## chest, where it is plain that both arms are round it.
const BEFORE_CHEST := Vector2(11, -11)

func _arms_show() -> bool:
	var hand: Array = sheet.get("hand", [])
	var up := int(SpriteLib.anim_def(sheet, "carry").frames[0])
	return up >= hand.size() or int(hand[up][2]) == 1

func hand_angle() -> float:
	var hand: Array = sheet.get("hand", [])
	if cur_frame < hand.size():
		return float(hand[cur_frame][1])
	return 0.0

func hand_front() -> bool:
	var hand: Array = sheet.get("hand", [])
	if sheet.get("v2", false) and cur_frame < hand.size():
		return int(hand[cur_frame][2]) == 1
	return state == "attack"

func equip_weapon(id: String, durability: int = -1) -> void:
	held = id
	var w: Dictionary = Content.weapon(id)
	var up := {"power": 0, "dur": 0.0}
	if team == TEAM_PLAYER:
		up = GameState.weapon_upgrade_for_family(w.get("family", ""))
	held_max = int(round(float(w.get("durability", 10)) * (1.0 + float(up.dur))))
	held_dur = durability if durability > 0 else held_max
	var wi := SpriteLib.weapon_info(id)
	weapon_spr.texture = wi.texture
	weapon_spr.scale = Vector2(wi.scale, wi.scale)
	weapon_spr.set_meta("grip", wi.grip)
	weapon_spr.visible = true
	Audio.sfx("pickup", -4.0)

func drop_weapon(knocked: bool = false) -> void:
	if held == "":
		return
	var id := held
	var dur := held_dur
	held = ""
	weapon_spr.visible = false
	if room:
		var off := Vector2(randf_range(-14, 14), randf_range(-6, 6)) if knocked else Vector2(facing * 12, 2)
		room.spawn_weapon_pickup(id, room.clamp_ground(position + off), dur, 12.0 if knocked else 2.0)

func use_weapon_durability() -> void:
	if held == "":
		return
	held_dur -= 1
	if held_dur <= 0:
		var w: Dictionary = Content.weapon(held)
		Audio.sfx(w.get("break_sfx", "crate_break"))
		room.spawn_debris(w.get("break_fx", "debris_wood"), hit_point())
		held = ""
		weapon_spr.visible = false

func release_carried() -> void:
	if carried_actor:
		carried_actor.carrier = null
		carried_actor = null
	carry_t = 0

# ---------------------------------------------------------------- visuals
## Poses that need the hands: whoever holds a pipe is not seen holding it meanwhile.
const HANDS_BUSY := ["sit", "sit_talk", "wave", "lean", "lean_on", "laugh", "shy", "point_up", "cheer", "stroll", "stroll_hold",
	"stroll_hold_back", "hold_hand", "hold_hand_back", "offer", "hold_prize", "phone", "headphones", "kneel_fix", "slump",
	"eat", "gloves", "knock", "dust_off", "touch_cap", "pockets", "hold_sleeve", "climb", "lock_up"]
## Somebody who has lost, without their weapon: still sitting where they fell, or already on one knee. Every fighter's sheet has
## both, on the way back to their feet.
const BEATEN := {"beaten": 0, "one_knee": 1}
## Whose sheet has the thing in every picture already: the game does not draw it a second time.
const DRAWN_WITH := {"desk_blocker": "umbrella", "tuck": "umbrella", "insp_weapon": "signal_pole", "reed": "signal_pole"}

## Frame order of a speaker's gestures (into the four "talk" frames: 0 rest, 1 and 2 palm up, 3 a point): the hand stays
## up through a sentence and drops at the end of a phrase instead of beating time.
const TALK_BEAT := [1, 2, 2, 1, 3, 3, 1, 2, 1, 2, 3, 1, 0, 0]

func play_anim(name: String) -> void:
	if anim != name:
		anim = name
		anim_frame = 0
		anim_t = 0

## True while this person only stands around in a scene or a conversation: fists down. The answer is worked out again on
## every tick, so a fighter's guard is back up on the first tick of the fight that follows.
func at_ease() -> bool:
	return room != null and room.in_scene()

## True while this person's own line is being typed in the dialogue box.
func is_speaking() -> bool:
	return room != null and room.speaking_actor() == self

## What somebody who is only standing shows: the guard in a fight, the relaxed "stand" in a scene, and the "talk"
## gestures while they speak.
func _stand_anim() -> Array:
	if rest_pose != "" and not (rest_pose in ["lean", "lean_on"] and is_speaking()):      # nobody talks with their elbows on the counter
		return _pose(rest_pose)
	if not at_ease() or not sheet.get("anims", {}).has("stand"):
		return ["idle", "loop", 0]
	return _pose("stand")

## What a scene's stroll turns into while the person is not moving.
const STROLL_REST := {"stroll": "stand", "bat_walk": "bat", "stroll_hold": "hold_hand", "stroll_hold_back": "hold_hand_back"}

## A pose the way it is played. Whoever sits or stands and has a line to say talks with their hands while it is typed; a
## stroll keeps step with the ground and comes to rest when the walker stops.
func _pose(pose: String) -> Array:
	if BEATEN.has(pose):
		return ["getup", "fixed", BEATEN[pose]]
	if pose == "kneel":                    # down on one knee, a hand on the floor before them, for as long as a scene wants it
		return ["pickup", "fixed", 1]
	if rest_t < 6 and float(SpriteLib.anim_def(sheet, pose).get("stride", 0.0)) > 0.0:
		return [pose, "stride", 0]
	pose = STROLL_REST.get(pose, pose)
	if is_speaking():
		if pose in ["sit", "stand"]:
			return ["sit_talk" if pose == "sit" else "talk", "talk", room.talk_pace()]
		if sheet.get("anims", {}).has(pose + "_talk"):      # who darns puts the sock down to say something
			return [pose + "_talk", "loop", 0]
	return [pose, "loop", 0]

func _anim_for_state() -> Array:
	# returns [anim_name, mode, value]; mode: "loop" (time), "stride" (distance), "fixed" (index), "progress" (0..1),
	# "talk" (the gesture beat of a speaker; value = pace)
	if stepping and scripted_anim in ["", "stand"]:
		return ["walk", "stride", 0]
	if scripted_anim != "":
		return _pose(scripted_anim)
	match state:
		"idle":
			if carried_actor or is_carrying_heavy():
				return ["carry", "loop", 0]
			if land_t > 0 and SpriteLib.anim_def(sheet, "land").frames.size() > 0 and sheet.anims.has("land"):
				return ["land", "progress", 1.0 - land_t / 8.0]
			return _stand_anim()
		"cutscene":
			return _stand_anim()
		"walk":
			if carried_actor or is_carrying_heavy():
				return ["carry_walk", "stride", 0]
			if _held_still():
				return _stand_anim()
			return ["walk", "stride", 0]
		"run":
			if _held_still():
				return _stand_anim()
			return ["run", "stride", 0]
		"carry":
			return ["carry_walk", "stride", 0] if vel.length() >= 4 else ["carry", "loop", 0]
		"jump":
			var jn: int = SpriteLib.anim_def(sheet, "jump").frames.size()
			if jn >= 3:
				return ["jump", "fixed", (0 if state_t < 4 else 1) if vz > 0 else 2]
			return ["jump", "fixed", 0 if vz > 0 else 1]
		"attack":
			return [atk.get("anim", "punch_a"), "fixed", _attack_frame()]
		"guard":
			if is_carrying_heavy():
				return ["carry", "loop", 0]
			return ["guard", "fixed", 0 if state_t < 3 else 1]
		"hurt":
			return [hurt_kind, "progress", float(state_t) / float(maxi(hitstun, 1))]
		"knockdown":
			if lying:
				return ["knockdown", "fixed", _kd_index(2 if state_t < 4 else (3 if state_t < 10 else 4))]
			return ["knockdown", "fixed", _kd_index(0 if vz > 0 else 1)]
		"getup":
			return ["getup", "progress", state_t / 18.0]
		"dizzy":
			return ["dizzy", "loop", 0]
		"pickup":
			return ["pickup", "progress", state_t / 10.0]
		"throw":
			var td := SpriteLib.anim_def(sheet, "throw")
			var c := clampi(int(td.contact), 0, td.frames.size() - 1)
			var n: int = td.frames.size()
			return ["throw", "fixed", mini(n - 1, c + int(state_t / 14.0 * float(n - c)))]
		"carried", "thrown":
			return ["knockdown", "fixed", _kd_index(1)]
		"dead":
			return ["knockdown", "fixed", _kd_index(4)]
		"victory":
			return ["victory", "loop", 0]
		"talk":
			return ["talk", "loop", 0]
		"cower":
			return ["cower", "loop", 0]
	return ["idle", "loop", 0]

## A scene that starts while somebody is on the move freezes them in mid-stride: they stand and listen instead of
## walking on the spot.
func _held_still() -> bool:
	return frozen and at_ease() and position.distance_squared_to(last_pos) < 0.0025

## Telegraphed attacks rear back through the wind-up, lunge on contact and settle during recovery. It follows
## the attack's own tick phases, so the drawing always agrees with when the hit can land.
func _attack_lean() -> float:
	if state != "attack" or not atk.get("telegraph", false) or atk.get("air", false) or atk.get("projectile", false):
		return 0.0
	var s_: float = maxf(float(atk.get("startup", 10)), 1.0)
	var a_: float = float(atk.get("active", 3))
	var r_: float = maxf(float(_recovery_ticks()), 1.0)
	var ph := attack_phase()
	if ph == 0:
		var u := clampf(float(atk_t) / s_, 0.0, 1.0)
		return -0.09 * (1.0 - (1.0 - u) * (1.0 - u))
	if ph == 1:
		return 0.075
	return 0.075 * clampf(1.0 - (float(atk_t) - s_ - a_) / (r_ * 0.5), 0.0, 1.0)

## Wind-up marks for telegraphed attacks: a badge whose shape names the kind of attack (so it reads with
## flashes turned down or off) and, for attacks that hit all around, the ground they will cover.
func _update_tell(telling: bool) -> void:
	if not telling:
		if tell and tell.visible:
			tell.visible = false
		if zone and zone.visible:
			zone.visible = false
		return
	if tell == null:
		tell = CombatMarks.Tell.new()
		tell.z_index = 60
		add_child(tell)
		tell.visible = false
	tell.show_kind(tell_kind)
	tell.tick()
	tell.position = Vector2(0, -height - 16.0 - z)
	var xr: Array = atk.get("x", [0, 24])
	if float(xr[0]) < -8.0 and not atk.get("air", false):
		if zone == null:
			zone = CombatMarks.Zone.new()
			zone.z_index = -9
			add_child(zone)
		var s_: float = maxf(float(atk.get("startup", 10)), 1.0)
		zone.visible = true
		zone.look(CombatMarks.tell_color(tell_kind), maxf(absf(float(xr[0])), float(xr[1])), float(atk.get("depth", 10)) + 4.0, clampf(1.0 - telegraph_t / s_, 0.0, 1.0))
	elif zone and zone.visible:
		zone.visible = false

## Ground ring under the feet (a = 0 hides it).
func set_ring(c: Color, a: float, r: float = 0.0, w: float = 1.2) -> void:
	if a <= 0.01:
		if ring and ring.visible:
			ring.visible = false
		return
	if ring == null:
		ring = CombatMarks.Ring.new()
		ring.z_index = -9
		add_child(ring)
	ring.visible = true
	ring.look(Color(c, a), r if r > 0.0 else half_w + 5.0, w)

## Thin silhouette outline behind the body (a = 0 hides it). Kept one logical pixel wide.
func set_keyline(c: Color, a: float) -> void:
	if a <= 0.01 or body == null or state == "removed":
		if keyline and keyline.visible:
			keyline.visible = false
		return
	if keyline == null:
		keyline = CombatMarks.Keyline.new()
		visual.add_child(keyline)
		visual.move_child(keyline, 0)
	keyline.visible = true
	keyline.sync(body, Content.tune("readability", "keyline_px", 1.0), Color(c, a * body.modulate.a))

## Maps a knockdown phase (0 launch, 1 airborne, 2 impact, 3 bounce, 4 lying) onto the sheet's frame count.
func _kd_index(phase: int) -> int:
	var n: int = SpriteLib.anim_def(sheet, "knockdown").frames.size()
	if n >= 5:
		return phase
	if n == 3:
		return [0, 1, 2, 2, 2][phase]
	return mini(phase, n - 1)

## Attack frames follow the tick phases: startup -> anticipation frames, active -> contact frame(s),
## recovery -> follow-through frames. Only the drawing changes; hit timing comes from the attack data.
func _attack_frame() -> int:
	var ad := SpriteLib.anim_def(sheet, atk.get("anim", "punch_a"))
	var n: int = ad.frames.size()
	if n <= 1:
		return 0
	var c := clampi(int(ad.contact), 0, n - 1)
	var s_: int = int(atk.get("startup", 4))
	var a_: int = int(atk.get("active", 3))
	var r_: int = maxi(1, _recovery_ticks())
	var ph := attack_phase()
	if ph == 0:
		if c == 0:
			return 0
		# Never flash a wind-up frame for less than two ticks: very fast moves show only the last (cocked) pose.
		var used := clampi(int(s_ / 2), 1, c)
		return (c - used) + clampi(int(float(atk_t) / float(maxi(s_, 1)) * float(used)), 0, used - 1)
	if ph == 1:
		if atk.get("hits", 1) > 1 and n - c > 1:
			return c + (int(atk_t / 3) % 2)
		return c
	var rem := n - 1 - c
	if rem <= 0:
		return c
	var tr := atk_t - s_ - a_
	return c + 1 + clampi(int(float(tr) / float(r_) * float(rem)), 0, rem - 1)

func _update_visual() -> void:
	if body == null:
		return
	var pair := _anim_for_state()
	var name: String = pair[0]
	var mode: String = pair[1]
	var ad := SpriteLib.anim_def(sheet, name)
	var frames: PackedInt32Array = ad.frames
	var n := maxi(1, frames.size())
	if name != anim:
		anim = name
		# people who only stand or sit about do not breathe and blink in step with each other
		loop_t = float(posmod(int(position.x), 11)) if name == "stand" or name == "sit" else 0.0
		cycle = 0.0
		anim_frame = 0
	var moved := (position - last_pos).length()
	last_pos = position
	if moved > 40.0:
		moved = 0.0
	rest_t = 0 if moved > 0.05 else rest_t + 1
	match mode:
		"fixed":
			anim_frame = clampi(int(pair[2]), 0, n - 1)
		"progress":
			anim_frame = clampi(int(float(pair[2]) * n), 0, n - 1)
		"stride":
			var stride := float(ad.get("stride", 0.0))
			var half := int(cycle * 2.0)
			if stride > 0.0 and moved > 0.05:
				cycle += moved / stride
			else:
				cycle += float(ad.get("fps", 10.0)) / 60.0 / float(n)
			if name == "run" and int(cycle * 2.0) != half and room and Settings.effects_full() and FX.has_v2("dust_step"):
				room.spawn_fx("dust_step", position + Vector2(-facing * 4, 0), 0.0, null, -1, -facing)
			anim_frame = int(fposmod(cycle, 1.0) * n) % n
		"talk":
			loop_t += float(ad.get("fps", 6.0)) / 60.0 * float(pair[2])
			anim_frame = mini(TALK_BEAT[int(loop_t) % TALK_BEAT.size()], n - 1)
		_:
			loop_t += float(ad.get("fps", 8.0)) / 60.0
			anim_frame = int(loop_t)
			if anim_frame >= n:
				var from := int(ad.get("loop_from", 0))
				anim_frame = from + (anim_frame - n) % (n - from) if ad.get("loop", true) else n - 1
	_set_frame(int(frames[anim_frame]) if frames.size() > 0 else 0)
	if land_t > 0:
		land_t -= 1
	vis_facing = facing
	if state == "hurt" and hurt_kind == "hurt_back" and sheet.anims.has("hurt_back"):
		vis_facing = -facing
	visual.position = Vector2(0, -z)
	visual.scale = Vector2(float(vis_facing), 1.0)
	if not _hat_sides.is_empty():
		for s in _hats:
			s.texture = _hat_sides[0 if vis_facing > 0 else 1]
	if ad.get("still", false):
		# a sheet without a drawn resting pose holds one relaxed frame: a slow breath keeps it from looking like a photograph
		breath_t += 1.0 / 60.0
		visual.scale.y = 1.0 + 0.009 * sin(breath_t * 2.1 + position.x * 0.17)
	visual.rotation = _attack_lean() * float(vis_facing) + lean
	if spin != 0.0:
		var c := cos(spin)
		visual.scale.x *= c if absf(c) > 0.06 else 0.06
	# contact shadow shrinks with height
	var s := clampf(1.0 - z / 140.0, 0.45, 1.0)
	shadow.scale = Vector2(s * shadow_w, s) * (1.25 if height > 50 else 1.0) * _shadow_base
	shadow.visible = state != "removed" and not no_shadow
	_update_lighting()
	# weapon attachment
	if held != "" and weapon_spr.visible:
		weapon_spr.self_modulate.a = 0.0 if anim in HANDS_BUSY or BEATEN.has(scripted_anim) or DRAWN_WITH.get(char_id, "") == held else 1.0
		var hp_pt := hand_point()
		var grip: Vector2 = weapon_spr.get_meta("grip", Vector2(3, 3))
		if is_carrying_heavy():
			hp_pt = hand_point(true) if _arms_show() else BEFORE_CHEST
			var tex := weapon_spr.texture
			weapon_spr.position = hp_pt
			weapon_spr.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height())
			weapon_spr.rotation = 0.0
			weapon_spr.flip_h = vis_facing < 0        # as it lay there: what is written on a sack stays readable when he turns round
			weapon_spr.z_index = 0                    # a post before him stands before the crate as well
		else:
			weapon_spr.flip_h = false
			weapon_spr.position = hp_pt
			weapon_spr.offset = -grip
			weapon_spr.rotation = deg_to_rad(hand_angle())
			weapon_spr.z_index = 0 if hand_front() else -1
	# flash / telegraph tint
	if flash > 0.0:
		flash = maxf(0.0, flash - 0.16)
	var f := flash * Settings.flash
	var telling := telegraph_t > 0 and state == "attack" and not dead
	if telling and (telegraph_t / 4) % 2 == 0:
		f = maxf(f, 0.45 * maxf(Settings.flash, 0.35))
		mat.set_shader_parameter("flash_color", CombatMarks.tell_color(tell_kind).lightened(0.1))
	else:
		mat.set_shader_parameter("flash_color", flash_color)
	_update_tell(telling)
	# hi-res bodies read better with a partial flash (a full white silhouette looked blown out)
	mat.set_shader_parameter("flash_amount", minf(f, 1.0) * 0.55)
	if invuln > 0 and state in ["idle", "walk", "run", "guard"] and team == TEAM_PLAYER:
		body.modulate.a = 0.55 if (invuln / 3) % 2 == 0 else 1.0
	else:
		body.modulate.a = 1.0

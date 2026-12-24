class_name Room
extends Node2D
## One street segment or interior. Builds itself from data/rooms.json + data/encounters.json,
## owns the fixed-tick simulation (hit-stop, shake), collision, camera, waves and transitions.

const VIEW_H := 360.0

var world: Node
var room_id := ""
var data: Dictionary = {}
var enc: Dictionary = {}
var district := ""
var tier := 1
var width := 640.0
var walk_top := 218.0
var walk_bot := 344.0
var interior := false
var blockers: Array = []          # Array[Rect2] on the ground plane

var actors: Array = []
var props: Array = []
var pickups: Array = []
var projectiles: Array = []
var npcs: Array = []
var player: Player
var hazard_actor: Actor

var bg_root: Node2D
var parallax: Sprite2D
var world_node: Node2D
var fx_root: Node2D
var overlay: Node2D
var vis: RoomVisuals
var glow_back: Node2D
var glow_front: Node2D
var fg_root: Node2D
var camera: Camera2D
var cam_x := 320.0
var shake_amt := 0.0
var cam_kick := Vector2.ZERO
var cam_kick_v := Vector2.ZERO
var hitstop := 0
var tokens: Array = []
var cutscene := false
var exits_locked := false
var lock_reason := ""
var ticks := 0
var spawn_point := Vector2.ZERO
var waves_done: Dictionary = {}
var wave_alive: Dictionary = {}
var dropping := 0                 # fighters who are about to jump down (their shadow is there already)
var wave_queue: Array = []        # pending spawns: [time, enemy_def, wave_id, from]
var active_waves: Dictionary = {}
var boss_actors: Array = []
var boss_active := false
var boss_cfg: Dictionary = {}
var boss_done := false            # this room's boss fight has been won (it must never start a second time)
var transition_cd := 30
var rain: Node2D
var edge_msg_cd := 0
var max_alive := 6
var token_cap := -1               # scripted override for simultaneous attackers (-1 = difficulty default)
var hazards: Array = []           # places to keep away from: {pos, t_end} of a falling crate; LaneHazard adds half sizes rx, ry
var lane_hazards: Array = []      # the LaneHazards of this moment, ticked by the room
var manners := Manners.new(self)  # gangs with rules of their own: the queue of the Front Desk
var bubbles: Array = []           # CallBubbles on the screen
var batter: NPC = null            # Tess with her bat: throws that pass her are hit on (NPC mode "batter")
var errand_done: Dictionary = {}  # "<kind>:<index of the spot>" of every errand an enemy finished here
var work_lights: Array = []       # switchable lights (Kowal's vault)
var crane: Dictionary = {}        # active crane hazard on a wave: {wave, zones, every, t, i, marks}
var lights_contest := false       # true while lights can be put out and switched back on
var arena := Vector2.ZERO         # x range the present fight is held in (set_arena), zero = the whole room

# What the evenings after the story lean on (scripts/after). Nothing here does anything until somebody sets it.
## Something of Nico's landed: `what` is his attack, "thrown" for a thing he threw, "thrown_body" for a person, "perfect" for a guard in
## time. `floored`: whoever it met flies or lies.
signal trick(what: String, target: Node, result: String, floored: bool)
## Something landed on Nico, or on his guard ("block").
signal nico_hit(attacker: Actor, result: String, floored: bool, blow: Dictionary)
signal floored(who: Enemy, by: Actor, blow: Dictionary)      # a foe goes down, whoever did it; not again while he is falling
signal spared(h: LaneHazard)      # it would have caught Nico, but the room is dry
var warn_mult := 1.0              # so much longer everything on the floor warns (LaneHazard)
var dry := false                  # what falls, rolls and runs through lanes does not touch Nico (LaneHazard, option "rain")
var hushed := false               # no foe strikes
var things: Array = []            # loose things of a scene that move with the fight: anything with tick(), see add_thing()
var offers: Array = []            # what ACTION does at a place for a while, see offer()
var token_gate := Callable()      # (enemy) -> int: 0 = he may not attack now, -1 = the usual rules, n = up to n at once
var dark_brawl := 0.0             # in the dark: foes further than this from Nico take each other for him (at half strength)
var carry_rect := Rect2()         # ground that moves, a handcar say: whoever stands on it goes along ..
var carry_v := Vector2.ZERO       # .. at this speed
var returns: Dictionary = {}      # a PUNCH or a KICK in time sends their throws back: {reach, depth, ticks, speed, power}
var closed := false               # the street belongs to a call or a ride: close_street()
var ways: Array = []              # .. its sides that stay open meanwhile: "west", "east", "south"
var looks := false                # .. but nobody fights just now, and what hangs on its walls can be looked at (line.gd, between two stops)
var closed_word := ""             # .. and what is said at the others

# ---------------------------------------------------------------- build
func build(id: String, spawn: String, w: Node) -> void:
	world = w
	room_id = id
	data = Content.room(id)
	enc = Content.encounters.get(id, {})
	district = data.get("district", "old_quarter")
	tier = Content.tier_for_district(district)
	width = float(data.get("width", 640))
	var wk: Array = data.get("walk", [218, 344])
	walk_top = float(wk[0])
	walk_bot = float(wk[1])
	interior = data.get("kind", "exterior") == "interior"
	max_alive = 5 if Settings.difficulty == "relaxed" else 6
	for b in data.get("blockers", []):
		blockers.append(Rect2(float(b.x), float(b.y), float(b.w), float(b.h)))
	_build_visuals()
	hazard_actor = Actor.new()
	hazard_actor.team = Actor.TEAM_NEUTRAL
	hazard_actor.position = Vector2(-999, -999)
	add_child(hazard_actor)
	hazard_actor.visible = false
	_build_props()
	_build_pickups()
	_build_npcs()
	player = Player.new()
	player.room = self
	player.setup_visual("nico")
	dress_player()
	player.refresh_stats()
	spawn_point = spawn_position(spawn)
	player.position = spawn_point
	player.facing = _spawn_facing(spawn)
	add_actor(player)
	if not interior:
		_restore_cleared_waves()
	cam_x = _target_cam_x()
	_update_camera(true)

func _build_visuals() -> void:
	bg_root = Node2D.new()
	bg_root.z_index = -20
	add_child(bg_root)
	vis = RoomVisuals.new()
	add_child(vis)
	if RoomVisuals.has_v2(room_id):
		glow_back = Node2D.new()
		glow_back.z_index = -15
		add_child(glow_back)
		glow_front = Node2D.new()
		glow_front.z_index = 46
		add_child(glow_front)
		fg_root = Node2D.new()
		fg_root.z_index = 45
		add_child(fg_root)
		vis.build(self, bg_root, glow_back, glow_front, fg_root)
		var edges := PictureEdges.new()
		edges.width = width
		edges.z_index = 90                                   # over the rain too
		add_child(edges)
	if vis.v2:
		pass
	elif not interior:
		var ptex := SpriteLib.tex("res://assets/bg/parallax_%s.png" % district)
		if ptex == null:
			ptex = _placeholder_parallax()
		parallax = Sprite2D.new()
		parallax.texture = ptex
		parallax.centered = false
		parallax.region_enabled = true
		parallax.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		bg_root.add_child(parallax)
	if not vis.v2:
		var btex := SpriteLib.tex("res://assets/bg/%s.png" % room_id)
		var bg := Sprite2D.new()
		bg.texture = btex if btex else _placeholder_bg()
		bg.centered = false
		bg_root.add_child(bg)
	world_node = Node2D.new()
	world_node.y_sort_enabled = true
	add_child(world_node)
	fx_root = Node2D.new()
	fx_root.z_index = 50
	add_child(fx_root)
	overlay = Node2D.new()
	overlay.z_index = 80
	add_child(overlay)
	camera = Camera2D.new()
	camera.anchor_mode = Camera2D.ANCHOR_MODE_DRAG_CENTER
	add_child(camera)
	camera.make_current()
	if data.get("weather", "") == "rain":
		rain = RainLayer.new()
		rain.room = self
		overlay.add_child(rain)

func _placeholder_bg() -> Texture2D:
	var img := Image.create(int(width), 360, false, Image.FORMAT_RGBA8)
	var wall := Color(0.55, 0.28, 0.22) if not interior else Color(0.45, 0.35, 0.3)
	var top := int(walk_top) - 4
	img.fill_rect(Rect2i(0, 0, int(width), top), wall)
	img.fill_rect(Rect2i(0, top, int(width), 360 - top), Color(0.3, 0.3, 0.36))
	img.fill_rect(Rect2i(0, top, int(width), 30), Color(0.55, 0.52, 0.48))
	for b in blockers:
		img.fill_rect(Rect2i(int(b.position.x), int(b.position.y), int(b.size.x), int(b.size.y)), Color(0.2, 0.4, 0.6))
	for d in data.get("doors", []):
		img.fill_rect(Rect2i(int(d.x) - 15, top - 50, 30, 50), Color(0.95, 0.8, 0.4))
	return ImageTexture.create_from_image(img)

func _placeholder_parallax() -> Texture2D:
	var img := Image.create(960, 220, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.85, 0.55, 0.4))
	return ImageTexture.create_from_image(img)

const DISTRICT_TINT := {
	"old_quarter": Color(1.0, 0.93, 0.86), "canal_market": Color(1.0, 1.0, 1.0), "ironworks": Color(1.0, 0.86, 0.76),
	"neon_mile": Color(0.66, 0.64, 0.86), "floodgate": Color(0.64, 0.7, 0.84), "warehouse": Color(0.78, 0.76, 0.84),
	"uptown": Color(0.80, 0.84, 1.0), "boardwalk": Color(1.0, 0.92, 0.84)
}

func prop_tint() -> Color:
	if interior:
		return Color.WHITE
	return DISTRICT_TINT.get(district, Color.WHITE)

func actor_tint() -> Color:
	return Color.WHITE.lerp(prop_tint(), 0.45)

## Light multiplier for an actor or prop standing at p (v2 lightmap, or the v1 district tint).
func light_at(p: Vector2) -> Color:
	if vis and vis.v2:
		return vis.light_at(p)
	return actor_tint()

func rim_at(p: Vector2) -> Dictionary:
	if vis and vis.v2:
		return vis.rim_at(p)
	return {"color": Color.WHITE, "dir": Vector2(-1, 0), "strength": 0.0}

func reflect_at(p: Vector2) -> float:
	return vis.reflect_at(p) if vis and vis.v2 else 0.0

var cast_shadow: Dictionary:
	get:
		return vis.cast_shadow if vis and vis.v2 else {}

func _process(dt: float) -> void:
	if vis and vis.v2:
		# background layers are laid out for the unzoomed view, so zooming never makes the skyline slide
		vis.update(vis_left(), screen_width(), actors, dt)

func _build_props() -> void:
	var contents: Dictionary = enc.get("prop_contents", {})
	var list: Array = data.get("props", [])
	for i in list.size():
		var p: Dictionary = list[i]
		if not GameState.check(str(p.get("requires", ""))) or (p.has("hide_if") and GameState.check(str(p.hide_if))):
			continue
		var c: Dictionary = {}
		var spec = contents.get(str(i), {})
		if typeof(spec) == TYPE_DICTIONARY:
			if spec.has("requires") and not GameState.check(spec.requires):
				spec = {}
			c = spec.duplicate()
			c.erase("requires")
		if c.is_empty() and p.type in ["crate", "barrel", "fish_crate"] and not interior:
			if (hash(room_id + str(i)) % 3) == 0:
				c = {"cash": 2 + (hash(room_id) % 3) * tier}
			elif (hash(room_id + str(i)) % 5) == 1:
				c = {"heal": 20}
		var prop := Prop.new()
		world_node.add_child(prop)
		prop.setup(self, p.type, Vector2(float(p.x), float(p.y)), i, c)
		prop.talk = p.get("talk", "")
		prop.use_label = str(p.get("label", ""))
		prop.modulate = vis.prop_light(prop) if vis.v2 else prop_tint()
		props.append(prop)

func _build_pickups() -> void:
	for p in enc.get("pickups", []):
		if p.has("requires") and not GameState.check(p.requires):
			continue
		var key := "%s:pk:%s" % [room_id, p.get("id", str(p.get("x", 0)))]
		if p.has("key"):
			if GameState.is_collected(key):
				continue
			spawn_key(p.key, Vector2(p.x, p.y), key)
		elif p.has("weapon"):
			spawn_weapon_pickup(p.weapon, Vector2(p.x, p.y), -1, 0.0)

func _build_npcs() -> void:
	for n in enc.get("npcs", []):
		if n.has("requires") and not GameState.check(n.requires):
			continue
		if n.has("hide_if") and GameState.check(n.hide_if):
			continue
		spawn_npc(n.id, n.get("sprite", n.id), Vector2(float(n.x), float(n.y)), n)

# ---------------------------------------------------------------- spawn helpers
func spawn_position(spawn: String) -> Vector2:
	var mid := (walk_top + walk_bot) * 0.5
	if spawn == "west":
		return Vector2(28, mid + 10)
	if spawn == "east":
		return Vector2(width - 28, mid + 10)
	if spawn == "south":
		var ex: Dictionary = data.get("exits", {}).get("south", {})
		return Vector2((float(ex.get("x0", 40)) + float(ex.get("x1", 120))) * 0.5, walk_bot - 14)
	if spawn.begins_with("door:"):
		var did := spawn.substr(5)
		for d in data.get("doors", []):
			if d.id == did:
				return Vector2(float(d.x), walk_top + 10)
	if spawn.begins_with("x:"):
		return Vector2(float(spawn.substr(2)), mid)
	return Vector2(60, mid)

func _spawn_facing(spawn: String) -> int:
	if spawn == "east":
		return -1
	return 1

func add_actor(a: Actor) -> void:
	a.room = self
	world_node.add_child(a)
	a.modulate = Color.WHITE
	actors.append(a)

func remove_actor(a: Actor) -> void:
	if couple != null and a == couple:      # somebody clears the room: the two come out of their picture
		pair_end(true)
		return
	_part_from(a)
	actors.erase(a)
	tokens.erase(a)
	if is_instance_valid(a):
		a.queue_free()

## `opts` may bring a body of its own ("body": a script that extends Enemy or Boss), and for a boss other numbers ("boss": {hp, def,
## power, speed, xp, cash, ..}), another head ("brain": the path of a script like act4/boss_quill.gd) and "no_ng" (New Game+ leaves
## the numbers as they are).
func spawn_enemy(id: String, pos: Vector2, opts: Dictionary = {}) -> Enemy:
	var e: Enemy
	if Content.enemies.get("bosses", {}).has(id):
		var b: Boss = opts.body.new() if opts.has("body") else Boss.new()
		b.room = self
		b.setup_boss(id, opts)
		e = b
	else:
		e = opts.body.new() if opts.has("body") else Enemy.new()
		e.room = self
		e.setup_enemy(id, int(opts.get("tier", tier)), opts)
	if opts.has("hp_mult"):
		e.max_hp = maxi(1, int(e.max_hp * float(opts.hp_mult)))
		e.hp = e.max_hp
	if opts.has("power_mult"):
		e.power_mult *= float(opts.power_mult)
	if opts.get("hat", "") != "":
		e.wear_hat(str(opts.hat))
	if opts.has("name"):
		e.named = opts.name
		e.display_name = opts.name
	if opts.has("drops"):
		e.drops = opts.drops
	if opts.has("ally"):
		e.ally = opts.ally
		e.team = Actor.TEAM_PLAYER if opts.ally else Actor.TEAM_ENEMY
	e.wave_id = opts.get("wave", e.wave_id)
	if e.arche_id == "blocker" and not e.ally:
		tutor_arm("blocker")
	e.position = pos
	e.facing = -1 if pos.x > (player.position.x if player else 0.0) else 1
	add_actor(e)
	return e

func spawn_npc(id: String, sprite: String, pos: Vector2, opts: Dictionary = {}) -> NPC:
	var n: NPC = opts.body.new() if opts.has("body") else NPC.new()
	n.room = self
	n.setup_npc(id, sprite, pos, opts)
	add_actor(n)
	npcs.append(n)
	return n

func find_npc(id: String) -> NPC:
	for n in npcs:
		if is_instance_valid(n) and n.npc_id == id:
			return n
	return null

func remove_npc(n: NPC) -> void:
	npcs.erase(n)
	if batter == n:
		batter = null
	remove_actor(n)

func spawn_weapon_pickup(id: String, pos: Vector2, dur: int, pop: float) -> Pickup:
	var p := Pickup.new()
	p.weapon_id = id
	var w := Content.weapon(id)
	p.durability = dur if dur > 0 else int(w.get("durability", 10))
	world_node.add_child(p)
	p.setup(self, "weapon", clamp_ground(pos), pop)
	pickups.append(p)
	return p

func spawn_cash(amount: int, pos: Vector2) -> void:
	if amount <= 0:
		return
	var parts := [amount]
	if amount >= 12:
		parts = [int(amount / 2), amount - int(amount / 2)]
	for a in parts:
		var p := Pickup.new()
		p.amount = a
		world_node.add_child(p)
		p.setup(self, "cash", clamp_ground(pos + Vector2(randf_range(-6, 6), randf_range(-3, 3))), 8.0)
		p.vx = randf_range(-50, 50)
		pickups.append(p)

func spawn_heal(amount: int, pos: Vector2) -> void:
	var p := Pickup.new()
	p.amount = amount
	world_node.add_child(p)
	p.setup(self, "heal", clamp_ground(pos), 8.0)
	pickups.append(p)

func spawn_key(id: String, pos: Vector2, persist: String = "") -> void:
	var p := Pickup.new()
	p.key_id = id
	p.persist_key = persist
	world_node.add_child(p)
	p.setup(self, "key", clamp_ground(pos), 10.0)
	pickups.append(p)

func remove_pickup(p: Pickup) -> void:
	pickups.erase(p)
	p.queue_free()

func remove_prop(p: Prop) -> void:
	props.erase(p)
	p.queue_free()

func spawn_projectile(owner_a: Actor, id: String, from: Vector2, hz: float, dir: int, dur: int) -> Projectile:
	var pr := Projectile.new()
	world_node.add_child(pr)
	var power: float = owner_a.projectile_raw(id) if owner_a.has_method("projectile_raw") else 8.0
	pr.setup(self, owner_a, id, clamp_ground(from), hz, dir, dur, power)
	projectiles.append(pr)
	return pr

func spawn_lob(owner_a: Actor, id: String, to: Vector2) -> Projectile:
	var pr := Projectile.new()
	world_node.add_child(pr)
	var power: float = owner_a.projectile_raw(id) * 1.3 if owner_a.has_method("projectile_raw") else 12.0
	pr.setup_lob(self, owner_a, id, owner_a.position, 40.0, clamp_ground(to), power)
	projectiles.append(pr)
	spawn_fx("target_shadow", clamp_ground(to), 0.0, null, 57)
	return pr

## A node with a function tick() that lives with the fight: it stands still in a pause and in the moment of a hard blow.
func add_thing(n: Node, under: Node = null) -> void:
	things.append(n)
	(under if under else world_node).add_child(n)

func remove_thing(n: Node) -> void:
	things.erase(n)
	if is_instance_valid(n):
		n.queue_free()

## Takes a fighter out of the fight at once, wherever he is (over the curb of a ring, out of a window): he counts and pays as if he had
## been beaten. What is left is his picture as it was, a Node2D on the ground with the figure as its only child: it belongs to the caller.
func take_out(e: Enemy) -> Node2D:
	var left := Node2D.new()
	left.position = e.position
	left.add_child(e.still())
	world_node.add_child(left)
	e._release_token()
	e.dead = true
	on_enemy_defeated(e)
	remove_actor(e)
	return left

func remove_projectile(p: Projectile) -> void:
	projectiles.erase(p)
	p.queue_free()

func drop_hazard_crate(at: Vector2, exact: bool = false) -> void:
	var target := clamp_ground(at if exact else at + Vector2(randf_range(-10, 10), randf_range(-6, 6)))
	spawn_fx("target_shadow", target, 0.0, null, 70)
	hazards.append({"pos": target, "t_end": ticks + 72})
	Audio.sfx("crate_fall", -4.0)
	var tw := create_tween()
	tw.tween_interval(70.0 / 60.0)
	tw.tween_callback(func():
		if not is_inside_tree():
			return
		shake(3)
		Audio.sfx("crate_break")
		spawn_debris("debris_wood", target + Vector2(0, -10))
		for t in actors.duplicate():
			if t.team == Actor.TEAM_NEUTRAL or not t.is_hittable():
				continue
			if absf(t.position.x - target.x) < 22 and absf(t.position.y - target.y) < 14:
				var d := {"power": 0.0, "kb": 140, "launch": 160, "knockdown": true, "hitstun": 30, "sfx": "crate_break", "fx": "hit_heavy", "hitstop": 6}
				var dmg := maxf(8.0, float(t.max_hp) * (0.08 if t.is_boss else 0.14))
				t.receive_hit(hazard_actor, d, dmg / t.defense_factor(), 1 if t.position.x > target.x else -1)
		# leaves a liftable crate behind (throw it at Rook!)
		var prop := Prop.new()
		world_node.add_child(prop)
		prop.setup(self, "crate", target, 900 + randi() % 1000, {})
		props.append(prop))

# ---------------------------------------------------------------- effects
func spawn_fx(id: String, pos: Vector2, zz: float, attach: Node2D = null, life: int = -1, dir: int = 0) -> void:
	var f := FX.make_strip(id)
	if life >= 0:
		f.life = life
	if attach and is_instance_valid(attach) and attach is Actor:
		attach.visual.add_child(f)
		f.position = pos
		f.scale.x = 1.0 / attach.visual.scale.x if attach.visual.scale.x != 0 else 1.0
	else:
		fx_root.add_child(f)
		f.position = pos - Vector2(0, zz)
		if dir < 0:
			f.scale.x = -1.0
		if id in ["shockwave", "dust", "land_dust", "target_shadow", "splash", "dust_land", "dust_step", "dust_slide", "dust_fall", "dust_jump"]:
			f.z_index = -15 if id in ["target_shadow"] else 0
			if id == "target_shadow":
				f.reparent(bg_root)
				f.z_index = 5

func spawn_debris(id: String, pos: Vector2) -> void:
	var v2 := {"debris_wood": "chip_wood", "debris_glass": "shard_glass", "debris_metal": "bit_metal"}
	if FX.has_v2(v2.get(id, id)):
		spawn_directional_debris(v2.get(id, id), pos, 0, 6 if Settings.effects_full() else 3, false)
		return
	for i in 5:
		var f := FX.make_strip(id)
		f.frame_ticks = 99
		if f.frames > 1:
			f.spr.frame = i % f.frames
		f.life = 34
		f.fade = true
		f.vel = Vector2(randf_range(-90, 90), randf_range(-160, -60))
		f.grav = 520.0
		f.position = pos
		fx_root.add_child(f)

## Debris thrown along the hit direction (dir 0 = radial). Each particle is one variant frame of a v2 strip.
func spawn_directional_debris(id: String, pos: Vector2, dir: int, n: int, sparks: bool) -> void:
	for i in n:
		var f := FX.make_strip(id)
		f.frame_ticks = 999
		f.loop = true
		if f.frames > 1:
			f.spr.frame = randi() % f.frames
		f.life = 22 if sparks else 38
		f.fade = true
		var sx := float(dir) if dir != 0 else (1.0 if randf() < 0.5 else -1.0)
		f.vel = Vector2(sx * randf_range(50, 170), randf_range(-170, -40))
		f.grav = 260.0 if sparks else 560.0
		f.position = pos
		f.rotation = randf() * TAU if not sparks else f.vel.angle()
		if sparks:
			f.spr.material = RoomVisuals.add_material()
		fx_root.add_child(f)

func float_text(pos: Vector2, text: String, col: Color = Color.WHITE) -> void:
	var f := FX.new()
	f.life = 50
	f.fade = true
	f.vel = Vector2(0, -26)
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.12))
	l.add_theme_constant_override("outline_size", 4)
	l.position = Vector2(-80, -8)
	l.size = Vector2(160, 12)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	f.add_child(l)
	var words := fx_root.get_children().filter(func(o): return o is FX and o.has_meta("words") and not o.is_queued_for_deletion() and absf(o.position.x - pos.x) < 52.0)
	words.sort_custom(func(a, b): return a.position.y > b.position.y)
	for o in words:                        # several at once: the later one stands above, so that each can be read
		if absf(o.position.y - pos.y) < 14.0:
			pos.y = o.position.y - 14.0
	f.set_meta("words", true)
	f.position = pos
	fx_root.add_child(f)

## A short line in a bubble over a fighter's head. At most three bubbles at once; a new one replaces the speaker's old one.
func call_out(who: Actor, text: String, secs: float = 1.2, col: Color = Color(0.99, 0.97, 0.90)) -> void:
	bubbles = bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion())
	for b in bubbles:
		if b.who == who:
			b.queue_free()
	bubbles = bubbles.filter(func(b): return not b.is_queued_for_deletion())
	if bubbles.size() >= 3 or text == "":
		return
	var c := CallBubble.new()
	fx_root.add_child(c)
	c.setup(who, text, int(secs * 60.0), col)
	bubbles.append(c)

## A voice from a place where nobody stands: a window, a door, behind a gate. `at` is where the bubble points.
func call_from(at: Vector2, text: String, secs: float = 1.8, col: Color = Color(0.99, 0.97, 0.90)) -> void:
	bubbles = bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion())
	for b in bubbles:
		if b.spot != Vector2.INF and b.spot.distance_to(at) < 24.0:
			b.queue_free()
	if text == "":
		return
	var c := CallBubble.new()
	c.spot = at
	c.room = self
	fx_root.add_child(c)
	c.setup(null, text, int(secs * 60.0), col)
	bubbles.append(c)

## One big word in the air of the room ("OURS!"), its middle at `at`.
func big_word(text: String, at: Vector2, secs: float = 1.0, col: Color = Color(1.0, 0.86, 0.32), size: int = 30) -> void:
	var w := BigWord.new()
	w.text = text
	w.life = int(secs * 60.0)
	w.col = col
	w.size = size
	w.position = at
	w.z_index = 32
	fx_root.add_child(w)

func do_hitstop(n: int) -> void:
	hitstop = maxi(hitstop, n)

func shake(n: int) -> void:
	impulse(Vector2(0, 1), float(n) * 0.9)

## Directional camera kick: a short damped spring along dir (respects the screen-shake setting).
func impulse(dir: Vector2, mag: float) -> void:
	# divided by the zoom so a kick moves the picture by the same amount on screen at any framing
	var m := mag * Settings.screen_shake / maxf(camera.zoom.x if camera else 1.0, 0.5)
	if m <= 0.01:
		return
	cam_kick_v += dir.normalized() * m * 60.0

# ---------------------------------------------------------------- simulation
func _physics_process(_delta: float) -> void:
	ticks += 1
	if player:
		player.poll_input()
	_update_camera(false)
	if world and world.is_sim_paused():
		for a in actors.duplicate():
			if is_instance_valid(a):
				a._update_visual()
		return
	if transition_cd > 0:
		transition_cd -= 1
	if edge_msg_cd > 0:
		edge_msg_cd -= 1
	if hitstop > 0:
		hitstop -= 1
		return
	_clean_tokens()
	if not cutscene:
		manners.tick()
	if not hazards.is_empty():
		hazards = hazards.filter(func(h): return int(h.t_end) > ticks)
	for a in actors.duplicate():
		if is_instance_valid(a) and a.get_parent():
			if cutscene and a != player and not a.get_meta("cutscene_active", false):
				a.frozen = true
			elif a.frozen and not cutscene and not a.get_meta("scripted_freeze", false):
				a.frozen = false
			a.tick()
	if carry_v != Vector2.ZERO:
		for a in actors + pickups:
			if carry_rect.has_point(a.position) and not (a is Actor and (a.is_airborne() or a.state == "carried")):
				a.position += carry_v * Actor.DT
	After.tick(self)
	_separate_bodies()
	for p in projectiles.duplicate():
		p.tick()
	for h in lane_hazards.duplicate():
		if is_instance_valid(h):
			h.tick()
	for p in pickups.duplicate():
		p.tick()
	for n in things.duplicate():
		if is_instance_valid(n) and not n.is_queued_for_deletion():
			n.tick()
		else:
			things.erase(n)
	if not cutscene:
		_update_events()
		_update_waves()
		_update_crane()
		_check_exits()
	_update_guides()
	if parallax:
		var vw := screen_width()
		parallax.position = Vector2(vis_left(), 0)
		parallax.region_rect = Rect2(vis_left() * 0.25, 0, vw, parallax.texture.get_height())

## Keeps fighters from standing inside each other (enemies yield to the player).
func _separate_bodies() -> void:
	var n := actors.size()
	for i in n:
		var a: Actor = actors[i]
		if a.dead or a.lying or a.state in ["carried", "thrown", "knockdown"] or a.team == Actor.TEAM_NEUTRAL or a.is_airborne():
			continue
		for j in range(i + 1, n):
			var b: Actor = actors[j]
			if b.dead or b.lying or b.state in ["carried", "thrown", "knockdown"] or b.team == Actor.TEAM_NEUTRAL or b.is_airborne():
				continue
			var dx := b.position.x - a.position.x
			var dy := b.position.y - a.position.y
			var min_x := (a.half_w + b.half_w) * 0.75
			if absf(dy) < 7.0 and absf(dx) < min_x:
				var push := (min_x - absf(dx)) * 0.5
				var dir := signf(dx) if dx != 0.0 else (1.0 if i % 2 == 0 else -1.0)
				if a.heavy != b.heavy:
					var light: Actor = b if a.heavy else a
					light.position = move_actor(light, Vector2((dir if a.heavy else -dir) * push * 2.0, 0))
				elif a == player:
					if not b.passes:
						b.position = move_actor(b, Vector2(dir * push * 2.0, 0))
				elif b == player:
					if not a.passes:
						a.position = move_actor(a, Vector2(-dir * push * 2.0, 0))
				else:
					a.position = move_actor(a, Vector2(-dir * push, 0))
					b.position = move_actor(b, Vector2(dir * push, 0))

## Width of the screen in world units at zoom 1 (layout width for backgrounds).
func screen_width() -> float:
	return get_viewport_rect().size.x

## Width of the street actually visible right now (zoom-aware). Enemy AI, spawns and "on screen" tests use
## this, so nothing can act from outside the framed view when the camera is closer.
func view_width() -> float:
	var z := camera.zoom.x if camera else 1.0
	return screen_width() / maxf(z, 0.01)

func cam_left() -> float:
	return cam_x - view_width() * 0.5

func cam_right() -> float:
	return cam_x + view_width() * 0.5

func vis_left() -> float:
	return cam_x - screen_width() * 0.5

func on_screen(a: Node2D, margin: float) -> bool:
	return a.position.x >= cam_left() + margin and a.position.x <= cam_right() - margin

## True while the fight framing should be held: enemies up, a boss fight, spawns pending, or just after.
var zoom_hold := 0
func _combat_framing() -> bool:
	if Settings.combat_camera != "close":
		return false
	if enemies_alive() > 0 or boss_active or not wave_queue.is_empty():
		zoom_hold = int(Content.tune("camera", "hold_seconds", 2.5) * 60.0)
	elif zoom_hold > 0:
		zoom_hold -= 1
	return zoom_hold > 0

func _target_cam_x() -> float:
	var vw := view_width()
	if width <= vw:
		return width * 0.5
	if player == null:
		return vw * 0.5
	var tx := player.position.x
	var lo := vw * 0.5
	var hi := width - vw * 0.5
	if arena != Vector2.ZERO:
		lo = clampf(arena.x + vw * 0.5, lo, hi)
		hi = clampf(arena.y - vw * 0.5, lo, hi)
		if arena.y - arena.x < vw:
			lo = clampf((arena.x + arena.y) * 0.5, vw * 0.5, width - vw * 0.5)
			hi = lo
	if zoom_hold > 0:
		# In a fight, lean toward the enemies instead of swinging with every turn of the player.
		var rng := Content.tune("camera", "threat_range", 300.0)
		var sum := 0.0
		var n := 0
		for a in actors:
			if a is Enemy and a.team == Actor.TEAM_ENEMY and not a.dead and absf(a.position.x - tx) < rng:
				sum += a.position.x
				n += 1
		if n > 0:
			var lim := Content.tune("camera", "threat_bias_max", 60.0)
			tx += clampf((sum / n - tx) * Content.tune("camera", "threat_bias", 0.3), -lim, lim)
	else:
		tx += player.facing * Content.tune("camera", "lead", 24.0)
	return clampf(tx, lo, hi)

## Holds a fight in one part of the room: nobody walks out of it, nothing falls outside it, and the camera stays on it.
## Whoever stands outside when it is set can still walk in.
func set_arena(x0: float, x1: float) -> void:
	arena = Vector2(maxf(x0, 0.0), minf(x1, width))

func clear_arena() -> void:
	arena = Vector2.ZERO

func edge_west() -> float:
	return arena.x if arena != Vector2.ZERO else 0.0

func edge_east() -> float:
	return arena.y if arena != Vector2.ZERO else width

var cam_focus := -1.0
var cam_zoom := 0.0               # a scene's own zoom, 0 = the usual one
var cam_level := -1.0             # the height a scene looks at when it moves in, -1 = the lower edge of the street stays put
var _cam_lift := 0.0
func _update_camera(snap: bool) -> void:
	# zoom first: the visible width decides how far the camera may travel
	var zt := Content.tune("camera", "explore_zoom", 1.0)
	if _combat_framing():
		zt = float(data.get("fight_zoom", Content.tune("camera", "combat_zoom", 1.16)))    # 1.0 where the set must stay in view
	if cutscene and Settings.cinematic_bars:
		zt = maxf(zt, Content.tune("camera", "cutscene_zoom", 1.06))
	if cam_zoom > 0.0:
		zt = cam_zoom
		# a phone trims the top of the picture already: a close-up must not take the heads off whoever stands at the back
		var seen: float = world.playfield_visible_h() if world and world.has_method("playfield_visible_h") else float(VIEW_H)
		if seen < float(VIEW_H):
			zt = minf(zt, maxf(1.0, seen / 212.0))
	var z := camera.zoom.x
	if snap:
		z = zt
	else:
		# eased, with a floor on the step so it settles; slow enough not to pump as fighters come and go
		var step := (zt - z) * Content.tune("camera", "zoom_ease", 0.055)
		if absf(step) < 0.0006:
			step = clampf(zt - z, -0.0006, 0.0006)
		z += step
	camera.zoom = Vector2(z, z)
	var vw := view_width()
	var target := _target_cam_x() if cam_focus < 0.0 else clampf(cam_focus, vw * 0.5, maxf(width - vw * 0.5, vw * 0.5))
	if width <= vw:
		target = width * 0.5
	if snap:
		cam_x = target
	else:
		cam_x = lerpf(cam_x, target, Content.tune("camera", "follow_ease", 0.12))
		if absf(cam_x - target) < 0.3:
			cam_x = target
		if width > vw:      # the view widens faster than the camera follows: nothing is painted beyond the ends of the room
			cam_x = clampf(cam_x, vw * 0.5, width - vw * 0.5)
	# damped spring for directional camera impulses
	cam_kick_v += -cam_kick * 900.0 * Actor.DT - cam_kick_v * 22.0 * Actor.DT
	cam_kick += cam_kick_v * Actor.DT
	if cam_kick.length() < 0.02 and cam_kick_v.length() < 0.5:
		cam_kick = Vector2.ZERO
		cam_kick_v = Vector2.ZERO
	var off := cam_kick.limit_length(6.0)
	off.x = clampf(cam_x + off.x, minf(vw * 0.5, cam_x), maxf(width - vw * 0.5, cam_x)) - cam_x      # nor when it shakes
	# Keep the bottom edge of the street fixed on screen at any zoom: the lanes and the touch controls keep
	# their relationship, and only sky is cropped when the camera moves in.
	var vs := get_viewport_rect().size
	var pf_top: float = world.playfield_top() if world and world.has_method("playfield_top") else 0.0
	var cy := VIEW_H - (pf_top + VIEW_H - vs.y * 0.5) / z
	# A scene that moves in on something at the wall looks up at it instead: on a touch screen the picture is so low that
	# the heads of people back there would be cut off.
	var seen := (VIEW_H + minf(pf_top, 0.0)) / z
	var low := maxf(VIEW_H - seen, 0.0)
	var lift := clampf(cam_level - seen * 0.5, 0.0, low) - low if cam_level >= 0.0 else _talk_lift(cy, z, vs.y)
	_cam_lift = lift if snap or absf(lift - _cam_lift) < 0.2 else lerpf(_cam_lift, lift, 0.07)
	cy += _cam_lift
	camera.position = Vector2(cam_x + off.x, cy + off.y)

## The pictures of the rooms reach from y -28, above what a wide screen shows, to y 388, below the street's edge.
const PICTURE_TOP := -28.0
const PICTURE_END := 388.0
var _talk_low := 0.0             # how much lower the camera looks for the conversation that runs, or has just ended
var _talk_hold := 0
var _talk_lines: Array = []
var _talk_ids: Dictionary = {}

## While somebody talks the camera looks lower, just as far as it takes to see everybody who is part of the conversation above the
## text box instead of behind it. A scene with its own `level` has thought of that itself.
func _talk_lift(cy: float, z: float, screen_h: float) -> float:
	var box: Variant = world.get("dialogue") if world else null
	if box == null or not vis.v2:
		return 0.0
	if not box.active:
		_talk_hold -= 1                                          # between two boxes of one scene it stays where it is
		return _talk_low if _talk_hold > 0 else 0.0
	_talk_hold = 40
	if not is_same(_talk_lines, box.lines):
		_talk_lines = box.lines
		_talk_ids = {"nico": true}
		for l in box.lines:
			_talk_ids[str(l[0])] = true
	# what the box covers begins at `top`; at both ends of it the busts stand higher
	var r: Rect2 = box.panel.get_global_rect()
	var top := cy + (r.position.y - screen_h * 0.5) / z
	var bust := maxf(box.portrait_frame.size.y + 8.0 - r.size.y, 0.0) / z
	var need := couple.position.y - top if couple != null else 0.0
	for id in _talk_ids:
		var a := actor_for(id)
		if a != null and a.visible and on_screen(a, 4.0):
			var sx := (a.position.x - cam_left()) * z
			var corner: bool = sx < r.position.x + 130.0 or sx > r.end.x - 130.0
			need = maxf(need, a.position.y - top + (bust if corner else 0.0))
	var most: float = PICTURE_END - VIEW_H + (world.hud.bar_h() / z if world.get("hud") else 0.0)
	_talk_low = clampf(need + 8.0, 0.0, most) if need > -8.0 else 0.0
	return _talk_low

# ---------------------------------------------------------------- readability guides
var _guide_t := 0
## Rings, Nico's keyline and the highlight on usable things. Presentation only; reads state, changes none.
func _update_guides() -> void:
	_guide_t += 1
	var on: bool = Settings.combat_guides and player != null and not player.dead
	var lane_d := Content.tune("readability", "lane_depth", 9.0)
	var lane_r := Content.tune("readability", "lane_range", 170.0)
	var blink := 0.5 + 0.5 * sin(_guide_t * 0.2)
	for a in actors:
		if a == player:
			a.set_ring(CombatMarks.USE_COL, Content.tune("readability", "player_ring_alpha", 0.45) if on and not cutscene else 0.0, 12.0)
			a.set_keyline(CombatMarks.KEY_COL, Content.tune("readability", "keyline_alpha", 0.5) if on else 0.0)
		elif a is Enemy and a.team == Actor.TEAM_ENEMY:
			var show := 0.0
			var col := CombatMarks.LANE_COL
			var wdt := 1.2
			if on and not a.dead and not a.lying and a.state not in ["carried", "thrown", "knockdown", "removed"]:
				var in_lane: bool = absf(a.position.y - player.position.y) <= lane_d and absf(a.position.x - player.position.x) <= lane_r
				if in_lane:
					show = Content.tune("readability", "lane_ring_alpha", 0.6)
					if a.state == "attack" and a.attack_phase() == 0:
						col = CombatMarks.tell_color(a.tell_kind) if a.telegraph_t > 0 else CombatMarks.DANGER_COL
						show = 0.95
						wdt = 2.0
			a.set_ring(col, show, 0.0, wdt)
	# usable things: a ring while Nico is near and empty-handed, a keyline on the one Action would take
	var ctx: Dictionary = find_context(player) if on and player.control_enabled else {}
	var target: Node = ctx.get("node") if ctx.get("type", "") in ["pickup", "prop", "enemy"] else null
	var free_hands: bool = on and player.held == "" and player.carried_actor == null and not cutscene
	var use_r := Content.tune("readability", "usable_range", 110.0)
	for pr in props:
		if pr.liftable and not pr.broken:
			pr.set_guide(free_hands and absf(pr.position.x - player.position.x) < use_r, pr == target, blink)
	for pk in pickups:
		if pk.kind == "weapon" and not pk.collected:
			pk.set_guide(free_hands and absf(pk.position.x - player.position.x) < use_r, pk == target, blink)
	if target is Enemy:
		(target as Enemy).set_ring(CombatMarks.USE_COL, 0.55 + 0.4 * blink, 0.0, 1.8)
	for wl in work_lights:
		wl.set_guide(on and lights_contest and absf(wl.position.x - player.position.x) < 160.0, ctx.get("type", "") == "light" and ctx.get("node") == wl, blink)

# ---------------------------------------------------------------- collision
func move_actor(a: Actor, d: Vector2) -> Vector2:
	var p := a.position
	var hw := a.half_w * 0.7
	var left := edge_west() + 6.0 + hw
	var right := edge_east() - 6.0 - hw
	var nx := p.x + d.x
	if arena != Vector2.ZERO:
		left = minf(left, p.x)
		right = maxf(right, p.x)
	elif a == player and not exits_locked:
		left = -12.0 if not closed or "west" in ways else left
		right = width + 12.0 if not closed or "east" in ways else right
	if a is Enemy and ((a as Enemy).entering or (a as Enemy).leaving != 0):
		left = -80.0
		right = width + 80.0
	nx = clampf(nx, left, right)
	var ny := clampf(p.y + d.y, walk_top, walk_bot)
	if cutscene:      # a scene may seat somebody behind the walkable ground: they walk back out, they do not jump
		ny = clampf(p.y + d.y, minf(walk_top, p.y), maxf(walk_bot, p.y))
	if a.state == "thrown" or _blocked_box(p.x, p.y, hw, a):
		return Vector2(nx, ny)  # never trap anything already overlapping geometry
	if _blocked_box(nx, p.y, hw, a):
		nx = p.x
	if _blocked_box(nx, ny, hw, a):
		ny = p.y
	return Vector2(nx, ny)

## A random walkable depth at x (avoids water and solid props).
func free_y(x: float) -> float:
	var cx := clampf(x, 12.0, width - 12.0)
	for i in 16:
		var y := randf_range(walk_top + 6, walk_bot - 6)
		if not _blocked_box(cx, y, 8.0, null):
			return y
	return clamp_ground(Vector2(cx, (walk_top + walk_bot) * 0.5)).y

func _blocked_box(x: float, y: float, hw: float, _a: Actor) -> bool:
	var box := Rect2(x - hw, y - 2.0, hw * 2.0, 4.0)
	for b in blockers:
		if box.intersects(b):
			return true
	for pr in props:
		if pr.is_solid() and box.intersects(pr.ground_rect()):
			return true
	return false

## The feet of everything solid, for those who look where they are going: they ask several times a tick, so it is looked up once.
var _feet: Array[Rect2] = []
var _feet_at := -1
func feet() -> Array[Rect2]:
	if _feet_at != Engine.get_physics_frames():
		_feet_at = Engine.get_physics_frames()
		_feet.clear()
		for b in blockers:
			_feet.append(b)
		for pr in props:
			if pr.is_solid():
				_feet.append(pr.ground_rect())
	return _feet

func point_blocked(p: Vector2, hw: float) -> bool:
	return _blocked_box(p.x, p.y, hw, null)

func clamp_ground(p: Vector2) -> Vector2:
	var q := Vector2(clampf(p.x, edge_west() + 12.0, edge_east() - 12.0), clampf(p.y, walk_top + 2.0, walk_bot - 2.0))
	if _blocked_box(q.x, q.y, 6.0, null):
		# nudge to the nearest free spot so dropped items never land inside geometry
		for r in [8, 16, 24, 36, 48, 64]:
			for dir in [Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0), Vector2(1, 1), Vector2(-1, 1)]:
				var c: Vector2 = q + dir * r
				c.x = clampf(c.x, edge_west() + 12.0, edge_east() - 12.0)
				c.y = clampf(c.y, walk_top + 2.0, walk_bot - 2.0)
				if not _blocked_box(c.x, c.y, 6.0, null):
					return c
	return q

# ---------------------------------------------------------------- combat queries
func hittables_for(a: Actor) -> Array:
	var out: Array = []
	for t in actors:
		if t == a or t.team == a.team or t.team == Actor.TEAM_NEUTRAL:
			continue
		if t.is_hittable():
			out.append(t)
	if _gropes(a):
		for t in actors:
			if t != a and t is Enemy and t.team == a.team and t.is_hittable():
				out.append(t)
	if a.team == Actor.TEAM_PLAYER:
		for p in props:
			if p.is_hittable():
				out.append(p)
	return out

## In the dark, and Nico not within reach of his eyes: he hits whoever is nearest.
func _gropes(e: Actor) -> bool:
	return dark_brawl > 0.0 and e is Enemy and e.team == Actor.TEAM_ENEMY and not e.is_boss and player != null and not cutscene \
			and e.position.distance_to(player.position) > dark_brawl

func pick_target(e: Actor) -> Actor:
	var best: Actor = null
	var best_d := INF
	if _gropes(e):
		for t in actors:
			if t != e and t is Enemy and t.team == e.team and not t.dead and not t.is_boss and t.errand.is_empty() and t.position.distance_to(e.position) < minf(best_d, 90.0):
				best_d = t.position.distance_to(e.position)
				best = t
		if best != null:
			return best
	for t in actors:
		if t.team == e.team or t.team == Actor.TEAM_NEUTRAL or t.dead or t.state == "carried":
			continue
		var d := absf(t.position.x - e.position.x) + absf(t.position.y - e.position.y) * 1.5
		if t is NPC and (t as NPC).escort:
			d *= 1.4
		if t != player and e.team == Actor.TEAM_ENEMY and not (t is NPC):
			d *= 1.2
		if d < best_d:
			best_d = d
			best = t
	return best

func notify_attack(attacker: Actor) -> void:
	for t in actors:
		if t is Enemy and t.team != attacker.team and not t.dead:
			t.notice_attack(attacker)

func request_token(e: Enemy) -> bool:
	var cap := 1 if Settings.difficulty == "relaxed" else 2
	if cap > 1 and e.banded():
		cap += int(GameState.band_value("tokens", 0.0))      # Act IV against a strong save: more hands, not more skin
	if boss_active:
		cap = 1
	if token_cap >= 0:
		cap = mini(cap, token_cap)
	if token_gate.is_valid():
		var most := int(token_gate.call(e))
		if most == 0:
			return false
		cap = most if most > 0 else cap
	if tokens.size() < cap and not hushed:
		tokens.append(e)
		return true
	return false

func release_token(e: Enemy) -> void:
	tokens.erase(e)

func _clean_tokens() -> void:
	for t in tokens.duplicate():
		if not is_instance_valid(t) or t.dead or not actors.has(t):
			tokens.erase(t)

func count_team_near(a: Actor, r: float) -> int:
	var n := 0
	for t in actors:
		if t != a and t.team == a.team and not t.dead and absf(t.position.x - a.position.x) < r:
			n += 1
	return n

func enemies_alive() -> int:
	var n := 0
	for t in actors:
		if t is Enemy and t.team == Actor.TEAM_ENEMY and not t.dead:
			n += 1
	return n

func _visible_enemies() -> int:
	var n := 0
	for t in actors:
		if t is Enemy and t.team == Actor.TEAM_ENEMY and not t.dead and on_screen(t, -30):
			n += 1
	return n

func combat_active() -> bool:
	return enemies_alive() > 0 or dropping > 0

# ---------------------------------------------------------------- waves & bosses
func _restore_cleared_waves() -> void:
	var calm := GameState.district_calm(district)
	for wv in enc.get("waves", []):
		var patrol := _is_patrol(wv)
		if patrol and calm == "clear":
			waves_done[wv.id] = true    # the gang no longer walks these streets
			continue
		if not GameState.wave_available(room_id, wv.id, wv.get("respawn", false), 8 if patrol and calm == "thin" else 4):
			waves_done[wv.id] = true

## A patrol is an ordinary respawning street wave: not a quest wave and without named fighters.
func _is_patrol(wv: Dictionary) -> bool:
	if not wv.get("respawn", false) or wv.get("on_clear", false) or "quest:" in str(wv.get("requires", "")):
		return false
	for e in wv.get("enemies", []):
		if typeof(e) == TYPE_DICTIONARY and (e.has("name") or e.has("drops")):
			return false
	return true

func _update_waves() -> void:
	# pending spawns (staggered so reinforcements are readable)
	if not wave_queue.is_empty():
		while not wave_queue.is_empty() and ticks >= int(wave_queue[0][0]) and enemies_alive() + dropping < max_alive:
			var next: Array = wave_queue.pop_front()
			var drop := int(_wave_def(next[2]).get("drop", 0))
			if drop > 0 and not next[1].has("x"):
				_drop_in(next[1], next[2], drop)
			else:
				_spawn_wave_enemy(next[1], next[2], next[3])
	_watch_standstill()
	if ticks < 70 or player == null:
		return
	if player.position.distance_to(spawn_point) < 50 and ticks < 300:
		return
	for wv in enc.get("waves", []):
		var wid: String = wv.id
		if waves_done.has(wid) or active_waves.has(wid) or wv.get("manual", false) or (GameState.busy_evening and not wv.get("after", false)):
			continue            # (a call, a bout or a ride: only the waves of the evenings themselves, whatever the story has here waits)
		if wv.has("requires") and not GameState.check(wv.requires):
			continue
		if wv.has("hide_if") and GameState.check(wv.hide_if):
			continue
		if not _passed(wv):
			continue
		if GameState.quiet_streets() and (_is_patrol(wv) or "quest:" in str(wv.get("requires", ""))):
			continue            # tonight nobody picks a fight just because it is a street, and the jobs wait until morning
		if _is_patrol(wv) and GameState.district_calm(district) == "clear":
			waves_done[wid] = true
			continue
		_start_wave(wv)
	var bcfg: Dictionary = enc.get("boss", {})
	# boss_done / Story.busy: the boss flag is only saved after the defeat scene, so without this a second
	# fight could start in the pause before that scene if the player stood past the trigger line.
	if not bcfg.is_empty() and not boss_active and not boss_done and not Story.busy and not GameState.has_flag("boss_" + bcfg.id) \
			and (not GameState.busy_evening or bcfg.get("after", false)):
		if (not bcfg.has("requires") or GameState.check(bcfg.requires)) and _passed(bcfg) and _visible_enemies() == 0 and wave_queue.is_empty():
			# stragglers that wandered off-screen leave the arena instead of blocking the fight
			for t in actors.duplicate():
				if t is Enemy and t.team == Actor.TEAM_ENEMY and not t.dead:
					remove_actor(t)
			active_waves.clear()
			boss_active = true
			Story.start_boss(self, bcfg)

## A wave has to end, whatever goes wrong: if nobody has won or lost anything for a long while (a man behind a crate, two in one
## corner), whoever is left of it starts afresh.
var patience := 2400
var _still_since := 0
var _still_sum := 0
func _watch_standstill() -> void:
	if ticks % 30 != 0:
		return
	var sum := int(player.hp) if player != null else 0
	if not active_waves.is_empty() and not Story.busy:
		for a in actors:
			if a is Enemy and a.wave_id != "" and not a.dead:
				sum += 100000 + int(a.hp)
	if active_waves.is_empty() or Story.busy or sum != _still_sum:
		_still_sum = sum
		_still_since = ticks
	elif ticks - _still_since >= patience:
		_still_since = ticks
		for a in actors:
			if a is Enemy and a.wave_id != "" and active_waves.has(a.wave_id):
				a.start_afresh()

## Has Nico crossed the line `at`? Streets are walked eastward; "from_east" is for those he enters from the other end.
func _passed(e: Dictionary) -> bool:
	var at := float(e.get("at", 0))
	return player.position.x <= at if e.get("from_east", false) else player.position.x >= at

## Starts a wave marked "manual" (or any other one) from a scene; wait for its end with `await room.wave_over(id)`.
func start_wave(wid: String) -> void:
	var wv := _wave_def(wid)
	if not wv.is_empty() and not active_waves.has(wid):
		waves_done.erase(wid)
		_start_wave(wv)

func wave_over(wid: String) -> void:
	while active_waves.has(wid) and is_inside_tree():
		await get_tree().physics_frame

## Whoever of this wave has not come in yet stays outside (the lift's door is shut). Returns how many that were.
func close_wave(wid: String) -> int:
	var before := wave_queue.size()
	wave_queue = wave_queue.filter(func(q): return q[2] != wid)
	var n := before - wave_queue.size()
	if wave_alive.has(wid):
		wave_alive[wid] = int(wave_alive[wid]) - n
		if active_waves.has(wid) and int(wave_alive[wid]) <= 0:
			_wave_complete(wid)
	return n

var fired_events: Dictionary = {}
func _update_events() -> void:
	if player == null or Story.busy or (world and (world.dialogue_active() or world.transitioning)):
		return      # (on the way out nothing begins: its flag would be set, and its words cut short, see Story._say)
	for ev in enc.get("events", []):
		var eid: String = ev.id
		if fired_events.has(eid) or (GameState.busy_evening and not ev.get("after", false)):
			continue      # (a call, a bout or a ride: whatever this street has to tell waits until it is over)
		if ev.has("requires") and not GameState.check(ev.requires):
			continue
		if ev.has("hide_if") and GameState.check(ev.hide_if):
			continue
		if not _passed(ev):
			continue
		if ev.get("calm", false) and (enemies_alive() > 0 or not wave_queue.is_empty()) \
				and (exits_locked or player.position.x < float(ev.get("no_later", INF))):
			continue      # a quiet scene waits until the fight around it is over, or until he is about to walk away from it ("no_later")
		fired_events[eid] = true
		Story.on_event(self, eid)
		return

func _start_wave(wv: Dictionary) -> void:
	active_waves[wv.id] = true
	wave_alive[wv.id] = 0
	if wv.get("lock", false):
		lock_exits(true, wv.get("lock_text", "Not until this fight is over!"))
	var from: String = wv.get("from", "auto")
	var delay := 0
	var list: Array = []
	for e in wv.get("enemies", []):
		if typeof(e) == TYPE_ARRAY:
			for i in int(e[1]):
				list.append({"id": e[0]})
		else:
			list.append(e)
	if _is_patrol(wv) and GameState.district_calm(district) == "thin" and list.size() >= 3:
		list.pop_back()    # the gang's streets are quieter once its boss is beaten
	if GameState.ng_cycle > 0:
		list = ngplus_wave(list)
	for i in list.size():
		var f := from
		if from == "auto" and wv.get("from_east", false):
			# a street walked westward: they come from the front as well, every third man from behind
			f = "left" if player.position.x > 200 else "right"
			if i % 3 == 2 and player.position.x < width - 220:
				f = "right"
		elif from == "auto":
			f = "right" if player.position.x < width - 200 else "left"
			if i % 3 == 2 and player.position.x > 220:
				f = "left"
		elif from == "both":
			f = "right" if i % 2 == 0 else "left"
		if typeof(list[i]) == TYPE_DICTIONARY and list[i].has("from"):
			f = str(list[i].from)    # a wave can place each fighter on a chosen side
		wave_queue.append([ticks + delay, list[i], wv.id, f])
		wave_alive[wv.id] = int(wave_alive[wv.id]) + 1
		delay += int(wv.get("gap", 0 if list[i].has("x") else 28))      # who has a place of his own stands there at once
	if wv.has("say"):
		world.toast(wv.say)
	if wv.has("crane"):
		_crane_begin(wv)

## New Game+ composition. Instead of one more copy of somebody already there, a wave gains the kind of
## fighter it is missing (a thrower, then a blocker to cover a thrower, then a flanker, then a heavy), so
## the same street asks a different question. From the second cycle one brawler also comes armed.
## Named quest fighters are never touched; the attacker cap and the on-screen cap are unchanged.
func ngplus_wave(list: Array) -> Array:
	var out: Array = list.duplicate(true)
	var gang := ""
	var kinds: Dictionary = {}
	for x in out:
		if typeof(x) != TYPE_DICTIONARY or x.has("name"):
			continue
		var parts: PackedStringArray = str(x.id).split("_")
		if parts.size() == 2 and Content.enemies.get("archetypes", {}).has(parts[1]):
			if gang == "":
				gang = parts[0]
			kinds[parts[1]] = int(kinds.get(parts[1], 0)) + 1
	if gang == "":
		return out
	var add := "heavy"
	if not kinds.has("thrower"):
		add = "thrower"
	elif not kinds.has("blocker"):
		add = "blocker"
	elif not kinds.has("flanker"):
		add = "flanker"
	if district in ["uptown", "boardwalk"] and not _room_uses("%s_%s" % [gang, add]):
		add = "brawler"        # these rooms carry six kinds of fighters at most: no sheet that is not loaded anyway
	var extra := {"id": "%s_%s" % [gang, add]}
	if out.all(func(x): return typeof(x) == TYPE_DICTIONARY and x.has("x")):
		for k in ["x", "y", "facing"]:
			if out[-1].has(k):
				extra[k] = out[-1][k]      # everybody steps in at the same door: so does he
	if add == "blocker" and kinds.has("thrower"):
		extra["protects"] = "%s_thrower" % gang
	out.append(extra)
	if GameState.ng_cycle >= int(Content.tune("ngplus", "arm_brawler_from_cycle", 2.0)):
		for x in out:
			if typeof(x) == TYPE_DICTIONARY and not x.has("name") and str(x.id) == "%s_brawler" % gang:
				x["id"] = "%s_weapon" % gang
				break
	return out

func _room_uses(id: String) -> bool:
	for wv in enc.get("waves", []):
		for e in wv.get("enemies", []):
			if str(e[0] if typeof(e) == TYPE_ARRAY else e.id) == id:
				return true
	return false

# A crane that keeps dropping crates on marked floor spots while a wave lasts. The spots are fixed and take
# turns, so it is machinery either side can use: bait a heavy onto a mark, or get caught on one yourself.
# Each drop leaves a crate behind to lift and throw.
func _crane_begin(wv: Dictionary) -> void:
	_crane_end()
	var c: Dictionary = wv.crane
	var zones: Array = []
	var marks: Array = []
	for z in c.get("zones", []):
		var p := clamp_ground(Vector2(float(z[0]), float(z[1])))
		zones.append(p)
		var m := CombatMarks.Zone.new()
		m.z_index = -14
		m.position = p
		m.look(CombatMarks.USE_COL, 24.0, 11.0, 0.25)
		add_child(m)
		marks.append(m)
	if zones.is_empty():
		return
	var every := int(float(c.get("every", 5.0)) * 60.0)
	crane = {"wave": wv.id, "zones": zones, "every": maxi(every, 150), "t": 100, "i": 0, "marks": marks}

func _crane_end() -> void:
	for m in crane.get("marks", []):
		if is_instance_valid(m):
			m.queue_free()
	crane = {}

func _update_crane() -> void:
	if crane.is_empty():
		return
	if not active_waves.has(crane.wave):
		_crane_end()
		return
	crane.t = int(crane.t) - 1
	var zones: Array = crane.zones
	var i: int = int(crane.i) % zones.size()
	var mark: CombatMarks.Zone = crane.marks[i]
	# the next spot pulses for the last second and a half before the drop
	for k in zones.size():
		var mk: CombatMarks.Zone = crane.marks[k]
		var hot: bool = k == i and int(crane.t) < 90
		mk.look(CombatMarks.DANGER_COL if hot else CombatMarks.USE_COL, 24.0, 11.0, (0.5 + 0.5 * sin(ticks * 0.5)) if hot else 0.25)
	if int(crane.t) == 72:
		# clear the crate left by the previous drop on this spot, so the marks never fill up with boxes
		for pr in props.duplicate():
			if pr.type == "crate" and pr.index >= 900 and not pr.broken and pr.position.distance_to(zones[i]) < 30.0:
				pr.break_open()
		drop_hazard_crate(zones[i], true)
	if int(crane.t) <= 0:
		crane.t = crane.every
		crane.i = i + 1
	if mark == null:
		return

func _spawn_wave_enemy(def: Dictionary, wid: String, from: String) -> void:
	var x: float
	var entering := true
	if def.has("x"):
		# already there and busy with something (a man nailing up a door), instead of walking in
		var o := def.duplicate()
		o["wave"] = wid
		var here := spawn_enemy(def.id, clamp_ground(Vector2(float(def.x), float(def.get("y", walk_top + 20.0)))), o)
		if def.has("facing"):
			here.facing = int(def.facing)
		return
	if from == "left":
		x = cam_left() - 24.0
		if x < 10.0:
			x = 10.0
	else:
		x = cam_right() + 24.0
		if x > width - 10.0:
			x = width - 10.0
	var y := free_y(x)
	if from == "back":
		x = clampf(player.position.x + randf_range(-140, 140), 20, width - 20)
		y = walk_top + 2
		entering = false
	var opts := def.duplicate()
	opts["wave"] = wid
	var e := spawn_enemy(def.id, clamp_ground(Vector2(x, y)) if not entering else Vector2(x, y), opts)
	e.entering = entering and not on_screen(e, 20)
	e.leash = true
	if def.has("protects"):
		e.set_meta("protects", str(def.protects))
	_link_bodyguards(wid)

## "drop": he jumps down from above, close to Nico. A shadow and falling dust show the spot first.
func _drop_in(def: Dictionary, wid: String, wait: int) -> void:
	var away := randf_range(55.0, 125.0) * (1.0 if randf() < 0.5 else -1.0)
	var x := player.position.x + away
	if x < edge_west() + 20.0 or x > edge_east() - 20.0:
		x = player.position.x - away
	var at := clamp_ground(Vector2(clampf(x, edge_west() + 20.0, edge_east() - 20.0), randf_range(walk_top + 14.0, walk_bot - 10.0)))
	dropping += 1
	Audio.sfx("creak" if Audio.has_sfx("creak") else "drop", -10.0, 0.1)
	var m := DropMark.put(self, at, wait)
	m.over.connect(func():
		dropping -= 1
		var o := def.duplicate()
		o["wave"] = wid
		var e := spawn_enemy(def.id, at, o)
		e.z = 130.0
		e.leash = true
		e.landing = true)

## Bodyguards ("protects": "<enemy id>" in a wave) cover a wave-mate: they hold the line between the
## player and that fighter. Linked as soon as both have arrived.
func _link_bodyguards(wid: String) -> void:
	for a in actors:
		if a is Enemy and a.wave_id == wid and a.has_meta("protects") and (a.protect == null or not is_instance_valid(a.protect)):
			for b in actors:
				if b is Enemy and b != a and b.wave_id == wid and not b.dead and b.enemy_id == str(a.get_meta("protects")):
					a.protect = b
					break

func is_patrol_wave(wid: String) -> bool:
	return _is_patrol(_wave_def(wid))

func lock_exits(on: bool, reason: String = "") -> void:
	exits_locked = on
	lock_reason = reason

## The street belongs to whatever runs in it (After.job): ACTION finds its offers, weapons, things to lift and people with
## "on_job", but no doors, neighbors, shops or buses, and every way out is shut except the sides named in `open`.
func close_street(open: Array = [], reason: String = "") -> void:
	closed = true
	looks = false
	ways = open
	closed_word = reason

func open_street() -> void:
	closed = false
	ways = []
	closed_word = ""

## What is said at this side (or "door"), as long as nobody gets out there; "" = the way is free.
func _shut(side: String) -> String:
	if exits_locked:
		return lock_reason if lock_reason != "" else "You can't leave yet!"
	if closed and not side in ways:
		return closed_word if closed_word != "" else Act4Part.short("lamp no way")
	return ""

## Whatever a call, a bout or a ride has set in this room is as usual again (After.over does this). What it has put into the picture
## it takes out itself, and night turns into day on black (Night.lift).
func at_rest() -> void:
	lock_exits(false)
	open_street()
	clear_arena()
	clear_lane_hazards()
	release_camera()
	withdraw()
	for t in things.duplicate():
		remove_thing(t)
	things.clear()
	token_gate = Callable()
	token_cap = -1
	warn_mult = 1.0
	dry = false
	hushed = false
	dark_brawl = 0.0
	returns = {}
	carry_rect = Rect2()
	carry_v = Vector2.ZERO
	if is_instance_valid(player):
		player.at_rest()

## Other people come. The sheets nobody here wears any more leave the memory, then those of `come` are unpacked, one a frame: behind a
## curtain or on black. Without it a long evening in one room keeps everybody it has ever seen, 5 to 9 MB each.
func change_cast(come: Array) -> void:
	for id in SpriteLib.sheets():
		if GameState.worn(str(id).trim_suffix("_hat")) != "":
			continue                             # with and without his hat (Actor.wear_hat)
		var s := SpriteLib.character(id)
		if not id in come and not actors.any(func(a): return is_instance_valid(a) and not a.is_queued_for_deletion() and is_same(a.sheet, s)):
			SpriteLib.forget_character(id)
	for id in come:
		SpriteLib.character(str(id))
		await get_tree().process_frame
		if not is_inside_tree():
			return

func on_enemy_defeated(e: Enemy) -> void:
	if e.counted or e.ally:
		return
	e.counted = true
	GameState.stats.defeated = int(GameState.stats.get("defeated", 0)) + 1
	var gained := GameState.add_xp(e.xp_reward)
	float_text(e.position + Vector2(0, -50), "+%d XP" % e.xp_reward, Color(0.29, 0.94, 0.94))
	if gained > 0 and world:
		world.on_level_up()
	var cash := randi_range(int(e.cash_range[0]), int(e.cash_range[1]))
	if cash > 0:
		spawn_cash(cash, e.position)
	for d in e.drops:
		if d.has("key"):
			spawn_key(d.key, e.position, d.get("persist", ""))
		elif d.has("weapon"):
			spawn_weapon_pickup(d.weapon, e.position, -1, 10.0)
		elif d.has("heal"):
			spawn_heal(int(d.heal), e.position)
	if e.wave_id != "" and wave_alive.has(e.wave_id):
		wave_alive[e.wave_id] = int(wave_alive[e.wave_id]) - 1
		if int(wave_alive[e.wave_id]) <= 0:
			_wave_complete(e.wave_id)
	if e.is_boss:
		_check_boss_done()
	Story.on_enemy_defeated(self, e)

func _wave_complete(wid: String) -> void:
	waves_done[wid] = true
	active_waves.erase(wid)
	var wv := _wave_def(wid)
	if crane.get("wave", "") == wid:
		_crane_end()
	GameState.wave_cleared(room_id, wid)
	if wv.get("lock", false):
		lock_exits(false)
		world.toast("The way is clear.")
	if wv.has("on_clear") or (Act4.owns(self) and Act4.wants("clear_" + wid)) or (After.owns(self) and After.wants("clear_" + wid)):
		Story.on_wave_clear(self, wid)

func _wave_def(wid: String) -> Dictionary:
	for wv in enc.get("waves", []):
		if wv.id == wid:
			return wv
	return {}

func _check_boss_done() -> void:
	for b in boss_actors:
		if is_instance_valid(b) and not b.dead and actors.has(b):
			return
	if boss_active and not boss_actors.is_empty() and boss_cfg.is_empty():
		# scripted fight (setback sergeant, Jett duel): the story coroutine handles the aftermath
		boss_active = false
		boss_actors.clear()
		world.boss_bar(null)
		return
	if boss_active and not boss_actors.is_empty():
		boss_active = false
		boss_done = true
		var ids: Array = []
		for b in boss_actors:
			if is_instance_valid(b):
				ids.append(b.boss_id)
		boss_actors.clear()
		for t in actors.duplicate():
			if t is Enemy and not t.is_boss and not t.ally and not t.dead and t.team == Actor.TEAM_ENEMY:
				t.hp = 0
				t.take_damage_and_react(hazard_actor, {"knockdown": true, "kb": 100, "launch": 120}, 0.0, 1 if t.position.x > player.position.x else -1, false)
		lock_exits(false)
		world.boss_bar(null)
		clear_arena()
		clear_lane_hazards()
		var cfg := boss_cfg
		boss_cfg = {}              # a scripted fight later in the same room must not end as this boss
		Story.boss_defeated(self, cfg, ids)

func begin_boss_fight(cfg: Dictionary, bosses: Array) -> void:
	boss_cfg = cfg
	boss_actors = bosses
	boss_active = true
	lock_exits(true, cfg.get("lock_text", "No running now!"))
	world.boss_bar(bosses)

func boss_summon(b: Boss, ids: Array, line: String) -> void:
	world.bark(b, line)
	var side := 1
	for id in ids:
		var x := cam_right() + 20 if side > 0 else cam_left() - 20
		var e := spawn_enemy(id, Vector2(clampf(x, edge_west() + 10, edge_east() - 10), randf_range(walk_top + 10, walk_bot - 10)), {})
		e.entering = true
		e.leash = true
		side = -side

func boss_retreat(b: Boss) -> void:
	Story.boss_retreat(self, b)

func rook_phase_two(b: Boss) -> void:
	Story.rook_phase_two(self, b)

func escort_down(n: NPC) -> void:
	Story.escort_down(self, n)

func on_player_damaged(_d: int) -> void:
	pass

# ---------------------------------------------------------------- work lights (Kowal's vault)
func setup_work_lights(xs: Array) -> void:
	if not work_lights.is_empty():
		return
	for x in xs:
		var wl := WorkLight.new()
		world_node.add_child(wl)
		wl.setup(self, Vector2(float(x), walk_top + 3.0))
		work_lights.append(wl)

func lit_lights() -> int:
	var n := 0
	for wl in work_lights:
		if wl.lit:
			n += 1
	return n

func nearest_light(p: Vector2, want_lit: bool, reach: float = INF) -> WorkLight:
	var best: WorkLight = null
	var best_d := reach
	for wl in work_lights:
		if wl.lit != want_lit:
			continue
		var d := absf(wl.position.x - p.x)
		if d < best_d:
			best_d = d
			best = wl
	return best

## The lights go out all but one (the one farthest from `from`), and from here on they can be fought over.
func begin_light_contest(from: Vector2) -> void:
	if work_lights.is_empty():
		return
	lights_contest = true
	var keep: WorkLight = null
	var far := -1.0
	for wl in work_lights:
		var d := absf(wl.position.x - from.x)
		if d > far:
			far = d
			keep = wl
	for wl in work_lights:
		wl.set_lit(wl == keep)
	Audio.sfx("metal_clang", -4.0)
	_apply_light_level(0.6)
	tutor_arm("lights")

func snuff_light(wl: WorkLight) -> void:
	if wl == null or not is_instance_valid(wl) or not wl.lit:
		return
	wl.set_lit(false)
	Audio.sfx("metal_clang", -3.0)
	spawn_debris("debris_glass", wl.position + Vector2(0, -40))
	world.toast("Kowal puts out a work light." if lit_lights() > 0 else "The vault goes dark.", UIKit.DANGER if lit_lights() == 0 else UIKit.CREAM)
	_apply_light_level(0.5)

func relight(wl: WorkLight) -> void:
	if wl == null or not is_instance_valid(wl) or wl.lit:
		return
	wl.set_lit(true)
	Audio.sfx("save", -2.0)
	float_text(wl.position + Vector2(0, -52), "Light on!", Color(1.0, 0.9, 0.6))
	tutor_event("relight")
	_apply_light_level(0.4)

func end_light_contest() -> void:
	lights_contest = false
	for wl in work_lights:
		wl.set_lit(true)
	if world and world.hud:
		world.hud.set_timer("")

## Room brightness follows the number of lights still on; the floor stays readable even with none.
func _apply_light_level(secs: float) -> void:
	if work_lights.is_empty() or vis == null:
		return
	var n := lit_lights()
	var total := work_lights.size()
	vis.set_darkness(1.0 if n >= total else lerpf(0.45, 0.88, float(n) / float(total)), secs)
	if lights_contest and world and world.hud:
		world.hud.set_timer("LIGHTS %d/%d" % [n, total])

## Arms a contextual tip the first time its situation comes up (no-op once seen, or on saves without tips).
func tutor_arm(id: String) -> void:
	if world and world.get("tutor") != null:
		world.tutor.arm(id)

## Reports a real gameplay event to the tips director (a block, a throw, a door...). Safe without a world.
func tutor_event(ev: String) -> void:
	match ev:
		"throw": Playtest.once("first_throw")
		"door": Playtest.once("first_door")
		"eat": Playtest.once("first_meal")
		"relight": Playtest.count("lights_on")
	if world and world.get("tutor") != null:
		world.tutor.notify(ev)

func on_player_defeated() -> void:
	if world:
		world.on_player_defeated()

# ---------------------------------------------------------------- exits, doors, context
func _check_exits() -> void:
	if transition_cd > 0 or player == null or player.dead or not player.control_enabled:
		return
	var ex: Dictionary = data.get("exits", {})
	var p := player.position
	_say_why_not(ex, p)
	var side := ""
	if p.x < 2.0 and player.vel.x < -1.0:
		side = "west"
	elif p.x > width - 2.0 and player.vel.x > 1.0:
		side = "east"
	elif p.y >= walk_bot - 0.5 and player.move_input.y > 0.5 and ex.has("south"):
		var s: Dictionary = ex.south
		if p.x >= float(s.x0) and p.x <= float(s.x1):
			side = "south"
	if side == "":
		return
	if not ex.has(side):
		player.position.x = clampf(p.x, 8, width - 8)
		return
	var e: Dictionary = ex[side]
	var why := _shut(side)
	if why != "":
		_bounce_back(why)
		return
	if e.has("requires") and not GameState.check(e.requires):
		_bounce_back(e.get("locked_text", "The way is blocked."))
		return
	transition_cd = 60
	world.change_room(e.to, e.spawn, true)

## A fight keeps him a step inside the street, so he never touches the exit. Whoever goes on walking against that edge for a moment
## is told why it holds, and then has quiet for a while.
var _push_t := 0
func _say_why_not(ex: Dictionary, p: Vector2) -> void:
	if _push_t < 0:
		_push_t += 1
		return
	var way := "west" if player.move_input.x < -0.5 else ("east" if player.move_input.x > 0.5 else "")
	var stop := 7.5 + player.half_w * 0.7
	var held: bool = way != "" and ex.has(way) and _shut(way) != "" and player.state in ["idle", "walk", "run"] \
			and (p.x <= stop if way == "west" else p.x >= width - stop)
	_push_t = _push_t + 1 if held else 0
	if _push_t >= 40:
		_push_t = -900
		world.toast(_shut(way))

func _bounce_back(msg: String) -> void:
	player.position.x = clampf(player.position.x, 10, width - 10)
	if player.position.y >= walk_bot - 0.5:
		player.position.y = walk_bot - 3
	player.vel = Vector2.ZERO
	if edge_msg_cd <= 0:
		edge_msg_cd = 90
		world.toast(msg)

func door_at(a: Actor) -> Dictionary:
	if a.position.y > walk_top + 16:
		return {}
	for d in data.get("doors", []):
		if absf(a.position.x - float(d.x)) <= 16 and not (d.has("hide_if") and GameState.check(d.hide_if)):
			return d
	return {}

func try_door(d: Dictionary) -> void:
	if transition_cd > 0 or d.is_empty():
		return
	if exits_locked or closed:
		_bounce_back(_shut("door"))
		return
	if d.has("requires") and not GameState.check(d.requires):
		if edge_msg_cd <= 0:
			edge_msg_cd = 90
			world.toast(d.get("locked_text", "It's locked."))
		return
	transition_cd = 60
	Audio.sfx("door")
	tutor_event("door")
	world.change_room(d.to, d.get("spawn", "south"), true)

## For a while ACTION means something else at a place: `word` stands on the touch button, `label` at the lower edge. It comes before
## people, doors and things, and it works with full hands. `at` is a place, or an actor whom it goes along with. The part that offered it
## takes it back with withdraw().
func offer(id: String, word: String, label: String, at: Variant, act: Callable, reach: Vector2 = Vector2(30, 20)) -> void:
	withdraw(id)
	offers.append({"id": id, "word": word, "label": label, "at": at, "act": act, "reach": reach})

func withdraw(id: String = "") -> void:
	offers = offers.filter(func(o): return id != "" and o.id != id)

func offer_for(p: Player) -> Dictionary:
	for o in offers:
		if o.at is Actor and not is_instance_valid(o.at):
			continue
		var at: Vector2 = o.at.position if o.at is Node2D else o.at
		if absf(at.x - p.position.x) <= o.reach.x and absf(at.y - p.position.y) <= o.reach.y:
			return o
	return {}

func find_context(p: Player) -> Dictionary:
	var here := offer_for(p)
	if not here.is_empty():
		return {"type": "offer", "offer": here, "label": here.label}
	var best: Dictionary = {}
	var best_d := INF
	var beside: NPC = null      # whoever walks with him is always near: every door, thing and neighbour comes first
	for n in npcs:
		if not is_instance_valid(n) or not n.talkable or n.dead or (closed and not n.on_job):
			continue
		var dx := absf(n.position.x - p.position.x)
		var dy := absf(n.position.y - p.position.y)
		var reach_y := 30.0 if n.mode == "behind_counter" else 16.0
		if n.mode == "beside":
			beside = n if dx < 40 and dy < 20 else beside
			continue
		if dx < 36 and dy < reach_y and dx + dy < best_d:
			best_d = dx + dy
			best = {"type": "npc", "node": n, "label": n.context_label()}
	if not best.is_empty():
		return best
	var d := door_at(p) if not closed else {}
	if not d.is_empty():
		return {"type": "door", "door": d, "label": "Enter " + d.get("label", "")}
	for pr in (props if not closed else props.filter(func(q): return looks and q.type == "look_spot")):
		if pr.type == "bus_stop" and absf(pr.position.x - p.position.x) < 26 and absf(pr.position.y - p.position.y) < 20:
			return {"type": "npc", "node": pr, "label": "Bus Stop"}
		if pr.can_use() and absf(pr.position.x - p.position.x) < pr.half_w + 16.0 and p.position.y - pr.position.y > -8.0 and p.position.y - pr.position.y < 26.0:
			return {"type": "npc", "node": pr, "label": pr.use_label if pr.use_label != "" else "Look"}
	if lights_contest:
		for wl in work_lights:
			if not wl.lit and absf(wl.position.x - p.position.x) < 24 and p.position.y - wl.position.y < 26:
				return {"type": "light", "node": wl, "label": "Switch on the work light"}
	for pk in pickups:
		if pk.kind != "weapon" or pk.collected or pk.z > 6:
			continue
		var dd: float = absf(pk.position.x - p.position.x) + absf(pk.position.y - p.position.y) * 1.5
		if absf(pk.position.x - p.position.x) < 22 and absf(pk.position.y - p.position.y) < 12 and dd < best_d:
			best_d = dd
			best = {"type": "pickup", "node": pk, "label": pk.label()}
	if not best.is_empty():
		return best
	for pr in props:
		if not pr.liftable or pr.broken:
			continue
		if absf(pr.position.x - p.position.x) < pr.half_w + 14 and p.position.y - pr.position.y > -6 and p.position.y - pr.position.y < 16:
			return {"type": "prop", "node": pr, "label": pr.label()}
	for e in actors:
		if e is Enemy and e.liftable and not e.dead and (e.state == "dizzy" or e.lying) and not e.is_boss:
			if absf(e.position.x - p.position.x) < 26 and absf(e.position.y - p.position.y) < 12:
				return {"type": "enemy", "node": e}
	return {"type": "npc", "node": beside, "label": beside.context_label()} if beside else {}

func talk_to(n: Node) -> void:
	if n is Prop and n.type == "bus_stop":
		world.open_bus()
		return
	if n is Prop:
		player.facing = 1 if n.position.x > player.position.x else -1
		Story.use_prop(self, n)
		return
	if n is NPC:
		var side := 1 if player.position.x > n.position.x else -1
		if n.rest_pose != "sit" and n.scripted_anim != "sit":      # whoever sits at a table stays turned to it
			n.facing = side
		player.facing = -side
		if n.rest_pose != "play":
			Story.talk(self, n)
			return
		n.scripted_anim = "stand"                                   # whoever plays the piano gets up for that
		await Story.talk(self, n)
		if is_instance_valid(n) and n.scripted_anim == "stand":
			n.scripted_anim = ""

# ---------------------------------------------------------------- acting
## Dialogue speakers who are somebody else in the room: Tess's radio voice is Tess when she is there to be seen, and
## Sergeant Mott fights under his enemy id.
const SPEAKS_AS := {"tess_radio": "tess", "mott": "sergeant"}

## True while a scene or a conversation runs: everybody who only stands, stands at ease.
func in_scene() -> bool:
	return cutscene or (world != null and world.has_method("dialogue_active") and world.dialogue_active())

## The person a dialogue line or a scene means by `id`: "nico" is the player, otherwise an NPC, a boss or an enemy with
## that id. A gang's line ("dogs", "grays" ...) belongs to the first of that gang still standing. Of two who fit equally
## well, the one still standing and the one on screen comes first.
## Null when nobody in the room fits (the narrator, a voice on the telephone).
func actor_for(id: String) -> Actor:
	if id == "" or id == "narrator":
		return null
	if id == "nico":
		return player
	id = SPEAKS_AS.get(id, id)
	var best: Actor = null
	var best_rank := 0
	for a in actors:
		if not is_instance_valid(a) or a == hazard_actor or a.state == "removed":
			continue
		var rank := 0
		if a is NPC:
			rank = 30 if a.npc_id == id else 0
		elif a is Enemy:
			if a.enemy_id == id or (a is Boss and a.boss_id == id):
				rank = 30
			elif a.enemy_id.begins_with(id + "_") and not a.dead:
				rank = 20
		if rank == 0 and a != player and a.char_id == id:
			rank = 10
		if rank > 0:
			rank += (0 if a.dead else 2) + (1 if on_screen(a, 0) else 0)
		if rank > best_rank:
			best_rank = rank
			best = a
	return best

var _speak_frame := -1
var _speak_who: Actor = null

## Whose line is being typed right now (null between lines). Worked out once per physics frame.
func speaking_actor() -> Actor:
	var f := Engine.get_physics_frames()
	if f != _speak_frame:
		_speak_frame = f
		var box: Variant = world.get("dialogue") if world else null
		_speak_who = actor_for(box.speaker) if box != null and box.is_talking() else null
	return _speak_who if is_instance_valid(_speak_who) else null

## How fast the speaker's hands go: an angry line is quicker, a sad one slower.
func talk_pace() -> float:
	var box: Variant = world.get("dialogue") if world else null
	match box.emotion if box != null else "":
		"angry", "surprised": return 1.45
		"sad", "tender": return 0.7
	return 1.0

# ---------------------------------------------------------------- staging
## What people do in a scene: act() puts somebody into a pose, pair_start() shows two people as one picture, and the acting
## notes of a dialogue line (direct) do both. A scene need not tidy up. Whatever begins during a cutscene ends with it, so a
## skipped one leaves nobody sitting in the street, hidden or missing. What begins while the player has control stays until
## act_end(): a conversation in between may change it, and afterwards it is as before. A player who is half of a couple has
## no control over himself meanwhile. Poses, seat heights and distances: tools/art2/chars/README.md.
var couple: Couple = null
var _leaving: Couple = null         # these two have let go and are still stepping apart
var _posed: Dictionary = {}         # actor -> {"pose", "live": begun while the player had control, "under": the live pose below it}
var _gestures: Dictionary = {}      # actor -> [pose, _posed entry] to go back to when the line on screen is over

## Gestures belong to the line of dialogue that asks for them. Every other pose stays until the next one.
const GESTURES := ["wave", "laugh", "shy", "look_up", "point_up", "cheer", "offer"]

## Puts somebody into a pose: room.act("tess", "sit"). who: a character id or the Actor. look: 1 right, -1 left, "nico"
## towards him, "-nico" with the back to him. The pose "" gives them back to themselves.
func act(who: Variant, pose: String, look: Variant = 0) -> Actor:
	if typeof(who) == TYPE_OBJECT and not is_instance_valid(who):
		return null
	var a: Actor = who if who is Actor else actor_for(str(who))
	if a == null:
		return null
	_part_from(a)
	var was: Dictionary = _posed.get(a, {})
	var under := ""
	if cutscene and not was.is_empty():
		under = was.under if not was.live else (was.pose if a.scripted_anim == was.pose else "")
	a.scripted_anim = pose
	_posed[a] = {"pose": pose, "live": not cutscene, "under": under}
	_gestures.erase(a)
	if look is String or look is StringName:
		var to := actor_for(str(look).trim_prefix("-"))
		if to != null and absf(to.position.x - a.position.x) > 0.5:
			a.facing = 1 if (to.position.x > a.position.x) != str(look).begins_with("-") else -1
	elif int(look) != 0:
		a.facing = signi(int(look))
	return a

## Ends every pose and the couple at once (only_scene: just those that began during a cutscene).
func act_end(only_scene: bool = false) -> void:
	_let_go()
	if couple and not (only_scene and couple.live):
		pair_end(true)
	elif couple and couple.live_pose != "":
		couple.show_pose(couple.live_pose)
		couple.live_pose = ""
	var stay := {}
	for a in _posed:
		if not is_instance_valid(a):
			continue
		var now: Dictionary = _posed[a]
		if only_scene and now.live:
			stay[a] = now
		elif a.scripted_anim == now.pose:      # somebody told to walk off meanwhile walks on
			a.scripted_anim = now.under if only_scene else ""
			if a.scripted_anim != "":
				stay[a] = {"pose": now.under, "live": true, "under": ""}
	_posed = stay
	_gestures.clear()

## Shows two people as one picture ("dance", "hug", "kiss", "shoulder", "forehead") half-way between them, or at `at` (a
## point on the ground). They should stand close already, 22 units apart (14 on a bench): the last bit is a quick step.
## Called again with the same two it only changes what they do. Whoever is on the left stays on the left. The two go where
## the couple goes, so move it as you like (position, walk_to). Null, and nobody is hidden, when one of them is not in the
## room or nobody has drawn the two.
func pair_start(id_a: String, id_b: String, pose: String, at: Vector2 = Vector2.INF) -> Couple:
	var a := actor_for(id_a)
	var b := actor_for(id_b)
	if a == null or b == null or a == b:
		return null
	if couple and couple.has(a) and couple.has(b):
		if at != Vector2.INF:
			couple.position = at
		if cutscene and couple.live and couple.live_pose == "":
			couple.live_pose = couple.scripted_anim
		couple.show_pose(pose)
		return couple
	pair_end(true)
	_let_go()
	if Couple.picture_of(a, b) == "":
		var c := a      # one picture serves both orders of the names
		a = b
		b = c
		if Couple.picture_of(a, b) == "":
			return null
	couple = Couple.new()
	couple.live = not cutscene
	couple.join(self, a, b, pose, at)
	add_actor(couple)
	if couple.has(player):
		_player_control()
	return couple

## Brings the two back: they step apart to the distance they had before (at_once: without the step).
func pair_end(at_once: bool = false) -> void:
	if couple == null:
		return
	_let_go()
	_leaving = couple
	couple = null
	if _leaving.has(player):
		_player_control()
	_leaving.part(at_once)

## However far apart they are, the two first walk up to each other (or to `at`): await room.pair_meet("nico", "tess", "hug").
func pair_meet(id_a: String, id_b: String, pose: String, at: Vector2 = Vector2.INF, speed: float = 60.0) -> Couple:
	var a := actor_for(id_a)
	var b := actor_for(id_b)
	if a == null or b == null or a == b:
		return null
	var mid := at if at != Vector2.INF else (a.position + b.position) * 0.5
	var gap := Vector2(-11.0 if a.position.x <= b.position.x else 11.0, 0.0)
	if a == player or b == player:
		player.control_enabled = false
	walk_to(a, mid + gap, speed)
	await walk_to(b, mid - gap, speed)
	while is_inside_tree() and is_instance_valid(a) and a.get_meta("cutscene_active", false):
		await get_tree().physics_frame
	if not is_inside_tree():
		return null
	var c: Couple = pair_start(id_a, id_b, pose, at) if is_instance_valid(a) and is_instance_valid(b) else null
	_player_control()
	return c

## The two walk hand in hand until the middle between them is at `to`: await room.walk_together("nico", "tess", Vector2(480, 290)).
## Whoever is ahead leads. Without await they talk on the way; for a gesture they stop, and walk on after it. When they are
## there they stand hand in hand, until the next pose or the end of the scene. Mind the way: they do not walk round things.
func walk_together(id_a: String, id_b: String, to: Vector2, speed: float = 45.0) -> void:
	var a := actor_for(id_a)
	var b := actor_for(id_b)
	if a == null or b == null or a == b:
		return
	_part_from(a)
	_part_from(b)
	var mid := (a.position + b.position) * 0.5
	var dir := 1 if to.x >= mid.x else -1
	var ahead := a if (a.position.x - b.position.x) * dir >= 0.0 else b
	var behind := b if ahead == a else a
	var hand := Vector2(11.0 * dir, 0.0)
	if a == player or b == player:
		player.control_enabled = false
	if ahead.position.distance_to(mid + hand) > 5.0:
		walk_to(ahead, mid + hand, 60.0)
		await walk_to(behind, mid - hand, 60.0)
		while is_inside_tree() and is_instance_valid(ahead) and ahead.get_meta("cutscene_active", false):
			await get_tree().physics_frame
	if is_instance_valid(ahead) and is_instance_valid(behind):
		act(ahead, "stroll_hold_back", dir)
		act(behind, "stroll_hold", dir)
	var way := to - mid
	var gone := 0.0
	var reach := 0.0      # the first few ticks also bring the hands together
	while is_inside_tree() and is_instance_valid(ahead) and is_instance_valid(behind) and gone < way.length():
		if ahead.scripted_anim == "stroll_hold_back" and behind.scripted_anim == "stroll_hold":
			gone = minf(gone + maxf(speed, 5.0) / 60.0, way.length())
			reach = minf(reach + 0.1, 1.0)
			var at := mid + way.normalized() * gone
			ahead.position = ahead.position.lerp(at + hand, reach)
			behind.position = behind.position.lerp(at - hand, reach)
		elif not _gestures.has(ahead) and not _gestures.has(behind):
			break      # somebody has let go
		await get_tree().physics_frame
	_player_control()

func _part_from(a: Actor) -> void:
	if couple and couple.has(a):
		pair_end(true)
	if is_instance_valid(_leaving) and _leaving.has(a):
		_let_go()

func _let_go() -> void:
	if is_instance_valid(_leaving) and not _leaving.is_queued_for_deletion():
		_leaving.part(true)
	_leaving = null

## The acting notes of the dialogue line that has just come up, "act" in the fourth part of a line in dialogue.json:
##   ["tess", "happy", "Ha... Nico, that's terrible.", {"act": {"tess": "laugh"}}]
## A pose alone, or [pose, look] as in act(). Two names with a plus are a couple: {"nico+tess": "kiss"}, or
## ["shoulder", x] with the middle of the picture at x; {"nico+tess": ""} lets them go again. A line without notes, and the
## end of the conversation, end the gestures of the line before.
func direct(notes: Dictionary) -> void:
	for a in _gestures:
		if is_instance_valid(a) and _posed.has(a) and a.scripted_anim == _posed[a].pose:
			a.scripted_anim = _gestures[a][0]
			if _gestures[a][1] == null:
				_posed.erase(a)
			else:
				_posed[a] = _gestures[a][1]
	_gestures.clear()
	for who in notes:
		var note: Array = notes[who] if notes[who] is Array else [notes[who]]
		var pose := str(note[0])
		var names := str(who).split("+")
		if names.size() == 2:
			if pose == "":
				pair_end()
				continue
			var at := Vector2.INF
			var one := actor_for(names[0])
			if note.size() > 1 and one != null:
				at = Vector2(float(note[1]), float(note[2]) if note.size() > 2 else one.position.y)
			pair_start(names[0], names[1], pose, at)
			continue
		var a := actor_for(str(who))
		if a == null:
			continue
		var before := [a.scripted_anim, _posed.get(a)]
		act(a, pose, note[1] if note.size() > 1 else 0)
		if pose in GESTURES:
			_gestures[a] = before

# ---------------------------------------------------------------- cutscene helpers
func set_cutscene(on: bool) -> void:
	cutscene = on
	if not on:
		act_end(true)
	dress_player()
	_player_control()

## The hat he has chosen (GameState.after.wear.nico). Whoever has something to tell him gets his face: in a scene he takes it off,
## and he leaves it off on the evenings that belong to Tess.
var hats_on := false             # ... unless the scene is about the hat
func dress_player() -> void:
	if not is_instance_valid(player):      # a scene that ends when its room is already being left
		return
	var was := player.hat
	var evening := GameState.quiet_streets() and not GameState.busy_evening      # their own, in Act IV: also while they only stroll
	player.wear_hat("" if (cutscene or evening) and not hats_on else str(GameState.worn("nico")))
	if was != "" and player.hat == "":
		Audio.sfx("cloth", -10.0)
	var dog := find_npc("biscuit")
	if dog != null:
		dog.wear_hat(str(GameState.worn("biscuit")), 0.62)

## The player has control over himself while no scene runs and he is not half of a couple's picture.
func _player_control() -> void:
	if not is_instance_valid(player):
		return
	player.control_enabled = not cutscene and not (couple != null and couple.has(player))
	if player.control_enabled:
		player.lock_input(8)
	else:
		player.vel = Vector2.ZERO
		if player.state in ["walk", "run", "guard"]:
			player.set_state("idle")

func walk_to(a: Actor, target: Vector2, speed: float = 70.0) -> void:
	# whoever is told to walk lets go and gets up first; only a stroll can be walked in
	_part_from(a)
	if a.scripted_anim != "" and not a is Couple and float(SpriteLib.anim_def(a.sheet, a.scripted_anim).get("stride", 0.0)) <= 0.0:
		a.scripted_anim = ""
	a.set_meta("cutscene_active", true)
	a.frozen = false
	var guard := 0
	var patience := maxi(600, int(a.position.distance_to(target) / maxf(speed, 1.0) * 120.0))      # a long slow stroll takes its time
	var stuck := 0                # ticks on the spot, against something that stands there
	var stops: Array = []         # the way round it
	var asked := false
	while is_instance_valid(a) and a.position.distance_to(target) > 3.0 and guard < patience:
		if not stops.is_empty() and a.position.distance_to(stops[0]) <= 3.0:
			stops.pop_front()
		var to: Vector2 = target if stops.is_empty() else stops[0]
		var d := (to - a.position).normalized()
		a.vel = Vector2(d.x * speed, d.y * speed * 0.7)
		# two who stroll hand in hand keep the same pace: the player brakes harder than a neighbour, which would part them
		a.led = a.vel if Actor.STROLL_REST.has(a.scripted_anim) else Vector2.ZERO
		if absf(d.x) > 0.1:
			a.facing = 1 if d.x > 0 else -1
		if a.state == "idle":
			a.set_state("walk")
		var was := a.position
		await get_tree().physics_frame
		if not is_inside_tree():      # the street has gone while they were on their way
			return
		if get_tree().paused:
			continue
		guard += 1
		stuck = stuck + 1 if is_instance_valid(a) and a.state in ["walk", "run"] and a.position.distance_to(was) < 0.02 else 0
		if stuck > 20:
			stuck = 0
			stops = way_round(a.position, target) if not asked else []
			asked = true
			if stops.is_empty():          # no way there: whoever waits for them has waited long enough
				break
	if is_instance_valid(a):
		a.vel = Vector2.ZERO
		a.led = Vector2.ZERO
		a.set_state("idle")
		a.set_meta("cutscene_active", false)
		if a != player and cutscene:
			a.frozen = true

## True when somebody can walk straight from one place to the other.
func free_way(from: Vector2, to: Vector2, half: float = 9.0) -> bool:
	for i in range(1, 41):
		if point_blocked(from.lerp(to, i / 40.0), half):
			return false
	return true

## The stops on the way round whatever stands between them: sideways out from behind it if need be, then up or down, then along. Empty = none.
func way_round(from: Vector2, to: Vector2) -> Array:
	for out in [0, 16, -16, 32, -32, 48, -48, 64, -64, 96, -96]:
		var x: float = from.x + out
		if x < 14.0 or x > width - 14.0:
			continue
		for y in [to.y, 262.0, 274.0, 286.0]:
			var way := [from, Vector2(x, from.y), Vector2(x, y), Vector2(to.x, y), to]
			if range(4).all(func(i): return free_way(way[i], way[i + 1], 6.5)):      # (they may stand right beside it: no wider than they are)
				return way.slice(1, 4)
	return []

## Holds the camera on x; with a zoom above 0 it also moves in or out to that zoom (and stays there until release_camera).
## `level` = the height it looks at then (the middle of the picture); without it the street keeps its lower edge.
func focus_camera(x: float, zoom: float = 0.0, level: float = -1.0) -> void:
	cam_focus = x
	cam_zoom = zoom
	cam_level = level

func release_camera() -> void:
	cam_focus = -1.0
	cam_zoom = 0.0
	cam_level = -1.0

## Takes away every mark on the ground before it strikes (a phase ends, a conversation begins).
func clear_lane_hazards() -> void:
	for h in lane_hazards.duplicate():
		if is_instance_valid(h):
			h.cancel()

## A screen taller than the pictures (4:3 without touch buttons) has a plain strip above and below them. A hill far away or a flower
## tub in the foreground may be higher than the picture: what sticks out stays hidden.
class PictureEdges extends Node2D:
	const FAR := 1000.0
	var width := 0.0

	func _draw() -> void:
		var plain: Color = ProjectSettings.get_setting("rendering/environment/defaults/default_clear_color")
		draw_rect(Rect2(-FAR, PICTURE_TOP - FAR, width + 2.0 * FAR, FAR), plain)
		draw_rect(Rect2(-FAR, PICTURE_END, width + 2.0 * FAR, FAR), plain)

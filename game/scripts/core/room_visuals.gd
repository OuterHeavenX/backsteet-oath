class_name RoomVisuals
extends Node
## v2 room presentation (docs/visual/ASSET_CONTRACT_V2.md §2): parallax layers, foreground framing with fade,
## an authored lightmap, additive glows with flicker, rim-light queries, cast-shadow and reflection data, and
## ambient emitters. Purely visual: nothing here touches collision or gameplay state.

const ADD_MAT_KEY := "add"
const AMBIENT_TYPES := ["steam", "drip", "smoke", "sparks", "paper", "leaves", "pigeons", "water_shimmer", "fan",
	"dust_motes", "embers"]

## room.json "art": 3 marks scenery made by tools/scenery (its README.md describes the format): the light is part of the picture, so lamps
## in the game only lay a soft veil over it (it can brighten but never burn out), props come lit by their own room, and every
## layer, foreground piece and moving part brings its own density.
const BAKED := 3

var room: Node2D
var v2 := false
var art := 2
var mood := ""                 # which of the room's complete pictures is on screen ("" = the main one, else a folder of its own)
var moods: Array = []          # room.json "moods": [{name, requires, unless}], the last one that fits the story is shown
static var asked: Dictionary = {}      # room id -> mood ("" = the main one): what a ride wants whatever the story says; After.over() forgets it
var _roots: Array = []         # the room's own holders [background, glows behind, glows in front, foreground]
var _fading: Array = []        # [{nodes, t, secs}] the picture that is giving way to another
var prop_art: Dictionary = {}  # index in rooms.json -> {file, x, y, density}: the prop as this room's light shows it
var gated: Array = []          # [{node, gate, on, soft, late, name}] everything that comes and goes with the story (refresh_state)
var dir := ""
var layers: Array = []        # [{node: Node2D, parallax: float, repeat: bool, spr: Sprite2D, w_tx: float}]
var fg: Array = []            # [{spr: Sprite2D, x, y, parallax, fade, alpha}]
var glows: Array = []         # [{spr, x, y, r, color, energy, flicker, phase, front}]
var light_img: Image
var light_cell := 8.0
var rim_default := {"color": Color(1.0, 0.8, 0.6), "dir": Vector2(-1.0, -0.35).normalized(), "strength": 0.0}
var cast_shadow := {}
var reflects: Array = []      # [{rect: Rect2, alpha: float}]
var ambient_nodes: Array = []
var t := 0.0
var pools: Array = []          # light on the ground that is not in the picture (strings of lights): [x, y, reach, color, energy]
var darkness := 1.0          # scene light multiplier (boss "lights out"); 1 = normal
var _dark_target := 1.0
var _dark_speed := 1.0
var bg_root_ref: Node2D        # holders of the present picture, inside _roots
var glow_back_ref: Node2D
var glow_front_ref: Node2D
var life: RoomLife
var fg_root_ref: Node2D
var _rim_off := false          # PerfDebug "rim" (profiling only)
static var _add_mat: CanvasItemMaterial
static var _veil_mat: CanvasItemMaterial

static func has_v2(room_id: String) -> bool:
	return FileAccess.file_exists("res://assets/bg2/%s/room.json" % room_id)

static func add_material() -> CanvasItemMaterial:
	if _add_mat == null:
		_add_mat = CanvasItemMaterial.new()
		_add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return _add_mat

## Colours arrive multiplied by their strength: result = light + picture * (1 - light), a "screen" that cannot burn out.
static func veil_material() -> CanvasItemMaterial:
	if _veil_mat == null:
		_veil_mat = CanvasItemMaterial.new()
		_veil_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	return _veil_mat

## A round light of radius `rad`, unlit until paint_glow gives it a colour.
func new_glow(rad: float) -> Sprite2D:
	var g := Sprite2D.new()
	var veil := art >= BAKED
	g.texture = SpriteLib.tex("res://assets/fx2/glow_soft_premul.png" if veil else "res://assets/fx2/glow_soft.png")
	if g.texture == null:
		g.texture = _fallback_glow()
	g.material = veil_material() if veil else add_material()
	g.scale = Vector2.ONE * (2.0 * rad / g.texture.get_width())
	return g

func paint_glow(g: Sprite2D, c: Color, energy: float) -> void:
	if art >= BAKED:
		g.modulate = Color(c.r * energy, c.g * energy, c.b * energy, maxf(c.r, maxf(c.g, c.b)) * energy)
	else:
		g.modulate = Color(c.r, c.g, c.b, energy)

func build(r: Node2D, bg_root: Node2D, glow_back: Node2D, glow_front: Node2D, fg_root: Node2D) -> bool:
	room = r
	_roots = [bg_root, glow_back, glow_front, fg_root]
	dir = "res://assets/bg2/%s/" % room.room_id
	var meta = JSON.parse_string(FileAccess.get_file_as_string(dir + "room.json")) if has_v2(room.room_id) else null
	if typeof(meta) != TYPE_DICTIONARY:
		return false
	moods = meta.get("moods", [])
	mood = _pick_mood()
	if mood != "":
		meta = _mood_meta(mood)
	v2 = true
	follows = not (str(room.district) in ["boardwalk", "uptown"] or room.room_id == "oq_kettle")
	_build_picture(meta)
	return true

## The room as it looks at this point of the story: the last mood whose condition holds and whose pictures exist.
func _pick_mood() -> String:
	var res := ""
	var want = asked.get(str(room.room_id))
	if want is String and (want == "" or FileAccess.file_exists("res://assets/bg2/%s/%s/room.json" % [room.room_id, want])):
		return want
	for m in moods:
		if _visible_by_state(m) and FileAccess.file_exists("res://assets/bg2/%s/%s/room.json" % [room.room_id, m.name]):
			res = str(m.name)
	return res

func _mood_meta(m: String) -> Dictionary:
	dir = "res://assets/bg2/%s/" % room.room_id + (m + "/" if m != "" else "")
	return JSON.parse_string(FileAccess.get_file_as_string(dir + "room.json"))

## Loads the pictures of a mood ahead of time, one a frame, so the change itself does not stall (call it when the scene before it starts).
func warm_mood(m: String) -> void:
	var folder := "res://assets/bg2/%s/%s" % [room.room_id, m + "/" if m != "" else ""]
	if not FileAccess.file_exists(folder + "room.json"):
		return
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder + "room.json"))
	for L in meta.get("layers", []):
		if not _visible_by_state(L):
			continue
		for f in L.get("files", []):
			SpriteLib.tex("res://assets/bg2/" + str(f).substr(3) if str(f).begins_with("../") else folder + str(f))
			await get_tree().process_frame
			if not is_inside_tree():
				return

## Another picture of the whole room takes over (night falls, the lights of the fair come on): it appears under the old one, which
## fades away in `secs`. Lights that follow somebody stay; props and people pick up the new light at once.
func _change_mood(m: String, secs: float) -> void:
	var was := dir
	var group := CanvasGroup.new()         # the old picture fades as one, or its skyline would shine through its walls
	_roots[0].add_child(group)
	bg_root_ref.reparent(group)
	var old: Array = [group, glow_back_ref, glow_front_ref, fg_root_ref]
	for G in glows:
		if G.has("follow"):
			(G.spr as Node).reparent(_roots[1 if G.get("ground", false) else 2])
	glows = glows.filter(func(G): return G.has("follow"))
	if life:
		life.leave()
	_fading.append({"nodes": old, "layers": layers, "t": 0.0, "secs": maxf(secs, 0.01)})
	layers = []
	fg = []
	gated = []
	reflects = []
	ambient_nodes = []
	light_img = null
	cast_shadow = {}
	rim_default = {"color": Color(1.0, 0.8, 0.6), "dir": Vector2(-1.0, -0.35).normalized(), "strength": 0.0}
	mood = m
	_build_picture(_mood_meta(m))
	for i in 4:
		if is_instance_valid(_roots[i]):
			_roots[i].move_child(old[i], -1)
	SpriteLib.forget(was)
	for p in room.props:
		if is_instance_valid(p):
			p.new_light()

func _build_picture(meta: Dictionary) -> void:
	var own: Array = []
	for holder in _roots:
		var n := Node2D.new()
		holder.add_child(n)
		own.append(n)
	bg_root_ref = own[0]
	glow_back_ref = own[1]
	glow_front_ref = own[2]
	fg_root_ref = own[3]
	var bg_root: Node2D = own[0]
	var glow_back: Node2D = own[1]
	var glow_front: Node2D = own[2]
	var fg_root: Node2D = own[3]
	_shade_roots()
	art = int(meta.get("art", 2))
	prop_art = meta.get("props", {})
	var dens := float(meta.get("density", 2))
	for L in meta.get("layers", []):
		if PerfDebug.off("parallax") and str(L.get("name", "")) != "base":
			continue
		var node := Node2D.new()
		bg_root.add_child(node)
		var par := float(L.get("parallax", 1.0))
		var rep := bool(L.get("repeat", false))
		var entry := {"node": node, "parallax": par, "repeat": rep, "spr": null, "w_tx": 0.0, "y": float(L.get("y", 0)), "name": str(L.get("name", "")),
			"scroll": float(L.get("scroll", 0.0))}    # world units a second the layer slides on its own (a tunnel past a moving train)
		add_gate(node, L, true)      # story-gated art is built hidden, so it can change while the room is on screen
		var ld := float(L.get("density", dens))
		var sc := 1.0 / ld
		var x_tx := float(L.get("x", 0.0)) * ld
		for f in L.get("files", []):
			var tex := SpriteLib.tex(_path(str(f)))
			if tex == null:
				continue
			var s := Sprite2D.new()
			s.texture = tex
			s.centered = false
			s.scale = Vector2(sc, sc)
			if rep:
				s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
				s.region_enabled = true
				entry.spr = s
				entry.w_tx = float(tex.get_width())
			s.position = Vector2(x_tx * sc, float(L.get("y", 0)))
			x_tx += tex.get_width()
			node.add_child(s)
		layers.append(entry)
	for F in meta.get("fg", []):
		if PerfDebug.off("fg"):
			continue
		var tex2 := SpriteLib.tex(_path(str(F.get("file", ""))))
		if tex2 == null:
			continue
		var s2 := Sprite2D.new()
		s2.texture = tex2
		s2.centered = false
		var fsc := 1.0 / float(F.get("density", dens))
		s2.scale = Vector2(fsc, fsc)
		s2.offset = Vector2(-tex2.get_width() / 2.0, -tex2.get_height())
		fg_root.add_child(s2)
		add_gate(s2, F)
		fg.append({"spr": s2, "x": float(F.get("x", 0)), "y": float(F.get("y", 360)), "parallax": float(F.get("parallax", 1.2)),
			"fade": bool(F.get("fade", true)), "alpha": 1.0, "w": tex2.get_width() * fsc, "h": tex2.get_height() * fsc})
	var lm: Dictionary = meta.get("lightmap", {})
	if lm.has("file") and not PerfDebug.off("lightmap"):
		var ltex := SpriteLib.tex(_path(str(lm.file)))
		if ltex:
			light_img = ltex.get_image()
			if light_img and light_img.is_compressed():
				light_img.decompress()
			light_cell = float(lm.get("cell", 8))
	var rim: Dictionary = meta.get("rim", {})
	_rim_off = PerfDebug.off("rim")
	if not rim.is_empty() and not _rim_off:
		var d: Array = rim.get("dir", [-1, -0.35])
		rim_default = {"color": Color(str(rim.get("color", "#ffd0a0"))), "dir": Vector2(d[0], d[1]).normalized(),
			"strength": float(rim.get("strength", 0.4))}
	var cs: Dictionary = meta.get("cast_shadow", {})
	if not cs.is_empty() and not PerfDebug.off("cast"):
		var cd: Array = cs.get("dir", [0.55, 0.22])
		cast_shadow = {"dir": Vector2(cd[0], cd[1]), "alpha": float(cs.get("alpha", 0.22))}
	for R in (meta.get("reflect", []) if not PerfDebug.off("reflect") else []):
		var rr: Array = R.get("rect", [0, 0, 0, 0])
		reflects.append({"rect": Rect2(rr[0], rr[1], rr[2], rr[3]), "alpha": float(R.get("alpha", 0.18)), "gate": R})
	for G in (meta.get("glows", []) if not PerfDebug.off("glows") else []):
		var rad := float(G.get("r", 40))
		var g := new_glow(rad)
		g.position = Vector2(float(G.get("x", 0)), float(G.get("y", 0)))
		var col := Color(str(G.get("color", "#ffcc80")))
		var front := bool(G.get("front", false))
		var en := float(G.get("energy", 0.5))
		if front:
			en = minf(en, 0.25)
		(glow_front if front else glow_back).add_child(g)
		add_gate(g, G)
		# rim = how strongly this lamp lights the edges of people near it (baked rooms: their glows are weaker than their lamps)
		glows.append({"spr": g, "x": g.position.x, "y": g.position.y, "r": rad, "color": col, "energy": en,
			"rim": float(G.get("rim", en)), "link": str(G.get("link", "")),
			"flicker": str(G.get("flicker", "none")), "phase": randf() * 10.0, "front": front, "off_t": 0.0})
	if Settings.effects_full() and not PerfDebug.off("ambient"):
		for A in meta.get("ambient", []):
			var p := _make_ambient(A, glow_back, glow_front)
			if p:
				add_gate(p, A)
	life = RoomLife.new()
	room.add_child(life)
	life.build(self, meta, bg_root, fg_root)

## Optional story-state gating for layers/fg sprites ("requires" / "unless" use GameState.check syntax).
func _visible_by_state(e: Dictionary) -> bool:
	if e.has("requires") and not GameState.check(e.requires):
		return false
	if e.has("unless") and GameState.check(e.unless):
		return false
	return true

## Lets the story show or hide a node: `e` carries "requires" / "unless". soft: it fades when the picture follows the story by itself.
func add_gate(node: CanvasItem, e: Dictionary, soft: bool = false) -> void:
	if e.has("requires") or e.has("unless"):
		var g := {"node": node, "gate": e, "on": _visible_by_state(e), "soft": soft, "late": 0.0, "name": str(e.get("name", e.get("link", "")))}      # (a glow goes with its lamp)
		gated.append(g)
		_set_shown(node, g.on)

func _set_shown(node: CanvasItem, on: bool) -> void:
	node.visible = on
	if node is CPUParticles2D:
		(node as CPUParticles2D).emitting = on

## Re-checks everything story-gated against the current state, for art that changes while the player is in the room
## (Kiki finishing her mural). A room built later reads the same conditions, so the two always agree.
## When another complete picture of the room is due (moods), it fades in over `secs`.
## This mood from now on, whatever the story says ("" = the main picture): for this visit and every one until After.over() forgets it.
func set_mood(m: String, secs: float = 0.9) -> void:
	asked[str(room.room_id)] = m
	refresh_state(secs)

func refresh_state(secs: float = 0.9) -> void:
	var m := _pick_mood()
	if m != mood:
		_change_mood(m, secs)
		return
	for g in gated:
		if is_instance_valid(g.node):
			_switch(g, _visible_by_state(g.gate), false)

func _switch(g: Dictionary, on: bool, soft: bool) -> void:
	var n: CanvasItem = g.node
	if g.has("tween") and (g.tween as Tween).is_valid():
		(g.tween as Tween).kill()
		n.modulate.a = 1.0
	g.on = on
	g.late = 0.0
	if not soft:
		_set_shown(n, on)
		return
	var tw := n.create_tween()           # what comes fades in over what goes; what goes leaves after that
	g.tween = tw
	if on:
		n.modulate.a = 0.0
		n.visible = true
		tw.tween_property(n, "modulate:a", 1.0, 0.6)
	else:
		tw.tween_interval(0.6)
		tw.tween_property(n, "modulate:a", 0.0, 0.4)
		tw.tween_callback(func(): n.visible = false; n.modulate.a = 1.0)

## Shows (or hides) a story state of the picture by name before its condition holds: the cell stands open while they talk in front of it.
## From the moment the condition agrees the state follows it again: show_state(id, false) before the flag is set keeps a thing out of the
## picture until the scene brings it. `at_once` = without the slow change.
func show_state(id: String, on: bool = true, at_once: bool = false) -> void:
	for g in gated:
		if g.name == id and is_instance_valid(g.node):
			if bool(g.on) != on:
				_switch(g, on, bool(g.soft) and not at_once)
			g.early = true

const FOLLOW_AFTER := 1.0
var follows := false           # the picture of this room follows the story by itself (the rooms of Act IV have scenes with their own timing)
var _look_in := 0.0

## The picture follows the story while Nico stands in the room: a second after Otto is down the shutter of his yard is up. Scenes that know the
## moment better call refresh_state() or show_state() themselves. What hangs on a stage of the story, or is marked "entry", waits for the next
## visit: a chapter ends, but nobody repairs a wrecked shop or paints the lines of a ball court while he looks on.
func _follow(dt: float) -> void:
	_look_in -= dt
	if _look_in > 0.0:
		return
	_look_in = 0.25
	for g in gated:
		if not is_instance_valid(g.node):
			continue
		if _visible_by_state(g.gate) == bool(g.on):
			g.late = 0.0
			g.early = false
			continue
		if g.get("early", false) or _waits(g.gate):
			continue
		g.late += 0.25
		# glows, smoke and small moving things come when the picture they belong to has nearly faded in
		if g.late >= FOLLOW_AFTER + (0.0 if g.soft or g.on else 0.5):
			_switch(g, not bool(g.on), bool(g.soft))

static func _waits(e: Dictionary) -> bool:
	return bool(e.get("entry", false)) or "stage" in str(e.get("requires", "")) + str(e.get("unless", ""))

func _path(f: String) -> String:
	if f.begins_with("res://"):
		return f
	if f.begins_with("../"):
		return "res://assets/bg2/" + f.substr(3)
	return dir + f

static var _glow_fb: Texture2D
static func _fallback_glow() -> Texture2D:
	if _glow_fb:
		return _glow_fb
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5)
	gt.fill_to = Vector2(1.0, 0.5)
	gt.width = 128
	gt.height = 128
	_glow_fb = gt
	return gt

# ------------------------------------------------------------------ per-frame
func update(cam_left: float, view_w: float, actors: Array, dt: float) -> void:
	if not v2:
		return
	t += dt
	if follows:
		_follow(dt)
	if life:
		life.update(cam_left, view_w, dt)
	for F in _fading:
		F.t += dt
		var a := 1.0 - smoothstep(0.0, 1.0, float(F.t) / float(F.secs))
		for n in F.nodes:
			if n is CanvasGroup:
				(n as Node2D).self_modulate.a = a
			else:
				(n as Node2D).modulate.a = a
			if a <= 0.0:
				(n as Node2D).queue_free()
	_fading = _fading.filter(func(F): return float(F.t) < float(F.secs))
	if darkness != _dark_target:
		darkness = move_toward(darkness, _dark_target, dt / maxf(_dark_speed, 0.01))
		_shade_roots()
		for pr in room.props:
			if is_instance_valid(pr):
				pr.modulate = prop_light(pr)
	for G in glows:
		if G.has("follow"):
			var f = G.follow
			if is_instance_valid(f) and not f.dead:
				G.x = f.position.x + float(G.off.x) * float(f.facing)
				G.y = f.position.y + float(G.off.y) - f.z
				(G.spr as Sprite2D).position = Vector2(G.x, G.y)
			else:
				(G.spr as Sprite2D).visible = false
	var cam_c := cam_left + view_w * 0.5
	_run_rise(dt)
	for L in layers:
		_place_layer(L, cam_left, view_w)
	for F in _fading:
		for L in F.layers:
			_place_layer(L, cam_left, view_w)
	for F in fg:
		var s2: Sprite2D = F.spr
		var x: float = cam_c + (float(F.x) - cam_c) * float(F.parallax)
		s2.position = Vector2(x, float(F.y))
		var target := 1.0
		if F.fade:
			var rect := Rect2(x - float(F.w) / 2.0, float(F.y) - float(F.h), float(F.w), float(F.h))
			for a in actors:
				if not is_instance_valid(a) or a.state == "removed":
					continue
				var ar := Rect2(a.position.x - 14.0, a.position.y - a.height - a.z - 4.0, 28.0, a.height + 6.0)
				if rect.intersects(ar):
					target = 0.3
					break
		F.alpha = move_toward(float(F.alpha), target, dt * 4.0)
		s2.modulate.a = F.alpha
	for G in glows:
		var k := 1.0
		match str(G.flicker):
			"neon":
				k = 0.94 + 0.06 * sin(t * 47.0 + G.phase)
				if G.off_t > 0.0:
					G.off_t -= dt
					k = 0.25
				elif randf() < dt * 0.12:
					G.off_t = randf_range(0.04, 0.14)
			"flame":
				k = 0.86 + 0.1 * sin(t * 7.3 + G.phase) + 0.06 * sin(t * 13.1 + G.phase * 2.0)
			"fluor":
				k = 1.0
				if G.off_t > 0.0:
					G.off_t -= dt
					k = 0.55 if fmod(t * 30.0, 2.0) < 1.0 else 1.0
				elif randf() < dt * 0.05:
					G.off_t = randf_range(0.15, 0.4)
		if life and str(G.get("link", "")) != "":
			k *= life.lamp(G.link)       # goes out together with the neon sign it belongs to
		paint_glow(G.spr, G.color, float(G.energy) * k)

func _shade_roots() -> void:
	var m := Color(darkness, darkness, darkness * 1.05)
	if bg_root_ref:
		bg_root_ref.modulate = m
	if fg_root_ref:
		fg_root_ref.modulate = m
	SpriteLib.daylight = m
	if is_inside_tree():
		for n in get_tree().get_nodes_in_group(SpriteLib.THINGS):
			SpriteLib.shade_thing(n)

func _place_layer(L: Dictionary, cam_left: float, view_w: float) -> void:
	var par: float = L.parallax
	var node: Node2D = L.node
	if L.repeat and L.spr:
		var s: Sprite2D = L.spr
		var dens := 1.0 / s.scale.x
		node.position = Vector2(cam_left, float(L.get("rise", 0.0)))
		s.position = Vector2(0, float(L.y))
		var off: float = cam_left * par * dens
		if float(L.scroll) != 0.0 and float(L.w_tx) > 0.0:
			off = fposmod(off + float(L.scroll) * t * dens, float(L.w_tx))
		s.region_rect = Rect2(off, 0, (view_w + 4.0) * dens, s.texture.get_height())
	else:
		node.position = Vector2(cam_left * (1.0 - par), float(L.get("rise", 0.0)))

## The far layers of these names sink by `dy` units within `secs` seconds, and whatever moves on them goes along: the city
## under a lift, or under the wheel. The pictures need enough above the frame.
func rise(names: Array, dy: float, secs: float) -> void:
	for L in layers:
		if L.name in names:
			L["rise_from"] = float(L.get("rise", 0.0))
			L["rise_to"] = L.rise_from + dy
			L["rise_t"] = 0.0
			L["rise_secs"] = maxf(secs, 0.01)

## Layers of these names come in, or go, to a share between 0 and 1 within `secs` seconds, from where they stand: the sea turns gold by
## sixths. From then on no story condition shows or hides them.
func mix(names: Array, share: float, secs: float = 0.6) -> void:
	for L in layers:
		if not L.name in names:
			continue
		var n: Node2D = L.node
		gated = gated.filter(func(g): return g.node != n)
		if L.has("mixing") and (L.mixing as Tween).is_valid():
			(L.mixing as Tween).kill()
		if not n.visible:
			n.modulate.a = 0.0
			n.visible = true
		var tw := n.create_tween()
		L["mixing"] = tw
		tw.tween_property(n, "modulate:a", clampf(share, 0.0, 1.0), maxf(secs, 0.01))
		if share <= 0.0:
			tw.tween_callback(n.hide)

## The same without a time of its own: these layers stand `y` units lower than painted, with everything that lives on them.
func set_rise(names: Array, y: float) -> void:
	for L in layers:
		if L.name in names:
			L["rise"] = y
			if life and life.hosts.has(L.parallax):
				(life.hosts[L.parallax] as Node2D).position.y = y

func _run_rise(dt: float) -> void:
	for L in layers:
		if not L.has("rise_to"):
			continue
		L.rise_t += dt
		var k := clampf(L.rise_t / L.rise_secs, 0.0, 1.0)
		L["rise"] = lerpf(L.rise_from, L.rise_to, smoothstep(0.0, 1.0, k))
		if life and life.hosts.has(L.parallax):
			(life.hosts[L.parallax] as Node2D).position.y = L.rise
		if k >= 1.0:
			L.erase("rise_to")

## Dims the whole room (backgrounds, props and actors through light_at) over `secs` seconds.
func set_darkness(level: float, secs: float = 0.6) -> void:
	_dark_target = clampf(level, 0.2, 1.0)
	_dark_speed = secs

## A glow that follows an actor (e.g. Kowal's lantern). It also feeds rim light like any other glow.
## `ground` = it lies on the floor behind people and brightens whoever stands in it, instead of hanging before them like mist.
func add_follow_light(node: Node2D, radius: float, col: Color, energy: float, offset: Vector2, ground: bool = false) -> void:
	if PerfDebug.off("glows"):
		return
	var g := new_glow(radius)
	paint_glow(g, col, energy)
	var holder: Node = _roots[1] if ground else (room.glow_front if room.get("glow_front") else room)
	holder.add_child(g)
	if ground:
		g.scale.y *= 0.62
	glows.append({"spr": g, "x": node.position.x, "y": node.position.y, "r": radius, "color": col, "energy": energy, "rim": energy,
		"flicker": "flame", "phase": randf() * 10.0, "front": false, "off_t": 0.0, "follow": node, "off": offset, "ground": ground})

# ------------------------------------------------------------------ queries used by actors and props
func light_at(p: Vector2) -> Color:
	if light_img == null:
		return Color(darkness, darkness, darkness)
	var w := light_img.get_width()
	var h := light_img.get_height()
	var fx := clampf(p.x / light_cell - 0.5, 0.0, w - 1.0)
	var fy := clampf(p.y / light_cell - 0.5, 0.0, h - 1.0)
	var x0 := int(fx)
	var y0 := int(fy)
	var x1 := mini(x0 + 1, w - 1)
	var y1 := mini(y0 + 1, h - 1)
	var tx := fx - x0
	var ty := fy - y0
	var c := light_img.get_pixel(x0, y0).lerp(light_img.get_pixel(x1, y0), tx).lerp(
		light_img.get_pixel(x0, y1).lerp(light_img.get_pixel(x1, y1), tx), ty)
	var k := 255.0 / 204.0 * darkness
	c = Color(c.r * k, c.g * k, c.b * k)
	for G in glows:
		if G.get("ground", false) and (G.spr as Sprite2D).visible:
			var near := 1.0 - Vector2(G.x, G.y).distance_to(p) / float(G.r)
			if near > 0.0:
				var warm: Color = G.color
				c = c.lerp(Color(maxf(c.r, warm.r), maxf(c.g, warm.g), maxf(c.b, warm.b)), minf(near * float(G.energy) * 1.7, 0.9))
	for P in pools:
		var in_it := 1.0 - Vector2((p.x - P[0]) / P[2], (p.y - P[1]) / (P[2] * 0.8)).length()
		if in_it > 0.0:
			var w2: Color = P[3]
			c = c.lerp(Color(maxf(c.r, w2.r), maxf(c.g, w2.g), maxf(c.b, w2.b)), minf(in_it * P[4] * 1.4, 0.8))
	return c

## Props drawn for this room already carry its light; the shared ones (crates, bins) take it from the light map like people do.
func prop_light(p: Prop) -> Color:
	if p.baked:
		return Color(darkness, darkness, minf(darkness * 1.05, 1.0))
	return light_at(p.position)

func rim_at(p: Vector2) -> Dictionary:
	if _rim_off:
		return rim_default
	var best := 0.0
	var res := rim_default
	for G in glows:
		if G.front or not (G.spr as Sprite2D).visible:
			continue
		var gp := Vector2(G.x, G.y)
		var d := gp.distance_to(p)
		var reach := float(G.r) * 1.5
		if d >= reach:
			continue
		var score := float(G.rim) * (1.0 - d / reach)
		if score > best:
			best = score
			var dv := (p - gp)
			res = {"color": G.color, "dir": dv.normalized() if dv.length() > 0.5 else Vector2(0, 1),
				"strength": clampf(score * 1.3, 0.0, 0.8)}
	if best > 0.0 and float(rim_default.strength) > float(res.strength):
		return rim_default
	return res

func reflect_at(p: Vector2) -> float:
	if not Settings.effects_full():
		return 0.0
	for R in reflects:
		if (R.rect as Rect2).has_point(p) and _visible_by_state(R.gate):
			return float(R.alpha)
	return 0.0

# ------------------------------------------------------------------ ambient life
func _make_ambient(A: Dictionary, back: Node2D, front: Node2D) -> CPUParticles2D:
	var typ := str(A.get("type", ""))
	if typ not in AMBIENT_TYPES or PerfDebug.off("ambient"):
		return null
	var p := CPUParticles2D.new()
	p.position = Vector2(float(A.get("x", 0)), float(A.get("y", 0)))
	var w := float(A.get("w", 8))
	var h := float(A.get("h", 4))
	var rate := float(A.get("rate", 1.0))
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(w * 0.5, h * 0.5)
	p.local_coords = false
	var tex := SpriteLib.tex("res://assets/fx2/glow_soft.png")
	if tex == null:
		tex = _fallback_glow()
	p.texture = tex
	var base_scale := 6.0 / tex.get_width()
	match typ:
		"steam", "smoke":
			p.amount = maxi(1, int(10 * rate))
			p.lifetime = 2.6
			p.direction = Vector2(0.15, -1)
			p.spread = 12
			p.initial_velocity_min = 10
			p.initial_velocity_max = 20
			p.gravity = Vector2(4, -6)
			p.scale_amount_min = base_scale * 1.6
			p.scale_amount_max = base_scale * 3.2
			var sc := Curve.new()
			sc.add_point(Vector2(0, 0.4))
			sc.add_point(Vector2(1, 1.6))
			p.scale_amount_curve = sc
			p.color_ramp = _ramp(Color(0.92, 0.92, 0.95, 0.0), Color(0.9, 0.9, 0.95, 0.22) if typ == "steam" else Color(0.3, 0.3, 0.34, 0.25), Color(0.9, 0.9, 0.95, 0.0))
			back.add_child(p)
		"drip":
			p.amount = maxi(1, int(3 * rate))
			p.lifetime = 1.2
			p.direction = Vector2(0, 1)
			p.spread = 0
			p.initial_velocity_min = 5
			p.initial_velocity_max = 5
			p.gravity = Vector2(0, 260)
			p.scale_amount_min = base_scale * 0.25
			p.scale_amount_max = base_scale * 0.3
			p.color = Color(0.7, 0.85, 1.0, 0.6)
			p.material = add_material()
			back.add_child(p)
		"sparks", "embers":
			p.amount = maxi(1, int((14 if typ == "sparks" else 8)) * rate)
			p.lifetime = 1.0 if typ == "sparks" else 3.0
			p.direction = Vector2(0, -1)
			p.spread = 50 if typ == "sparks" else 20
			p.initial_velocity_min = 30 if typ == "sparks" else 6
			p.initial_velocity_max = 70 if typ == "sparks" else 14
			p.gravity = Vector2(0, 120 if typ == "sparks" else -4)
			p.scale_amount_min = base_scale * 0.2
			p.scale_amount_max = base_scale * 0.4
			p.color_ramp = _ramp(Color(1, 0.9, 0.5, 1), Color(1, 0.55, 0.15, 0.9), Color(0.8, 0.2, 0.05, 0))
			p.material = add_material()
			(front if typ == "sparks" else back).add_child(p)
		"paper", "leaves":
			p.amount = maxi(1, int(3 * rate))
			p.lifetime = 6.0
			p.direction = Vector2(1, -0.2)
			p.spread = 30
			p.initial_velocity_min = 8
			p.initial_velocity_max = 18
			p.gravity = Vector2(2, 3)
			p.angular_velocity_min = -90
			p.angular_velocity_max = 90
			p.scale_amount_min = base_scale * 0.35
			p.scale_amount_max = base_scale * 0.5
			p.color = Color(0.85, 0.8, 0.7, 0.7) if typ == "paper" else Color(0.75, 0.5, 0.2, 0.7)
			back.add_child(p)
		"water_shimmer":
			p.amount = maxi(1, int(10 * rate))
			var at: Array = A.get("at", [])                   # places on the water, x and y in turn, clear of what stands before it
			if at.size() > 1:
				var points := PackedVector2Array()
				for i in range(0, at.size() - 1, 2):
					points.append(Vector2(at[i], at[i + 1]))
				p.emission_shape = CPUParticles2D.EMISSION_SHAPE_POINTS
				p.emission_points = points
			p.lifetime = 1.4
			p.direction = Vector2(1, 0)
			p.spread = 180
			p.initial_velocity_min = 1
			p.initial_velocity_max = 3
			p.gravity = Vector2.ZERO
			p.scale_amount_min = base_scale * 0.4
			p.scale_amount_max = base_scale * 0.9
			p.color_ramp = _ramp(Color(0.8, 0.95, 1.0, 0.0), Color(0.85, 0.95, 1.0, 0.35), Color(0.8, 0.95, 1.0, 0.0))
			p.material = add_material()
			back.add_child(p)
		_:
			p.amount = maxi(1, int(10 * rate))
			p.lifetime = 5.0
			p.direction = Vector2(1, -0.3)
			p.spread = 180
			p.initial_velocity_min = 2
			p.initial_velocity_max = 5
			p.gravity = Vector2(0, -1)
			p.scale_amount_min = base_scale * 0.15
			p.scale_amount_max = base_scale * 0.3
			p.color_ramp = _ramp(Color(1, 0.95, 0.8, 0.0), Color(1, 0.95, 0.8, 0.3), Color(1, 0.95, 0.8, 0.0))
			p.material = add_material()
			back.add_child(p)
	p.preprocess = p.lifetime
	ambient_nodes.append(p)
	return p

func _ramp(a: Color, b: Color, c: Color) -> Gradient:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.3, 1.0])
	g.colors = PackedColorArray([a, b, c])
	return g

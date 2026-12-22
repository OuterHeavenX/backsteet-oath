class_name Prop
extends Node2D
## Y-sorted scenery. Solid props block movement via their ground footprint.
## Crates/barrels break (dropping contents); crates and trash cans can be lifted and thrown.

const BREAKABLE := {"crate": 18, "barrel": 22, "fish_crate": 14, "newsbox": 0}
const LIFTABLE := {"crate": "crate", "trash_can": "trash_can"}
const NAMES := {"crate": "Crate", "trash_can": "Trash Can", "bus_stop": "Bus Stop"}

var room: Node
var type := ""
var footprint := Vector2.ZERO
var breakable := false
var broken := false
var liftable := false
var lift_weapon := ""
var hp := 1.0
var contents: Dictionary = {}
var persist_key := ""
var spr: Sprite2D
var half_w := 10.0
var depth_r := 4.0
var z := 0.0
var shake_t := 0
var index := -1
var talk = ""           # rooms.json "talk": what looking at it or using it starts (Story.use_prop)
var use_label := ""     # what the Action button says
var baked := false      # drawn for this very spot by tools/scenery: carries the room's own light
var on_hit := Callable()   # set by a scene: a thing that answers a blow without breaking (a breaker); called with who struck it

func setup(r: Node, t: String, pos: Vector2, idx: int, cont: Dictionary) -> void:
	room = r
	type = t
	index = idx
	position = pos
	contents = cont
	var meta: Dictionary = Content.props_meta.get(t, {})
	var info := SpriteLib.prop_info(t)
	var tex: Texture2D = info.texture
	var sc := float(info.scale)
	spr = Sprite2D.new()
	spr.texture = tex
	spr.centered = false
	spr.scale = Vector2(sc, sc)
	var anchor: Array = info.anchor
	spr.offset = -Vector2(float(anchor[0]), float(anchor[1])) / sc
	add_child(spr)
	spr.visible = not SpriteLib.UNSEEN.has(t)      # not even the stand-in for a picture that is missing
	if spr.visible:
		_use_room_picture(idx)
	# Collision always comes from the v1 gameplay footprint (art upgrades must not move it).
	var fp: Array = meta.get("footprint", [tex.get_width() * sc - 4, 8])
	footprint = Vector2(float(fp[0]), float(fp[1]))
	if t.begins_with("counter") or t == "workbench":
		footprint.y = maxf(footprint.y, position.y - float(room.walk_top) + 2.0)
	half_w = maxf(footprint.x / 2.0, 6.0)
	depth_r = maxf(footprint.y / 2.0, 3.0)
	if BREAKABLE.has(t) and int(BREAKABLE[t]) > 0:
		breakable = true
		hp = float(BREAKABLE[t])
	if LIFTABLE.has(t):
		liftable = true
		lift_weapon = LIFTABLE[t]
	persist_key = "%s:prop%d" % [room.room_id, idx]
	if contents.has("key") and GameState.is_collected(persist_key):
		contents = {}

## Rooms with baked light bring a picture of every fixed prop as it looks where it stands. Crates, barrels and bins get broken,
## lifted and thrown, so they keep the shared picture and only gain a soft shadow under them.
func _use_room_picture(idx: int) -> void:
	var vis: RoomVisuals = room.get("vis")
	if vis == null or vis.art < RoomVisuals.BAKED:
		return
	var own: Dictionary = vis.prop_art.get(str(idx), {})
	var pic := SpriteLib.tex(vis._path(str(own.file))) if own.has("file") else null
	if pic:
		var d := float(own.get("density", 3))
		spr.texture = pic
		spr.scale = Vector2.ONE / d
		spr.offset = Vector2(float(own.get("x", 0)), float(own.get("y", 0))) * d
		baked = true
	else:
		var sh := Sprite2D.new()
		sh.texture = SpriteLib.tex("res://assets/fx2/glow_soft.png")
		if sh.texture:
			var w := float(spr.texture.get_width()) * spr.scale.x
			sh.scale = Vector2(w * 1.7, w * 0.62) / sh.texture.get_width()
			sh.position = Vector2(w * 0.05, -2.0)
			sh.modulate = Color(0.06, 0.02, 0.10, 0.85)
			add_child(sh)
			move_child(sh, 0)

## The room changed its light (RoomVisuals moods): the picture painted for the new light takes the place of the old one.
func new_light() -> void:
	if baked and spr.visible and not broken:
		_use_room_picture(index)
	modulate = room.vis.prop_light(self)

func can_use() -> bool:
	return not broken and typeof(talk) != TYPE_NIL and str(talk) != "" and GameState.pick(talk, "") != ""

func is_solid() -> bool:
	return not broken and footprint.y > 0.0

func ground_rect() -> Rect2:
	return Rect2(position.x - footprint.x / 2.0, position.y - footprint.y, footprint.x, footprint.y)

func cur_height() -> float:
	return float(spr.texture.get_height()) * spr.scale.y if spr and spr.texture else 24.0

func is_hittable() -> bool:
	return not broken and (breakable or on_hit.is_valid())

func receive_hit(attacker: Node, _d: Dictionary, raw: float, _dir: int) -> String:
	if not broken and on_hit.is_valid():
		shake_t = 8
		on_hit.call(attacker)
		return "hit"
	if not breakable or broken:
		return "miss"
	hp -= raw
	shake_t = 8
	Audio.sfx("crate_break" if hp <= 0 else "weapon_hit_blunt", -4.0)
	if hp <= 0:
		break_open()
	return "hit"

func break_open() -> void:
	if broken:
		return
	broken = true
	room.spawn_debris("debris_wood" if type != "fish_crate" else "splash", position + Vector2(0, -12))
	Audio.sfx("crate_break")
	_drop_contents()
	room.remove_prop(self)

func lifted() -> void:
	broken = true
	_drop_contents()
	room.remove_prop(self)

func _drop_contents() -> void:
	if contents.has("cash"):
		room.spawn_cash(int(contents.cash), position + Vector2(0, 2))
	if contents.has("heal"):
		room.spawn_heal(int(contents.heal), position + Vector2(0, 2))
	if contents.has("key"):
		room.spawn_key(str(contents.key), position + Vector2(0, 3), persist_key)
	if contents.has("weapon"):
		room.spawn_weapon_pickup(str(contents.weapon), position + Vector2(0, 3), -1, 10.0)
	if contents.has("event"):
		Story.on_prop_event(str(contents.event), room)
	contents = {}

func _physics_process(_d: float) -> void:
	if shake_t > 0:
		shake_t -= 1
		spr.position.x = (1.0 if shake_t % 2 == 0 else -1.0)
	elif spr:
		spr.position.x = 0.0

var _ring: CombatMarks.Ring
var _key: CombatMarks.Keyline
## near: Nico is close with free hands (soft ring). target: Action would lift this now (pulsing outline).
func set_guide(near: bool, target: bool, blink: float) -> void:
	if near or target:
		if _ring == null:
			_ring = CombatMarks.Ring.new()
			_ring.position = Vector2(0, -footprint.y * 0.5)
			add_child(_ring)
			move_child(_ring, 0)
		_ring.visible = true
		_ring.look(Color(CombatMarks.USE_COL, 0.75 if target else 0.3 + 0.2 * blink), half_w + 4.0, 1.6 if target else 1.2)
	elif _ring and _ring.visible:
		_ring.visible = false
	if target:
		if _key == null:
			_key = CombatMarks.Keyline.new()
			add_child(_key)
			move_child(_key, 1)
		_key.visible = true
		_key.sync(spr, 1.0, Color(CombatMarks.USE_COL, 0.55 + 0.4 * blink))
	elif _key and _key.visible:
		_key.visible = false

func label() -> String:
	return NAMES.get(type, type.capitalize())

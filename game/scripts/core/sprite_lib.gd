class_name SpriteLib
extends RefCounted
## Loads character sheets, icons, props, weapons and FX textures with caching.
## Missing art falls back to generated placeholders so the game never crashes on a missing file.

const CHAR_DIR := "res://assets/sprites/characters/"
const CHAR2_DIR := "res://assets/sprites/chars/"
const HAT_DIR := "res://assets/sprites/hats/"
const ANIMS := {
	"idle": [0, 2], "walk": [2, 4], "run": [6, 4], "punch_a": [10, 2], "punch_b": [12, 2], "punch_c": [14, 3],
	"kick": [17, 3], "kick_c": [20, 3], "jump": [23, 2], "jump_kick": [25, 1], "jump_punch": [26, 1],
	"run_punch": [27, 1], "dropkick": [28, 1], "guard": [29, 1], "hurt": [30, 2], "knockdown": [32, 3],
	"getup": [35, 2], "dizzy": [37, 2], "pickup": [39, 1], "carry": [40, 2], "throw": [42, 2], "swing": [44, 3],
	"sweep": [47, 2], "rising_kick": [49, 2], "slam": [51, 1], "victory": [52, 2], "talk": [54, 2], "cower": [56, 2]
}

static var _chars: Dictionary = {}
static var _tex: Dictionary = {}
static var _json: Dictionary = {}

const LOOPS := ["idle", "walk", "run", "dizzy", "talk", "victory", "cower", "carry", "carry_walk"]
const V1_TICKS := {"idle": 30, "walk": 8, "run": 5, "dizzy": 12, "talk": 14, "victory": 16, "cower": 6, "carry": 9}
const ALIASES := {
	"hurt": ["hurt_high"], "hurt_high": ["hurt"], "hurt_low": ["hurt"], "hurt_back": ["hurt_high", "hurt"],
	"carry_walk": ["carry"], "land": [], "jump": ["idle"],
	# acting: a character whose sheet has no such pose stands at ease (or walks) instead of putting the fists up
	"sit": ["stand"], "sit_talk": ["talk"], "wave": ["talk"], "lean": ["stand"], "lean_on": ["stand"], "laugh": ["talk"],
	"shy": ["stand"], "look_up": ["stand"], "point_up": ["talk"], "cheer": ["victory"], "stroll": ["walk"],
	"hold_hand": ["stand"], "hold_hand_back": ["stand"], "stroll_hold": ["walk"], "stroll_hold_back": ["walk"],
	"offer": ["talk"], "hold_prize": ["stand"], "phone": ["talk"], "headphones": ["stand"], "kneel_fix": ["pickup"],
	"slump": ["cower"]
}

static func _read_json(path: String) -> Variant:
	if _json.has(path):
		return _json[path]
	var v: Variant = null
	if FileAccess.file_exists(path):
		v = JSON.parse_string(FileAccess.get_file_as_string(path))
	_json[path] = v
	return v

## Frees per-room caches (character atlases, backgrounds) so texture memory stays bounded on the web.
## `district` = where the next room lies: the skyline all its streets share stays loaded, which halves their loading time.
static func clear_room_cache(district: String = "", keep: Array = []) -> void:
	for id in _chars.keys():
		if not id in keep:
			_chars.erase(id)
	var skyline := "/bg2/_district/%s_" % district
	for k in _tex.keys():
		var p := str(k)
		if (p.contains("/sprites/chars/") and not p.get_file().get_basename() in keep) or (p.contains("/bg2/") and (district == "" or not p.contains(skyline))):
			_tex.erase(k)

## Lets go of every picture in one folder (it stays in memory as long as something on screen still shows it).
static func forget(folder: String) -> void:
	for k in _tex.keys():
		if str(k).begins_with(folder) and not str(k).substr(folder.length()).contains("/"):
			_tex.erase(k)

## Normalised character sheet (v2 packed atlas or v1 grid):
## {v2, texture, scale, rects[Rect2 tx], offs[Vector2 tx], hand[[Vector2 u, deg, front]], head[Vector2 u],
##  anims{name: {frames, fps, loop, stride, contact, loop_from}}, height}; the same frame may come back in an
## animation, and the steps before loop_from are the way into a pose: they play once.
static func character(id: String) -> Dictionary:
	if _chars.has(id):
		return _chars[id]
	var data: Dictionary
	var meta2 = _read_json(CHAR2_DIR + id + ".json")
	if typeof(meta2) == TYPE_DICTIONARY and ResourceLoader.exists(CHAR2_DIR + id + ".png"):
		data = _char_v2(id, meta2)
	else:
		data = _char_v1(id)
	_chars[id] = data
	return data

## Lets go of a sheet nobody wears any more (two of them in memory are 16 MB, and a tablet's browser counts every one).
static func forget_character(id: String) -> void:
	_chars.erase(id)

## The sheets that are in memory now (Room.change_cast).
static func sheets() -> Array:
	return _chars.keys()

## A hat that can be put on: {texture, at} (tools/art2/chars/hats.py), {} when there is none of this name; `left` is the picture for a
## head that looks to the left, when something is written on the hat (else null).
static func hat(id: String) -> Dictionary:
	var all = _read_json(HAT_DIR + "hats.json")
	if not all is Dictionary or not all.has(id):
		return {}
	return {"texture": tex(HAT_DIR + id + ".png"), "at": Vector2(float(all[id][0]), float(all[id][1])),
		"left": tex(HAT_DIR + id + "_l.png") if (all.get("_l", []) as Array).has(id) else null}

static func has_sheet(id: String) -> bool:
	return FileAccess.file_exists(CHAR2_DIR + id + ".json") and ResourceLoader.exists(CHAR2_DIR + id + ".png")

static func _char_v2(id: String, meta: Dictionary) -> Dictionary:
	var dens := float(meta.get("density", 2))
	var sc := 1.0 / dens
	var rects: Array = []
	var offs: Array = []
	for f in meta.get("frames", []):
		rects.append(Rect2(float(f[0]), float(f[1]), float(f[2]), float(f[3])))
		offs.append(Vector2(float(f[4]), float(f[5])))
	var hand: Array = []
	for h in meta.get("hand", []):
		hand.append([Vector2(float(h[0]), float(h[1])) * sc, float(h[2]) if h.size() > 2 else 0.0, int(h[3]) if h.size() > 3 else 1])
	var head: Array = []
	var tilt := PackedFloat32Array()         # radians, + = the crown leans the way they look
	for h in meta.get("head", []):
		head.append(Vector2(float(h[0]), float(h[1])) * sc)
		tilt.append(deg_to_rad(float(h[2])) if h.size() > 2 else 0.0)
	var anims := {}
	var src: Dictionary = meta.get("anims", {})
	for k in src:
		var a: Dictionary = src[k]
		var fr := PackedInt32Array()
		for i in a.get("frames", []):
			fr.append(int(i))
		anims[k] = {"frames": fr, "fps": float(a.get("fps", 10)), "loop": bool(a.get("loop", k in LOOPS)),
			"stride": float(a.get("stride", 0.0)), "contact": int(a.get("contact", mini(1, fr.size() - 1))),
			"loop_from": clampi(int(a.get("loop_from", 0)), 0, maxi(fr.size() - 1, 0))}
		if a.has("spots"):
			anims[k]["spots"] = Vector2(float(a.spots[0]), float(a.spots[1]))      # two people in one picture: who is where
	_add_stand(anims, hand)
	return {"v2": true, "texture": load(CHAR2_DIR + id + ".png"), "scale": sc, "rects": rects, "offs": offs,
		"hand": hand, "head": head, "tilt": tilt, "anims": anims, "height": float(meta.get("height", 96)) * sc}

## Everybody has a relaxed "stand". Sheets without a drawn one use what they have: townspeople's idle is relaxed already
## (its hand hangs where the first talk frame's does), a fighter's idle is a guard, so the first talk frame stands in.
static func _add_stand(anims: Dictionary, hand: Array) -> void:
	if anims.has("stand") or not anims.has("talk") or not anims.has("idle"):
		return
	var rest := int(anims.talk.frames[0])
	var idle := int(anims.idle.frames[0])
	if idle < hand.size() and rest < hand.size() and (hand[idle][0] as Vector2).distance_to(hand[rest][0]) < 1.5:
		anims["stand"] = anims.idle
	else:
		anims["stand"] = {"frames": PackedInt32Array([rest]), "fps": 1.0, "loop": true, "stride": 0.0, "contact": 0, "still": true}

static func _char_v1(id: String) -> Dictionary:
	var png := CHAR_DIR + id + ".png"
	var tex_: Texture2D = null
	var anims_src: Dictionary = ANIMS
	var hand_src: Array = []
	var cell := Vector2i(64, 64)
	var anchor := Vector2(32, 60)
	var columns := 8
	if ResourceLoader.exists(png):
		tex_ = load(png)
		var meta = _read_json(CHAR_DIR + id + ".json")
		if typeof(meta) == TYPE_DICTIONARY:
			anims_src = meta.get("anims", ANIMS)
			hand_src = meta.get("hand", [])
			var c: Array = meta.get("cell", [64, 64])
			cell = Vector2i(int(c[0]), int(c[1]))
			var an: Array = meta.get("anchor", [32, 60])
			anchor = Vector2(an[0], an[1])
			columns = int(meta.get("columns", 8))
	else:
		tex_ = _placeholder_sheet(id)
	var rows := maxi(1, int(tex_.get_height() / cell.y)) if tex_ else 8
	var rects: Array = []
	var offs: Array = []
	for i in columns * rows:
		rects.append(Rect2((i % columns) * cell.x, (i / columns) * cell.y, cell.x, cell.y))
		offs.append(-anchor)
	var hand: Array = []
	for h in hand_src:
		hand.append([Vector2(float(h[0]) - anchor.x, float(h[1]) - anchor.y), float(h[2]), 1])
	var anims := {}
	for k in anims_src:
		var a: Array = anims_src[k]
		var fr := PackedInt32Array()
		for i in int(a[1]):
			fr.append(int(a[0]) + i)
		anims[k] = {"frames": fr, "fps": 60.0 / float(V1_TICKS.get(k, 8)), "loop": k in LOOPS, "stride": 0.0,
			"contact": mini(1, fr.size() - 1)}
	return {"v2": false, "texture": tex_, "scale": 1.0, "rects": rects, "offs": offs, "hand": hand, "head": [],
		"anims": anims, "height": 46.0}

## Anim lookup with fallbacks (v1 sheets lack the v2-only anims).
static func anim_def(sheet: Dictionary, name: String) -> Dictionary:
	var anims: Dictionary = sheet.get("anims", {})
	if anims.has(name):
		return anims[name]
	for alt in ALIASES.get(name, []):
		if anims.has(alt):
			return anims[alt]
	return anims.get("idle", {"frames": PackedInt32Array([0]), "fps": 4.0, "loop": true, "stride": 0.0, "contact": 0})

static func tex(path: String) -> Texture2D:
	if _tex.has(path):
		return _tex[path]
	var t: Texture2D = null
	if ResourceLoader.exists(path):
		t = load(path)
	_tex[path] = t
	return t

const THING_DIR := "res://assets/bg2/_things/"

## The picture of a single thing that a scene moves about (tools/scenery/things): {w, h, ox, oy, den, frames, tex}; {} = there is none.
static func thing(id: String) -> Dictionary:
	var every: Variant = _read_json(THING_DIR + "things.json")
	if typeof(every) != TYPE_DICTIONARY or not every.has(id):
		return {}
	var t: Texture2D = tex(THING_DIR + id + ".webp")
	return every[id].merged({"tex": t}) if t else {}

## Its picture has the light of its room in it already: a thing that has one needs no room.light_at().
static func has_thing(id: String) -> bool:
	return not thing(id).is_empty()

const THINGS := "painted_things"             # the group of all nodes that have drawn one
static var daylight := Color.WHITE           # how much of the room's light there is just now (RoomVisuals.set_darkness)

## Draws it from inside a _draw(), its foot at `at`. false = there is no picture, whoever asked draws it with lines and boxes.
## When the lamps of the room go out, whoever has drawn one gets darker with them (not what lies on the screen itself, like a card).
static func draw_thing(on: CanvasItem, id: String, frame: int = 0, at: Vector2 = Vector2.ZERO, tint: Color = Color.WHITE) -> bool:
	var t := thing(id)
	if t.is_empty():
		return false
	if not on.is_in_group(THINGS) and on.is_inside_tree() and on.get_canvas_layer_node() == null:
		on.add_to_group(THINGS)
		shade_thing(on)
	var cell := Rect2(posmod(frame, int(t.frames)) * t.w, 0, t.w, t.h)
	on.draw_texture_rect_region(t.tex, Rect2(at - Vector2(t.ox, t.oy) / t.den, cell.size / t.den), cell, tint)
	return true

static func shade_thing(on: CanvasItem) -> void:
	on.self_modulate = Color(daylight, on.self_modulate.a)

## The web version gets its pictures bit by bit (packs.gd): what was not there may be there now.
static func forget_missing() -> void:
	for d in [_tex, _json, _chars]:
		for k in d.keys():
			if d[k] == null or (d[k] is Dictionary and d[k].is_empty()):
				d.erase(k)

static func icon(id: String) -> Texture2D:
	var t := tex("res://assets/icons2/%s.png" % id)
	if t == null:
		t = tex("res://assets/icons/%s.png" % id)
	if t == null:
		t = _placeholder_box("icon_" + id, Vector2i(16, 16), Color(0.94, 0.75, 0.25))
	return t

## UI texture by v1 name: the v2 (density 2) art when present, reporting v1-equivalent size, else the v1 file.
static func ui(id: String) -> Texture2D:
	var h := ui2_half(id)
	return h if h else tex("res://assets/ui/%s.png" % id)

static func ui2(id: String) -> Texture2D:
	var t := tex("res://assets/ui2/%s.png" % id)
	return t if t else tex("res://assets/ui/%s.png" % id)

## A density-2 UI texture that reports half its pixel size, so 9-slices, TextureRects and draw calls render it at
## 1 world unit = 2 texels (full detail at 720p) without any per-node scaling.
static func ui2_half(id: String) -> Texture2D:
	var key := "half:" + id
	if _tex.has(key):
		return _tex[key]
	var t := tex("res://assets/ui2/%s.png" % id)
	var out: Texture2D = null
	if t:
		var img := t.get_image()
		if img:
			if img.is_compressed():
				img.decompress()
			var it := ImageTexture.create_from_image(img)
			it.set_size_override(Vector2i(maxi(1, img.get_width() / 2), maxi(1, img.get_height() / 2)))
			out = it
	_tex[key] = out
	return out

## StyleBoxTexture for a ui2 9-slice (margins from ui.json, halved to world units), or null if missing.
static func ui2_box(id: String, content: float = 6.0) -> StyleBoxTexture:
	var t := ui2_half(id)
	var m: Dictionary = ui2_meta().get(id, {})
	if t == null or m.is_empty():
		return null
	var mg: Array = m.get("margins", [12, 12, 12, 12])
	var sb := StyleBoxTexture.new()
	sb.texture = t
	sb.texture_margin_left = float(mg[0]) / 2.0
	sb.texture_margin_top = float(mg[1]) / 2.0
	sb.texture_margin_right = float(mg[2]) / 2.0
	sb.texture_margin_bottom = float(mg[3]) / 2.0
	sb.content_margin_left = maxf(content, float(mg[0]) / 2.0)
	sb.content_margin_right = maxf(content, float(mg[2]) / 2.0)
	sb.content_margin_top = maxf(content * 0.8, float(mg[1]) / 2.0 - 1.0)
	sb.content_margin_bottom = maxf(content * 0.8, float(mg[3]) / 2.0 - 1.0)
	return sb

static func ui2_meta() -> Dictionary:
	var m = _read_json("res://assets/ui2/ui.json")
	return m if typeof(m) == TYPE_DICTIONARY else {}

static func props2_meta() -> Dictionary:
	var m = _read_json("res://assets/props2/props.json")
	return m if typeof(m) == TYPE_DICTIONARY else {}

## Props that are only a place to press ACTION at: what one looks at there belongs to the picture of the room.
const UNSEEN := ["look_spot", "medal_wall", "photo_wall", "shelf_missing", "wall_phone"]

## {texture, scale, anchor (u), footprint (u)} for a prop type, preferring v2 art.
static func prop_info(type: String) -> Dictionary:
	var m2: Dictionary = props2_meta()
	var t2 := tex("res://assets/props2/%s.png" % type)
	if t2 and m2.has(type):
		var e: Dictionary = m2[type]
		var d := float(e.get("density", 2))
		return {"texture": t2, "scale": 1.0 / d, "anchor": e.get("anchor", [t2.get_width() / (2.0 * d), t2.get_height() / d]),
			"footprint": e.get("footprint", [t2.get_width() / d - 4, 8])}
	var t := prop(type)
	var meta: Dictionary = Content.props_meta.get(type, {})
	return {"texture": t, "scale": 1.0, "anchor": meta.get("anchor", [t.get_width() / 2.0, t.get_height()]),
		"footprint": meta.get("footprint", [t.get_width() - 4, 8])}

static func prop(type: String) -> Texture2D:
	var t := tex("res://assets/props/%s.png" % type)
	if t == null:
		var meta: Dictionary = Content.props_meta.get(type, {})
		var fp: Array = meta.get("footprint", [24, 10])
		var size := Vector2i(maxi(int(fp[0]), 10), 28 if int(fp[1]) > 0 else 40)
		t = _placeholder_box("prop_" + type, size, Color(0.55, 0.4, 0.3))
	return t

static func weapons2_meta() -> Dictionary:
	var m = _read_json("res://assets/weapons2/weapons.json")
	if typeof(m) == TYPE_DICTIONARY:
		return m.get("weapons", m)
	return {}

## {texture, scale, grip (tx), prop (bool)} for a held weapon, preferring v2 art.
static func weapon_info(id: String) -> Dictionary:
	var w: Dictionary = Content.weapon(id)
	var spr: String = w.get("sprite", id)
	if spr.begins_with("prop:"):
		var p := prop_info(spr.substr(5))
		var t: Texture2D = p.texture
		return {"texture": t, "scale": p.scale, "grip": Vector2(t.get_width() / 2.0, t.get_height()), "prop": true}
	var m2: Dictionary = weapons2_meta()
	var t2 := tex("res://assets/weapons2/%s.png" % spr)
	if t2 and m2.has(spr):
		var e: Dictionary = m2[spr]
		var g: Array = e.get("grip", [6, t2.get_height() / 2.0])
		return {"texture": t2, "scale": 1.0 / float(e.get("density", 2)), "grip": Vector2(g[0], g[1]), "prop": false}
	return {"texture": weapon(id), "scale": 1.0, "grip": weapon_grip(id), "prop": false}

static func weapon(id: String) -> Texture2D:
	var w: Dictionary = Content.weapon(id)
	var spr: String = w.get("sprite", id)
	if spr.begins_with("prop:"):
		return prop(spr.substr(5))
	var t := tex("res://assets/weapons/%s.png" % spr)
	if t == null:
		t = _placeholder_box("w_" + id, Vector2i(24, 6), Color(0.7, 0.7, 0.75))
	return t

static func weapon_grip(id: String) -> Vector2:
	var w: Dictionary = Content.weapon(id)
	var spr: String = w.get("sprite", id)
	if spr.begins_with("prop:"):
		var t := prop(spr.substr(5))
		return Vector2(t.get_width() / 2.0, t.get_height())
	var meta: Dictionary = Content.weapon_sprites.get(spr, {})
	if meta.has("grip"):
		return Vector2(meta.grip[0], meta.grip[1])
	var t2 := weapon(id)
	return Vector2(3, t2.get_height() / 2.0)

static func fx(id: String) -> Dictionary:
	var meta: Dictionary = Content.fx_meta.get(id, {})
	var t := tex("res://assets/fx/%s.png" % id)
	if t == null:
		return {}
	var fr: Array = meta.get("frame", [t.get_height(), t.get_height()])
	return {"texture": t, "frame": Vector2i(int(fr[0]), int(fr[1])), "frames": int(meta.get("frames", 1))}

## v2 effect strip: {texture, cell, count, anchor (tx), fps, additive, scale}; empty if missing.
static func fx2(id: String) -> Dictionary:
	var all = _read_json("res://assets/fx2/fx.json")
	if typeof(all) != TYPE_DICTIONARY or not all.has(id):
		return {}
	var e: Dictionary = all[id]
	var t := tex("res://assets/fx2/%s" % str(e.get("file", id + ".png")))
	if t == null:
		return {}
	var c: Array = e.get("cell", [t.get_width(), t.get_height()])
	var an: Array = e.get("anchor", [float(c[0]) / 2.0, float(c[1]) / 2.0])
	return {"texture": t, "cell": Vector2(c[0], c[1]), "count": int(e.get("count", 1)), "anchor": Vector2(an[0], an[1]),
		"fps": float(e.get("fps", 24)), "additive": bool(e.get("additive", false)), "scale": 1.0 / float(e.get("density", 2)),
		"loop": bool(e.get("loop", false))}

static func has_pickup2(id: String) -> bool:
	return ResourceLoader.exists("res://assets/pickups2/%s.png" % id)

static func pickup(id: String) -> Dictionary:
	var m2 = _read_json("res://assets/pickups2/pickups.json")
	var t2 := tex("res://assets/pickups2/%s.png" % id)
	if t2 and typeof(m2) == TYPE_DICTIONARY:
		var src: Dictionary = m2.get("pickups", m2)
		var e: Dictionary = src.get(id, {})
		var d := float(e.get("density", 2))
		var fr2: Array = e.get("frame", [t2.get_width(), t2.get_height()])
		return {"texture": t2, "frame": Vector2i(int(fr2[0]), int(fr2[1])), "frames": int(e.get("frames", 1)), "scale": 1.0 / d}
	var meta: Dictionary = Content.pickup_meta.get(id, {})
	var t := tex("res://assets/pickups/%s.png" % id)
	if t == null:
		t = _placeholder_box("pk_" + id, Vector2i(10, 8), Color(0.48, 0.94, 0.29))
		return {"texture": t, "frame": Vector2i(10, 8), "frames": 1, "scale": 1.0}
	var fr: Array = meta.get("frame", [t.get_width(), t.get_height()])
	return {"texture": t, "frame": Vector2i(int(fr[0]), int(fr[1])), "frames": int(meta.get("frames", 1)), "scale": 1.0}

## {texture, size (tx per expression), v2}
static func portrait_info(id: String) -> Dictionary:
	var t2 := tex("res://assets/portraits2/%s.png" % id)
	if t2:
		return {"texture": t2, "size": t2.get_height(), "v2": true}
	var t := tex("res://assets/portraits/%s.png" % id)
	return {"texture": t, "size": t.get_height() if t else 64, "v2": false}

static func portrait(id: String) -> Texture2D:
	return portrait_info(id).texture

# ---------------------------------------------------------------- placeholders
## What had to be drawn as a plain block because its picture is missing (props that are only a place to look at do not count).
## The watch beside the tests fails for every name in here (tests/black_watch.gd).
static var stand_ins: Array = []

static func _stand_in(key: String) -> void:
	if not stand_ins.has(key) and not UNSEEN.has(key.trim_prefix("prop_")):
		stand_ins.append(key)

static func _placeholder_box(key: String, size: Vector2i, col: Color) -> Texture2D:
	_stand_in(key)
	if _tex.has("ph:" + key):
		return _tex["ph:" + key]
	var img := Image.create(size.x, size.y, false, Image.FORMAT_RGBA8)
	img.fill(col)
	for x in size.x:
		img.set_pixel(x, 0, Color(0.1, 0.07, 0.12))
		img.set_pixel(x, size.y - 1, Color(0.1, 0.07, 0.12))
	for y in size.y:
		img.set_pixel(0, y, Color(0.1, 0.07, 0.12))
		img.set_pixel(size.x - 1, y, Color(0.1, 0.07, 0.12))
	var t := ImageTexture.create_from_image(img)
	_tex["ph:" + key] = t
	return t

static func _placeholder_sheet(id: String) -> Texture2D:
	_stand_in("figure_" + id)
	var h := hash(id)
	var body := Color.from_hsv(float(h % 360) / 360.0, 0.55, 0.85)
	var img := Image.create(512, 512, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for f in 58:
		var cx := (f % 8) * 64
		var cy := (f / 8) * 64
		var lying := f >= 33 and f <= 34
		if lying:
			img.fill_rect(Rect2i(cx + 10, cy + 50, 44, 10), body)
			img.fill_rect(Rect2i(cx + 44, cy + 46, 14, 14), Color(0.96, 0.79, 0.63))
		else:
			img.fill_rect(Rect2i(cx + 24, cy + 30, 16, 30), body)
			img.fill_rect(Rect2i(cx + 21, cy + 12, 22, 20), Color(0.96, 0.79, 0.63))
			img.fill_rect(Rect2i(cx + 21, cy + 10, 22, 6), Color(0.16, 0.12, 0.14))
			img.fill_rect(Rect2i(cx + 36, cy + 20, 3, 3), Color(0.1, 0.07, 0.12))
			if f in [11, 13, 15, 27]:
				img.fill_rect(Rect2i(cx + 38, cy + 34, 14, 5), body)
			if f in [18, 21, 25, 28]:
				img.fill_rect(Rect2i(cx + 38, cy + 44, 16, 5), body.darkened(0.3))
	return ImageTexture.create_from_image(img)

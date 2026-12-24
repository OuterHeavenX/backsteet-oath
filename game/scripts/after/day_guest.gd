class_name DayGuest
extends Node2D
## A guest of Opening Day: somebody who stands about in his good things, walks to a door, says a line, waves. He is no Actor and brings no
## sheet of his own: a sheet is 5 to 9 MB in a tablet's memory, and eighteen people come. While the screen is black prepare() takes the few
## drawings the day needs out of every sheet and lets the sheet go again, so all of them together weigh about as much as one fighter.
##
##   await DayGuest.prepare(["dot", "pip"])
##   var dot := DayGuest.put(room, "dot", Vector2(460, 234), -1)
##   dot.say("ah_walk2")               the first line of that bubble, over the head
##   await dot.go(Vector2(520, 220), 90.0)
##   DayGuest.forget()                 the day is over

const POSES := ["stand", "walk", "talk", "look_up", "wave", "cheer", "sit", "attention", "hold", "salute", "drive", "cap_off"]
static var _cut: Dictionary = {}          # sheet -> {pose: {fps, from, frames: [[texture, where it lies, size]]}}

var room: Node
var id := ""
var sheet := ""
var facing := 1:
	set(v):
		facing = v
		queue_redraw()
var pose := "stand":
	set(v):
		if v != pose:
			pose = v
			_t = randf() if v == "stand" else 0.0
var plates := 0                           # so many lie on the arm
var lifted := false                       # rides in the train: no shadow
var _t := 0.0
var _last := -1
var _light := 0

static func sheet_of(who: String) -> String:
	return str({"inspector": "insp_brawler", "inspector2": "insp_heavy"}.get(who, Act4Part.SPRITES.get(who, who)))

## Cuts out what the day needs, one sheet a frame.
static func prepare(who: Array) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	for w in who:
		var s := sheet_of(str(w))
		if _cut.has(s):
			continue
		var had: bool = s in SpriteLib.sheets()
		_cut[s] = _take(SpriteLib.character(s))
		if not had:
			SpriteLib.forget_character(s)
		await tree.process_frame

static func forget() -> void:
	_cut.clear()

static func _take(from: Dictionary) -> Dictionary:
	var out := {}
	if not from.get("v2", false):
		return out
	var whole: Image = from.texture.get_image()
	if whole != null and whole.is_compressed():
		whole.decompress()
	var done := {}
	for p in POSES:
		if not from.anims.has(p):
			continue
		var a: Dictionary = from.anims[p]
		var row: Array = []
		for i in a.frames:
			if not done.has(i):
				var r: Rect2 = from.rects[i]
				var tex: Texture2D = null
				if whole != null:
					tex = ImageTexture.create_from_image(whole.get_region(Rect2i(r)))
				else:                                   # nothing to cut with: then the sheet stays
					tex = AtlasTexture.new()
					tex.atlas = from.texture
					tex.region = r
				done[i] = [tex, from.offs[i] * from.scale, r.size * from.scale]
			row.append(done[i])
		out[p] = {"fps": float(a.fps), "from": int(a.get("loop_from", 0)), "loop": bool(a.get("loop", true)), "frames": row}
	return out

static func put(r: Node, who: String, at: Vector2, look: int = 1, how: String = "stand") -> DayGuest:
	var g := DayGuest.new()
	g.room = r
	g.id = who
	g.sheet = sheet_of(who)
	if not _cut.has(g.sheet):
		_cut[g.sheet] = _take(SpriteLib.character(g.sheet))
	g.position = at
	g.facing = look
	g.pose = how
	r.add_thing(g)
	return g

func tick() -> void:
	pass

func gone() -> void:
	if is_instance_valid(room):
		room.remove_thing(self)

## What he says stands over his head and goes along with nobody: a guest speaks where he stands.
func say(bubble: String, row: int = 0, secs: float = 0.0) -> void:
	var text := Story.format_text(str(Content.bubbles[bubble][row][1]))
	room.call_from(position + Vector2(0, -52), text, secs if secs > 0.0 else Act4Part.reading(text) + 0.6)

## False = he was taken away on the way, or somebody has sent him somewhere else.
var _trip := 0
func go(to: Vector2, speed: float = 70.0) -> bool:
	_trip += 1
	var mine := _trip
	pose = "walk"
	while is_inside_tree() and mine == _trip and position.distance_to(to) > 1.0:
		if not get_tree().paused:
			if absf(to.x - position.x) > 1.0:
				facing = 1 if to.x > position.x else -1
			position = position.move_toward(to, speed / 60.0)
		await get_tree().physics_frame
	if is_inside_tree() and mine == _trip:
		pose = "stand"
	return is_inside_tree() and mine == _trip

func stay(at: Vector2, look: int = 0, how: String = "stand") -> void:
	_trip += 1
	position = at
	visible = true
	pose = how
	if look != 0:
		facing = look

func _row() -> Dictionary:
	var all: Dictionary = _cut.get(sheet, {})
	return all.get(pose, all.get("stand", {}))

func _process(d: float) -> void:
	if get_tree().paused:
		return
	_t += d
	_light -= 1
	if _light < 0 and is_instance_valid(room):
		_light = 12
		modulate = room.light_at(Vector2(position.x, maxf(position.y, 220.0)))
	var a := _row()
	if a.is_empty():
		return
	var n: int = a.frames.size()
	var i := int(_t * a.fps)
	if i >= n:
		var from: int = a.from
		i = from + (i - from) % maxi(n - from, 1) if a.loop else n - 1
	if i != _last:
		_last = i
		queue_redraw()

func _draw() -> void:
	if not lifted:
		draw_set_transform(Vector2(0, 0), 0.0, Vector2(1.0, 0.32))
		draw_circle(Vector2.ZERO, 11.0, Color(0.05, 0.02, 0.08, 0.32))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(facing, 1))
	var a := _row()
	if a.is_empty():
		draw_rect(Rect2(-7, -46, 14, 46), Color("4a3a4c"))
	else:
		var f: Array = a.frames[clampi(_last, 0, a.frames.size() - 1)]
		draw_texture_rect(f[0], Rect2(f[1], f[2]), false)
	for i in plates:                        # on her hands, one on the other, and none of them ever falls
		plate(self, Vector2(7.0 + i % 2 * 1.4, -11.0 - i * 2.9) if pose == "sit" else Vector2(14.0 + i % 2 * 2.0, -18.5 - i * 2.9), true)      # (sitting: on her knees)
	draw_set_transform(Vector2.ZERO)

## A plate from the Lucky Spoon seen from the side; `full` = there is something hot on it.
static func plate(n: CanvasItem, at: Vector2, full: bool = false) -> void:
	if SpriteLib.draw_thing(n, "spoon_plate", 1 if full else 0, at):
		return
	n.draw_rect(Rect2(at + Vector2(-6, -1), Vector2(12, 2.6)), Color("1c1226"))
	n.draw_rect(Rect2(at + Vector2(-5.3, -0.6), Vector2(10.6, 1.5)), Color("f6f0e4"))
	if full:
		n.draw_rect(Rect2(at + Vector2(-3.6, -3.4), Vector2(7.2, 3.0)), Color("1c1226"))
		n.draw_rect(Rect2(at + Vector2(-3.0, -2.9), Vector2(6.0, 2.2)), Color("d99a4a"))

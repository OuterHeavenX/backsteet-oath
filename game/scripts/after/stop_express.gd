extends LineStop
## THE EXPRESS: all of them down before it comes through. Forty-five seconds (Relaxed: sixty), all of them are here at once, and the
## clock stands at the top. At 0:00, or when the last one is down, it comes: "The six fifteen!", a handcar with four very late inspectors, along
## the back of the tunnel, and it takes with it whoever still stands on the track. After Opening Day it is Number 9, CLEAR THE TRACK.
## Won or not, one sees it pass: whoever was quick enough stands and watches.

const TRACK := 50.0                  # so deep is the track, from the wall on

var _left := 0
var _on := false
var _late := false
var _gone := false
var _rest: Array = []
var train: Train = null
var lane: LaneHazard = null

## They are at it already: nobody loses seconds because somebody still has to walk in.
func setup() -> void:
	var who := ids(crew())
	# it is about being quick, with either button: they do not take as much as elsewhere, and as there are more of them in the heat, a little less still
	var hp := n("hp", 0.55) * maxf(0.5, 1.0 - n("hot", 0.03) * heat)
	_rest = who.slice(5).map(func(id): return {"id": id, "hp_mult": hp})
	for i in mini(5, who.size()):
		var e := put(who[i], at(430.0 - 78.0 * i, [300, 252, 322, 276, 304][i]), {"hold": true, "hp_mult": hp})
		e.facing = 1

func play() -> Dictionary:
	_left = int(n("secs", 45.0) * 60.0)
	_on = true
	notice()
	var won := await until(func(): return _left <= 0 or standing().size() <= 4 or _rest.is_empty()) and _left > 0
	if won and not _rest.is_empty():
		won = await fight(_rest, {"stop": func(): return not alive() or _left <= 0})
	won = won and await until(func(): return _left <= 0 or standing().is_empty()) and _left > 0
	_on = false
	if not alive():
		return {}
	_late = not won
	_clock()
	if won:
		Audio.sfx("lift_bell")
	var secs := snappedf(_left / 60.0, 0.1)
	if not await _through():
		return {}
	if _late:
		var here := standing()
		for e in here:
			e.hold = true
			e.scripted_anim = "salute"
		if not here.is_empty():
			shout(here[0], "cleared")
			if not await wait(70):
				return {}
		for e in here:
			if is_instance_valid(e):
				e.lose_heart()
		return {"coins": 0} if await wait(30) else {}
	return {"coins": 3, "left": secs}

func _clock() -> void:
	var s := ceili(_left / 60.0)
	Story.world.hud.set_timer("%d:%02d" % [s / 60, s % 60] if _on else "", str(LineProps.words(self, "clock_day" if line.day() else "clock")) if _on else "")

func tick() -> void:
	if _on:
		_left -= 1
		_clock()
		if _left <= 600 and _left % 60 == 0 and _left > 0:
			Audio.sfx("countdown_tick", -5.0)
			room.shake(1 if _left > 240 else 2)            # it is in the rails already
	if is_instance_valid(lane) and train != null and not _late and nico.position.y < room.walk_top + TRACK + 6.0:
		nico.position = room.move_actor(nico, Vector2(0, 2.2))      # he has won: the wind takes him off the track, not the train

## Marked for a second and a half, then through at 420 units a second.
func _through() -> bool:
	var day: bool = line.day()
	room.call_from(Vector2(room.cam_right() - 30.0, room.walk_top + 4.0), str(LineProps.words(self, "day" if day else "late")), 1.8)
	Audio.sfx("train_horn" if day else "whistle", 0.0, 0.0, 1.0 if day else 1.1)
	train = Train.new()
	train.night = not day
	train.put(room, Vector2(room.edge_east() + 200.0, room.walk_top + TRACK - 6.0), 0)
	lane = LaneHazard.strip(room, LineProps.strip_y(room, 0.0, TRACK), {"warn": [90, 120], "act": "hit" if _late else "mark", "front": 420.0, "arrow": Vector2.LEFT,
		"share": 0.06, "kb": 260.0, "launch": 230.0, "sfx": "car_pass", "on_catch": _along})
	var h := lane
	if not await until(func(): return not is_instance_valid(h) or h.t > h.warn):
		return false
	Audio.sfx("handcar_loop" if not day else "car_pass", 0.0)
	if day:
		Audio.sfx("train_horn", -5.0, 0.0, 1.0)
	train.go = 420.0
	train.position.x = room.edge_east() + 26.0
	nico.facing = -1 if _late else nico.facing
	return await until(func(): return not is_instance_valid(train) or train.done, 420) or alive()

## It takes them along: they were going to the next station anyway.
func _along(a: Actor) -> void:
	room.spawn_fx("dust", a.position, 0.0)
	if a is Enemy and not _gone:
		_gone = true
		room.call_out(a, str(LineProps.words(self, "along")), 1.4)

func clear() -> void:
	_on = false
	_clock()
	if is_instance_valid(lane):
		lane.cancel()
	LineProps.sweep(room)

## What comes through; its place is the front of it, on the ground.
class Train extends LineProps.Drawn:
	const LATE := ["insp_brawler", "insp_flanker", "insp_blocker", "insp_brawler"]
	var night := true
	var go := 0.0
	var done := false
	var crew: Array = []
	func put(r: Node, at: Vector2, z: int, under: Node = null) -> LineProps.Drawn:
		super(r, at, z, under)
		if night:
			for i in 4:
				var s := Rider.new()
				s.frames = SpriteLib.character(LATE[i])
				s.pose = ["watch", "run", "salute", "cap_fix"][i]
				s.position = Vector2(30 + 44 * i, -22)
				s.show_behind_parent = true
				add_child(s)
				crew.append(s)
		return self
	func tick() -> void:
		super()
		position.x -= go / 60.0
		for s in crew:
			s.n = t
			s.queue_redraw()
		var long := 200.0 if night else 490.0
		if go > 0.0 and position.x + long < room.cam_left() - 30.0:
			done = true
			visible = false
			go = 0.0
	func _draw() -> void:
		if night:
			ellipse(Vector2(95, 2), 104, 7, Color(0.02, 0.01, 0.04, 0.5))
			if not SpriteLib.draw_thing(self, "handcar", t / 3, Vector2(95, 4)):
				draw_rect(Rect2(0, -26, 190, 26), Color("8a3428"))
			return
		ellipse(Vector2(240, 4), 250, 9, Color(0.02, 0.01, 0.04, 0.55))
		SpriteLib.draw_thing(self, "train_far", 0, Vector2(0, -14))
		for i in 9:                                       # people with tickets
			var x := 96.0 + 37.0 * i
			var c: Color = [Color("3a2a34"), Color("4a3440"), Color("2c3444")][i % 3]
			draw_circle(Vector2(x, -66.0 - 3.0 * (i % 2)), 6.5, c, true, -1.0, true)
			draw_rect(Rect2(x - 9, -61, 18, 26), c)
			if i % 3 == 0:
				draw_rect(Rect2(x - 8, -73, 16, 4), c.darkened(0.3))
		if not SpriteLib.draw_thing(self, "train_near", 0, Vector2(0, 4)):
			draw_rect(Rect2(0, -110, 480, 112), Color("7a1f2c"))
		for k in 4:                                       # its lamp is ahead of it
			draw_colored_polygon(PackedVector2Array([Vector2(2, -34), Vector2(-60 - 24 * k, -46 - 6 * k), Vector2(-60 - 24 * k, -4 + 3 * k)]), Color(1.0, 0.92, 0.6, 0.09))

class Rider extends Node2D:
	var frames: Dictionary = {}
	var pose := "stand"
	var n := 0
	func _draw() -> void:
		var a: Dictionary = frames.get("anims", {}).get(pose, {})
		var list: PackedInt32Array = a.get("frames", PackedInt32Array())
		if list.is_empty():
			return
		var i: int = list[(n * int(a.get("fps", 6)) / 60) % list.size()]
		var r: Rect2 = frames.rects[i]
		var o: Vector2 = frames.offs[i]
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(-0.5, 0.5))      # the sheets have two texels to a unit, and he looks to the west
		draw_texture_rect_region(frames.texture, Rect2(o, r.size), r)

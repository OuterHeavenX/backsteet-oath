extends CallWork
## BRUSHES DOWN: three men with buckets write the same word on three walls, letter by letter, and one hit stops a brush. Whoever goes
## down leaves his letter as it is. When all three are down there is a second coat: two more go on where the others stopped. Three
## finished words, and it is lost. A bucket stands beside each of them: thrown over somebody's head it makes him walk about blind and hit
## everybody. Form B: the one in the middle stands on a ladder, out of reach; any blow at the ladder brings him down.
##
## The first letter of the first wall stays, and the first time somebody who lives there makes a word of his own of it (words.gd).

const Words := preload("res://scripts/after/words.gd")

var word := ""
var walls: Array = []                # [{x, left, k (letters that stand, 2.4 = the third is being painted), text: Letters, man: Enemy, done}]
var coat := 1
var _painters: Array = []
var _past := false                   # a word got past its middle: the bell is gone
var _ladder: AfterThing = null
var _up: Enemy = null                # the one on the ladder
var _blind: Dictionary = {}          # who has a bucket over his head: ticks left
var _in_hand := ""
var _word_takes := 1500.0            # ticks for a whole word; on the first nights they take their time

func dress(_r: Node) -> void:
	word = str(row.word)
	_word_takes = lerpf(n("word_0", 2200.0), n("word", 1500.0), clampf(heat / 4.0, 0.0, 1.0))
	var old := GameState.has_flag("nc_word_" + place())
	for i in 3:
		var x := float(row.x[i])
		var t := Letters.new()
		t.word = word
		t.position = Vector2(Words.left(x, word), Words.BASE + (24.0 if old and i == 0 else 0.0))
		t.z_index = -11
		room.add_thing(t, room)
		walls.append({"x": x, "left": t.position.x, "k": 1.0, "text": t, "man": null, "done": false})
		t.k = 1.0
	for i in 3:
		var e := put(one("B"), _place(i), {"group": 0, "weapon": "broom"})
		_painter(e, i)
		room.spawn_weapon_pickup("bucket_paint", _place(i) + Vector2(26, 8), 1, 0.0)
	if form() == "B":
		_climb(1)
	var guard := crew(2)
	for i in 2:
		put(guard[(i + 1) % 2 if guard[0] == one("B") else i], Vector2(walls[1].x - 40.0 + i * 80.0, 276), {"group": 1, "loud": i == 1, "hold": true})
	room.trick.connect(_thrown)
	EdgeMark.put(room, _where)

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if not alive():
			return "lost"
		if walls.all(func(w): return w.done):
			await wait(50)
			return "lost"
		var left := standing()
		if coat == 1 and left.size() <= 1 and not left.any(func(e): return e in _painters):
			coat = 2
			_second_coat()
		elif coat == 2 and left.is_empty():
			return "won"
		elif coat == 2 and left.size() == 1:
			tess("last")
	return "lost"

## Where whoever writes the next letter on wall `i` stands: a step to the left of it, his brush reaches it.
func _place(i: int) -> Vector2:
	var w: Dictionary = walls[i]
	return Vector2(clampf(float(w.left) + floorf(w.k) * Words.STEP - 10.0, 16.0, room.width - 16.0), 226)

func _painter(e: Enemy, i: int) -> void:
	if not e in _painters:
		_painters.append(e)
	walls[i].man = e
	to_work(e, _place(i), "swing", 1)

func _second_coat() -> void:
	var open: Array = []
	for i in 3:
		if not walls[i].done:
			open.append(i)
	open.sort_custom(func(a, b): return walls[a].k > walls[b].k)
	for i in mini(2, open.size()):
		var x: float = walls[open[i]].x
		var e: Enemy
		if room.on_screen(walls[open[i]].text, 30.0):
			e = send(one("B"), 1 if x > room.cam_x else -1, {"group": 2, "weapon": "broom"})
		else:
			e = put(one("B"), _place(open[i]) + Vector2(-30, 10), {"group": 2, "weapon": "broom"})
		_painter(e, open[i])
		if i == 0:
			room.call_from(Vector2(clampf(e.position.x, room.cam_left() + 60.0, room.cam_right() - 60.0), 190), short("call coat"), 1.8)
	var guard := crew(3 if heat >= 3 else 2)
	guard.reverse()
	for i in guard.size():
		send(guard[i], 1 if i % 2 == 0 else -1, {"group": 2, "loud": i == 0})

# ---------------------------------------------------------------- the brushes
func tick() -> void:
	if nico.held != "":
		_in_hand = nico.held
	for i in 3:
		var w: Dictionary = walls[i]
		var e: Enemy = w.man if w.man != null and is_instance_valid(w.man) else null
		if e == null or w.done:
			continue
		if e == _up:
			_paint(i, e)
			if _up == e:
				e.position.x = _place(i).x + 8.0
				_ladder.position.x = e.position.x
				e.scripted_anim = "swing" if room.ticks % 48 < 24 else ""
		elif at_work(e):
			stroke(e, 48)
			_paint(i, e)
		elif not job(e).is_empty():
			continue                 # he is on his way there
		else:
			w.man = null
			w.text.stop()
	for e in _painters:              # nobody has touched him for a while: he goes back to his wall
		if is_instance_valid(e) and not e.dead and not e.counted and e != _up and job(e).is_empty() and not _blind.has(e) and idle_for(e) > int(n("back", 600.0)) and e.state in ["idle", "walk"]:
			var i := _free_wall(e.position.x)
			if i >= 0:
				_painter(e, i)
	for e in standing(1):
		if e.hold and not _blind.has(e) and absf(e.position.x - nico.position.x) < 120.0:
			notice(1)
	_blind_tick()

func _free_wall(x: float) -> int:
	var best := -1
	for i in 3:
		var m = walls[i].man
		if walls[i].done or (m != null and is_instance_valid(m) and not m.dead):
			continue
		if best < 0 or absf(walls[i].x - x) < absf(walls[best].x - x):
			best = i
	return best

func _paint(i: int, e: Enemy) -> void:
	var w: Dictionary = walls[i]
	var was := int(w.k)
	w.k = minf(float(word.length()), float(w.k) + (word.length() - 1) / _word_takes)
	w.text.paint(w.k)
	if int(w.k) == was:
		return
	if room.on_screen(w.text, 60.0):
		Audio.sfx("cloth", -8.0, 0.1)
	if int(w.k) * 2 > word.length() and not _past:
		_past = true
		tess("half")
	if w.k >= word.length():
		w.done = true
		w.man = null
		tess("word")
		Audio.sfx("stamp")
		if e == _up:
			_down_from_ladder(false)
		off_work(e)
		e.set_meta("hit", room.ticks)
		if room.on_screen(e, 0.0):
			e.taunt_t = 50
	else:
		if e != _up:
			var j := job(e)
			j.spot = room.clamp_ground(_place(i))
			e.seek_spot = j.spot

# ---------------------------------------------------------------- form B: the ladder
func _climb(i: int) -> void:
	var e: Enemy = walls[i].man
	off_work(e)
	_up = e
	_ladder = AfterThing.put(room, "crew_ladder", _place(i) + Vector2(8, 0), {"size": Vector2(20, 78), "deep": 16.0, "hit": func(_who): _down_from_ladder(true)})
	e.position = _ladder.position + Vector2(0, 0.5)
	e.facing = 1
	e.set_meta("scripted_freeze", true)      # or the room would wake him up in the next tick
	e.frozen = true
	e.team = Actor.TEAM_NEUTRAL
	e.z = 26.0

func _down_from_ladder(struck: bool) -> void:
	var e := _up
	_up = null
	if _ladder != null and is_instance_valid(_ladder):
		Audio.sfx("wood_knock")
		room.spawn_debris("debris_wood", _ladder.position + Vector2(0, -20))
		_ladder.gone()
	_ladder = null
	if e == null or not is_instance_valid(e):
		return
	e.remove_meta("scripted_freeze")
	e.frozen = false
	e.scripted_anim = ""
	e.team = Actor.TEAM_ENEMY
	if struck:
		e.receive_hit(nico, {"power": 0.0, "kb": 60.0, "launch": 60.0, "knockdown": true, "unblockable": true, "hitstun": 30, "sfx": "crate_fall", "hitstop": 6, "shake": 2},
				e.max_hp * 0.35 / e.defense_factor(), 1 if nico.position.x < e.position.x else -1)

# ---------------------------------------------------------------- the bucket
func _thrown(what: String, who: Node, _result: String, _floored: bool) -> void:
	if what == "thrown" and _in_hand == "bucket_paint" and who is Enemy and not who.dead:
		_in_hand = ""
		_blind[who] = int(n("blind", 90.0))
		off_work(who)
		var b := Bucket.new()
		b.name = "Bucket"
		who.add_child(b)
		Audio.sfx("tin_hit")
		room.float_text(who.position + Vector2(0, -66), short("call blind"), UIKit.MUSTARD)

func _blind_tick() -> void:
	for e in _blind.keys():
		if not is_instance_valid(e):
			_blind.erase(e)
			continue
		_blind[e] -= 1
		var t: int = _blind[e]
		if t <= 0 or e.dead or e.state in ["knockdown", "thrown", "carried"]:
			_blind.erase(e)
			e.led = Vector2.ZERO
			e.hold = false
			e.scripted_anim = ""
			var b = e.get_node_or_null("Bucket")
			if b != null:
				b.queue_free()
				Audio.sfx("tin_hit", -6.0)
			continue
		if not e.state in ["idle", "walk"]:
			e.led = Vector2.ZERO
			continue
		e.hold = true
		if t % 24 == 0 or e.led == Vector2.ZERO:
			e.led = Vector2.from_angle(randf() * TAU) * Vector2(80.0, 40.0)
			e.facing = 1 if e.led.x > 0.0 else -1
		e.scripted_anim = "punch_c" if t % 24 < 12 else "dizzy"
		if t % 24 == 8:
			for a in room.actors.duplicate():
				if a != e and a.team != Actor.TEAM_NEUTRAL and a.is_hittable() and absf(a.position.x - e.position.x) < 32.0 and absf(a.position.y - e.position.y) < 16.0:
					a.receive_hit(e, {"power": 6.0, "kb": 150.0, "launch": 120.0, "knockdown": a != nico, "hitstun": 22, "sfx": "punch_heavy", "hitstop": 3}, 6.0 * e.power_mult, e.facing)

# ---------------------------------------------------------------- it is over
## The first time the letter on the first wall becomes a word of the people who live there; later the letters are washed off.
func after(won: bool) -> void:
	if not won:
		return
	var flag := "nc_word_" + place()
	var first := not GameState.has_flag(flag) and After.parts.has("words")
	for i in 3:
		walls[i].text.wash(not (first and i == 0))
	if first:
		GameState.set_flag(flag)
		if absf(walls[0].x - room.cam_x) > 180.0:
			room.set_cutscene(true)
			room.focus_camera(walls[0].x)
			await wait(int(minf(80.0, absf(walls[0].x - room.cam_x) * 0.12)))
			if not alive():
				return
		walls[0].text.wash(true)
		After.parts.words.hang(room, place(), true)
		Audio.sfx("chain_rise", -4.0)
	else:
		Audio.sfx("splash", -6.0)
	await wait(60)
	if alive():
		room.release_camera()
		room.set_cutscene(false)

func clear() -> void:
	for e in _blind:
		if is_instance_valid(e):
			e.led = Vector2.ZERO

# ---------------------------------------------------------------- what stands at the top
func _so_far(w: Dictionary) -> String:
	var res := ""
	for i in word.length():
		res += word[i] if i < int(w.k) else ("_" if word[i] != " " else " ")
	return res

func _where() -> Array:
	var res: Array = []
	for w in walls:
		if not w.done and w.man != null:
			res.append([w.x, _so_far(w)])
	if res.is_empty():
		for e in standing():
			res.append([e.position.x, "!"])
	return res

## The word that has got furthest while somebody paints it: that is where he has to go.
func counter() -> Array:
	var worst: Dictionary = {}
	for w in walls:
		if not w.done and w.man != null and (worst.is_empty() or w.k > worst.k):
			worst = w
	if worst.is_empty():
		return [short("call count brushes", standing().size()), ""]
	return [_so_far(worst), ""]

func care() -> Array:
	return [short("call bell middle"), 0 if _past else 1]

func share() -> float:
	return clampf(float(down()) / 9.0, 0.0, 1.0)

## The letters on one wall. The one that is being painted is there from above as far as it has got; whoever is hit pulls his brush down.
class Letters extends Node2D:
	const ORDER := "ACDEFHIKLNOPRSTUVY"
	var word := ""
	var k := 1.0
	var _smear := -1
	var _busy := false
	var _wash := -1.0

	func paint(now: float) -> void:
		_busy = true
		if int(now * 12.0) != int(k * 12.0):
			queue_redraw()
		k = now

	func stop() -> void:
		if _busy:
			_busy = false
			_smear = int(k)
			queue_redraw()

	func wash(on: bool) -> void:
		if on and _wash < 0.0:
			_wash = 0.0

	func tick() -> void:
		pass

	func _process(d: float) -> void:
		if _wash >= 0.0 and _wash < 1.0:
			_wash = minf(1.0, _wash + d)
			queue_redraw()

	func _draw() -> void:
		var pic := SpriteLib.thing("wall_letters")
		var f: Font = UIKit.font_big if UIKit.font_big != null else ThemeDB.fallback_font
		var a := 1.0 - maxf(_wash, 0.0)
		var ink := Color(0.10, 0.07, 0.13, 0.75 * a)
		var white := Color(0.96, 0.95, 0.90, a)
		for i in word.length():
			var part := clampf(k - i, 0.0, 1.0)
			if part <= 0.0 or word[i] == " ":
				continue
			var at := Vector2(i * 15.0, maxf(_wash, 0.0) * 10.0)
			if not pic.is_empty() and ORDER.contains(word[i]):
				var h: float = pic.h * part
				draw_texture_rect_region(pic.tex, Rect2(at - Vector2(pic.ox, pic.oy) / pic.den, Vector2(pic.w, h) / pic.den),
					Rect2(ORDER.find(word[i]) * pic.w, 0, pic.w, h), white)
			elif part >= 1.0:
				draw_string_outline(f, at, word[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, 4, ink)
				draw_string(f, at, word[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, white)
			else:                    # a thick stroke that grows
				draw_line(at + Vector2(4, -13), at + Vector2(4, -13 + 13 * minf(part * 2.0, 1.0)), white, 4.0)
				if part > 0.5:
					draw_line(at + Vector2(4, -7), at + Vector2(4 + 9 * (part * 2.0 - 1.0), -7), white, 4.0)
			if part >= 1.0 and (pic.is_empty() or not ORDER.contains(word[i])):      # wet paint runs; the painted letters have runs of their own
				draw_line(at + Vector2(5 + i % 3 * 3, 0), at + Vector2(5 + i % 3 * 3, 3 + (i * 5) % 6), Color(white, 0.8 * a), 1.4)
		if _smear > 0 and _smear < word.length() and k < word.length():
			var s := Vector2(_smear * 15.0 + 5.0, -8.0)
			draw_polyline(PackedVector2Array([s, s + Vector2(5, 7), s + Vector2(3, 17), s + Vector2(8, 25)]), white, 3.0)

## A bucket upside down over somebody's head, and what was in it.
class Bucket extends Node2D:
	func _ready() -> void:
		z_index = 1

	func _draw() -> void:
		draw_colored_polygon(PackedVector2Array([Vector2(-8, -36), Vector2(8, -36), Vector2(6, -52), Vector2(-6, -52)]), Color("1a1226"))
		draw_colored_polygon(PackedVector2Array([Vector2(-7, -37), Vector2(7, -37), Vector2(5, -51), Vector2(-5, -51)]), Color("9aa2b0"))
		for i in 4:
			draw_line(Vector2(-6 + i * 4, -37), Vector2(-6 + i * 4, -32 + (i * 7) % 9), Color("f4f1e6"), 2.6)

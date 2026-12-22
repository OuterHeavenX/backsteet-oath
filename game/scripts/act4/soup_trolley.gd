extends NPC
## Mags's soup on its way to the night cleaners. The trolley rolls along its way on its own while Nico is beside it, and the Front
## Desk would rather see it on its side: whoever hits an escorted neighbour hits it too (`escort`). A blow takes no health, it
## tips the thing a little further, and the bowls chatter louder. The job around it is in jobs_town.gd.

const STEEL := Color(0.74, 0.78, 0.84)
const STEEL_DARK := Color(0.42, 0.46, 0.54)
const CHINA := Color(0.95, 0.95, 0.92)
const SOUP := Color(0.86, 0.50, 0.20)
const INK := Color(0.10, 0.07, 0.15)
const LATE := "a4_bell_out & !act4_done"      # lobby.gd: the tower after hours has another light
const TURN := 1.8              # units of way from one picture of the wheels to the next (4 of them go round)

var way: Array = []            # the points it rolls along, from west to east
var at := Vector2.ZERO         # where it is; nobody moves it but itself
var tip := 0.0                 # 0 stands, 1 lies
var blow := 0.2                # what one blow does
var speed := 38.0
var near := 90.0
var going := true              # false: a scene has it
var over := false
var v := 0.0
var _safe := 0                 # ticks until the next blow counts
var _side := 1.0
var _shake := 0.0
var _fall := 0.0
var _clock := 0.0
var _beat := 0
var _pic := ""                 # its photograph in the light of this room (tools/scenery/things/town.py), "" = drawn below

static func put(r: Node, where: Vector2, points: Array) -> NPC:
	var s = new()
	s.room = r
	s.setup_npc("trolley", "mags", where, {"mode": "leave", "talk": false, "escort": true, "hp": 9999})
	s.way = points
	s.at = where
	s.half_w = 17.0
	s.height = 36.0
	s.heavy = true
	s.visual.visible = false       # it borrows somebody's bones, not her looks
	s.shadow.scale = Vector2.ONE * s._shadow_base * 1.7
	s._pic = _picture(r)
	r.add_actor(s)
	r.npcs.append(s)
	return s

static func _picture(r: Node) -> String:
	var id := "trolley_lobby" if r.room_id == "up_lobby" else "trolley_plaza"
	if GameState.check(LATE) and SpriteLib.has_thing(id + "_late"):
		id += "_late"
	return id if SpriteLib.has_thing(id) else ""

## The point of the way at `x`.
static func on_way(points: Array, x: float) -> Vector2:
	if x <= points[0].x:
		return points[0]
	for i in range(1, points.size()):
		if x <= points[i].x:
			return points[i - 1].lerp(points[i], (x - points[i - 1].x) / (points[i].x - points[i - 1].x))
	return points[-1]

func arrived() -> bool:
	return at.x >= way[-1].x - 0.5

func tick() -> void:
	_clock += DT
	_safe = maxi(0, _safe - 1)
	_shake = move_toward(_shake, 0.0, DT * 1.2)
	if over:
		_fall = minf(1.0, _fall + DT * 2.4)
	var p: Player = room.player
	var go: bool = going and not over and not room.cutscene and not arrived() and p != null and not p.dead and p.position.distance_to(at) <= near
	v = move_toward(v, speed if go else 0.0, speed * DT * 3.0)
	if v > 0.0 and not over:
		at = on_way(way, at.x + v * DT)
		facing = 1
		_beat -= 1
		if _beat <= 0:
			_beat = 44
			Audio.sfx("cart", -20.0)
			Audio.sfx("plates", lerpf(-27.0, -11.0, tip), 0.12)
	position = at
	_update_visual()

func _update_visual() -> void:
	modulate = room.light_at(at) if _pic == "" and room and room.has_method("light_at") else Color.WHITE
	if _pic != "" and over:
		shadow.modulate.a = 1.0 - _fall              # it does not stand there any more; what lies there has its own
	queue_redraw()

func receive_hit(_attacker: Actor, _d: Dictionary, _raw: float, dir: int) -> String:
	if over or _safe > 0 or not going or room.cutscene or room.player == null or room.player.hp <= 0:      # with him down it is over anyway
		return "miss"
	_safe = 42
	_side = float(dir) if dir != 0 else 1.0
	_shake = 1.0
	tip = minf(1.0, tip + blow)
	Audio.sfx("plates", lerpf(-10.0, 0.0, tip), 0.1)
	Audio.sfx("tin_hit", -8.0)
	room.spawn_debris("splash", at + Vector2(dir * 8.0, -20.0))
	if tip >= 0.995:
		tip = 1.0
		over = true
		going = false
		v = 0.0
	return "hit"

func _anim_for_state() -> Array:
	return ["idle", "loop", 0]

# ---------------------------------------------------------------- what it looks like
func _oval(c: Vector2, r: Vector2, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 22:
		pts.append(c + Vector2(cos(TAU * i / 22.0) * r.x, sin(TAU * i / 22.0) * r.y))
	draw_colored_polygon(pts, col)

func _bowl(c: Vector2) -> void:
	draw_colored_polygon(PackedVector2Array([c + Vector2(-3.4, -2.2), c + Vector2(3.4, -2.2), c + Vector2(1.8, 0.8), c + Vector2(-1.8, 0.8)]), CHINA)
	draw_line(c + Vector2(-3.4, -2.2), c + Vector2(3.4, -2.2), Color(0.76, 0.78, 0.82), 0.7, true)

func _draw() -> void:
	if over:
		_spilled()
	var rolls := minf(v / maxf(speed, 1.0), 1.0)
	var a := _side * (tip * 0.24 + sin(_clock * 17.0) * 0.10 * _shake) + sin(_clock * 9.0) * 0.012 * rolls * (1.0 + 3.0 * tip)
	if over:
		a = _side * lerpf(0.26, 1.45, _fall * _fall)
	var foot := Vector2(_side * 14.0, 0.0)         # it goes over the wheels of that side
	if _pic != "":
		_painted(Transform2D(a, foot - foot.rotated(a)), rolls)
		return
	draw_set_transform(foot - foot.rotated(a), a, Vector2.ONE)
	var wheel := sin(_clock * 14.0) * 1.3 * rolls    # one wheel has opinions
	for w in [Vector2(-13, -3), Vector2(13.0 + wheel, -3.0 - absf(wheel) * 0.4)]:
		draw_circle(w, 3.2, Color(0.12, 0.12, 0.15))
		draw_circle(w, 1.3, STEEL)
	draw_rect(Rect2(-17, -9, 34, 2.4), STEEL_DARK)
	for x in [-16.0, 14.6]:
		draw_rect(Rect2(x, -25, 1.6, 17), STEEL_DARK)
	draw_rect(Rect2(-18, -26, 36, 2.6), STEEL)
	draw_polyline(PackedVector2Array([Vector2(-18, -25), Vector2(-23, -30), Vector2(-23, -33)]), STEEL, 1.6, true)
	var rattle := (0.25 + 1.3 * tip) * rolls + 1.6 * _shake
	if not over:
		for i in 12:                                 # twelve bowls: four below, eight beside the pot
			var c := Vector2(-11.0 + i * 7.2, -9.6) if i < 4 else Vector2(6.0 + (i % 2) * 7.4, -27.4 - floorf((i - 4) / 2.0) * 2.3)
			_bowl(c + Vector2(sin(_clock * 31.0 + i * 2.1), cos(_clock * 37.0 + i * 1.7)) * rattle * 0.5)
	draw_rect(Rect2(-15, -41, 17, 15), STEEL)        # the pot
	draw_rect(Rect2(-15, -41, 4, 15), Color(0.90, 0.93, 0.97))
	draw_rect(Rect2(-1, -41, 3, 15), STEEL_DARK)
	for x in [-16.6, 3.6]:
		draw_arc(Vector2(x, -35), 2.0, 0.0, TAU, 14, STEEL_DARK, 1.0, true)
	_oval(Vector2(-6.5, -41), Vector2(8.5, 2.2), STEEL_DARK)
	if not over:
		_oval(Vector2(-6.5, -40.7), Vector2(7.2, 1.6), SOUP)
	draw_line(Vector2(-5, -41), Vector2(-9.0 + sin(_clock * 11.0) * rattle, -51), STEEL, 1.4, true)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if over:
		return
	for i in 4:                                      # steam
		var k := fposmod(_clock * 0.42 + i * 0.25, 1.0)
		draw_circle(Vector2(-6.5 + sin(k * 5.0 + i * 2.0) * 3.0 + a * 40.0, -43.0 - k * 20.0), 2.0 + k * 4.5, Color(1, 1, 1, 0.17 * sin(k * PI)))
	if tip > 0.0:
		_level(Vector2(0, -60))

## The photograph on its wheels; the bowls, the ladle and the steam are on their own, as before. Once it lies there is another one.
func _painted(at_foot: Transform2D, rolls: float) -> void:
	if over and _fall >= 1.0:
		SpriteLib.draw_thing(self, _pic.replace("trolley", "tipped"), 0 if _side > 0.0 else 1)
		return
	draw_set_transform_matrix(at_foot)
	SpriteLib.draw_thing(self, _pic, int(at.x / TURN))
	var rattle := (0.25 + 1.3 * tip) * rolls + 1.6 * _shake
	if not over:
		for i in 12:                                 # four below, eight beside the pot
			var c := Vector2(-11.0 + i * 7.2, -7.6) if i < 4 else Vector2(5.4 + (i % 2) * 8.0, -26.0 - floorf((i - 4) / 2.0) * 2.4)
			SpriteLib.draw_thing(self, "soup_bowl", 0, c + Vector2(sin(_clock * 31.0 + i * 2.1), cos(_clock * 37.0 + i * 1.7)) * rattle * 0.5, _dusk())
	draw_set_transform_matrix(at_foot * Transform2D(sin(_clock * 11.0) * rattle * 0.10, Vector2(-5.0, -41.4)))
	SpriteLib.draw_thing(self, "soup_ladle", 0, Vector2.ZERO, _dusk())
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if over:
		return
	var soft: Texture2D = SpriteLib.tex("res://assets/fx2/glow_soft.png")
	for i in 5:                                      # steam
		var k := fposmod(_clock * 0.36 + i * 0.2, 1.0)
		var p := at_foot * Vector2(-6.5, -44.0) + Vector2(sin(k * 5.0 + i * 2.0) * 3.4, -k * 22.0)
		var r := (3.0 + k * 6.0) * Vector2.ONE * 1.6
		if soft:
			draw_texture_rect(soft, Rect2(p - r, r * 2.0), false, Color(1, 1, 1, 0.30 * sin(k * PI)))
	if tip > 0.0:
		_level(Vector2(0, -60))

## Bowls, ladle and soup have one picture only; after hours they take the light with a tint.
func _dusk() -> Color:
	return Color(0.86, 0.78, 0.90) if _pic.ends_with("_late") else Color.WHITE

## How far it may still lean, without a word: a spirit level.
func _level(c: Vector2) -> void:
	var from := -PI * 0.5 - 0.9
	var mid := c + Vector2(0, 8)
	for look in [[INK, 6.6, 1.8], [Color(0.32, 0.28, 0.40), 3.6, 1.8], [Color(0.55, 0.85, 0.50).lerp(Color(1.0, 0.36, 0.26), tip), 3.6, 1.8 * tip]]:
		draw_arc(mid, 13.0, from, from + look[2], 24, look[0], look[1], true)
		for end in [from, from + look[2]]:           # round ends
			draw_circle(mid + Vector2.from_angle(end) * 13.0, look[1] * 0.5, look[0], true, -1.0, true)

func _spilled() -> void:
	var k := clampf(_fall * 1.6 - 0.5, 0.0, 1.0)
	if _pic != "":
		for i in 4:                                  # the shadow of what lies there
			_oval(Vector2(_side * 34.0, -1.0), Vector2(34.0, 7.0) * (1.0 - 0.13 * i) * _fall, Color(0.05, 0.03, 0.11, 0.12))
		if k > 0.02:
			draw_set_transform(Vector2(_side * (36.0 + 10.0 * k), 3.0), 0.0, Vector2(_side * k, k))
			SpriteLib.draw_thing(self, "soup_spill", 0, Vector2.ZERO, _dusk())
		for i in 12:                                 # they fly, then they lie: every third one on its face
			var down := Vector2(_side * (12.0 + (16.0 + i * 5.3) * k), 3.0 + ((i * 7) % 11) - sin(k * PI) * (9.0 + i % 4 * 3.0))
			draw_set_transform(down, _side * (1.0 - k) * (2.0 + i % 3), Vector2.ONE)
			SpriteLib.draw_thing(self, "soup_bowl", 0 if k < 0.6 else 3 if i % 3 == 0 else 2, Vector2.ZERO, _dusk())
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		return
	_oval(Vector2(_side * (30.0 + 8.0 * k), 3.0), Vector2(34.0, 7.0) * k, SOUP.darkened(0.15))
	_oval(Vector2(_side * (28.0 + 8.0 * k), 2.0), Vector2(27.0, 4.6) * k, SOUP)
	for i in 12:
		var far := (16.0 + i * 5.3) * k
		_bowl(Vector2(_side * (12.0 + far), 1.0 + ((i * 7) % 11) - sin(k * PI) * (9.0 + i % 4 * 3.0)))

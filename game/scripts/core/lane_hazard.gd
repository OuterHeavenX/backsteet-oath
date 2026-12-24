class_name LaneHazard
extends Node2D
## A marked piece of ground that warns first and then does something to everybody who still stands in it, friend and foe alike.
## Strips and rings: the tide, the fountain, flying trays, Birdie's barrels, the rolling shelves, the wrecking ball.
## The room ticks it, so it waits during hit-stop, menus and conversations.
##
##   LaneHazard.strip(room, Rect2(0, 305, 1440, 39), {"warn": 70, "act": "push", "push": Vector2(90, 0), "over": 60})
##   var h := LaneHazard.ring(room, spot, Vector2(44, 18), {"warn": 72, "lock": 36, "follow": room.player, "share": 0.14})
##   var caught: Array = await h.struck
##
## Keys of the options:
##   warn     ticks of warning: a number (Relaxed makes it longer, the band of a strong save may shorten it) or [normal, relaxed]
##   lock     the last ticks of the warning: the mark turns red and stops following
##   follow   whoever the mark follows until it locks, at most `speed` units per second
##   active   ticks it stays dangerous after the warning; everybody is caught once
##   front    units per second: instead of the whole strip at once, a front runs along `arrow` (a ball, a shelf); see front_x()
##   act      "hit" (knocked down), "launch" (thrown straight up), "push" (carried by `push` within `over` ticks, no damage),
##            "mark" (only the mark, the owner decides what happens)
##   share    damage as a share of the victim's full health, `boss_share` for bosses (default: 0.6 of it)
##   jump     whoever is higher than this many units is safe (0 = jumping does not help)
##   team     only fighters of this team; `skip`: these never
##   look     "danger", "gold" (an invitation), "water", "hers" (pink with stripes), "his" (blue); `stripes` adds stripes
##   cue      "fill" (the mark fills up) or "close" (a second ring closes on it, for a timed press)
##   arrow    the direction it comes from or carries to, shown by moving chevrons
##   sfx      at the strike; warn_sfx when it appears; lock_sfx when it locks
##   rain     false = it catches Nico in a dry room too (Room.dry): what is neither water nor falls nor rolls
##   on_catch called with (fighter) for everybody it reaches

signal locked
signal struck(who: Array)       # when it is over: everybody it caught

const LOOKS := {"danger": Color(1.0, 0.72, 0.26), "gold": Color(0.98, 0.80, 0.30), "water": Color(0.62, 0.92, 1.0),
	"hers": Color(1.0, 0.42, 0.70), "his": Color(0.38, 0.62, 1.0)}
const FRONT_HALF := 26.0

var room: Node
var is_ring := false
var half := Vector2(40, 14)      # half width and half depth on the ground
var warn := 70
var lock := 0
var active := 2
var act := "hit"
var share := 0.10
var boss_share := -1.0
var push := Vector2.ZERO
var over := 40
var kb := 130.0
var launch := 190.0
var jump := 12.0
var front := 0.0
var follow: Node2D
var speed := 150.0
var team := -1
var skip: Array = []
var tint := Color.WHITE
var stripes := false
var wet := false                 # look "water": ground that bubbles and shimmers instead of a coloured band
var cue := "fill"
var arrow := Vector2.ZERO
var sfx := ""
var lock_sfx := ""
var on_catch := Callable()
var t := 0
var caught: Array = []
var over_now := false
var rain := true
var _missed := false             # .. and has just missed him
var _entry: Dictionary = {}
var _carried: Array = []         # act "push": [fighter, ticks left]

static func strip(r: Node, area: Rect2, o: Dictionary = {}) -> LaneHazard:
	var h := LaneHazard.new()
	h.position = area.get_center()
	h.half = area.size * 0.5
	h._begin(r, o)
	# out of a strip one has to walk, and Nico changes lanes slowly: a strong save never shortens it below 70 ticks
	if not o.get("warn", 70) is Array:
		h.warn = maxi(h.warn, mini(70, int(o.get("warn", 70))))
	return h

static func ring(r: Node, at: Vector2, radius: Vector2, o: Dictionary = {}) -> LaneHazard:
	var h := LaneHazard.new()
	h.is_ring = true
	h.position = at
	h.half = radius
	h._begin(r, o)
	return h

## Warning time in ticks. One number is a normal game's: Relaxed gets more of it, the strongest saves a little less.
static func warning(v) -> int:
	var relaxed := Settings.difficulty == "relaxed"
	if v is Array:
		return int(v[1] if relaxed else v[0])
	var k := Content.tune("act4", "relaxed_timer", 1.35) if relaxed else GameState.band_value("warn", 1.0)
	return maxi(1, int(round(float(v) * k)))

func _begin(r: Node, o: Dictionary) -> void:
	room = r
	warn = int(round(warning(o.get("warn", 70)) * float(r.warn_mult)))
	for k in ["lock", "active", "act", "share", "boss_share", "push", "over", "kb", "launch", "jump", "front", "follow", "speed", "team",
			"skip", "stripes", "cue", "arrow", "sfx", "lock_sfx", "on_catch", "rain"]:
		if o.has(k):
			set(k, o[k])
	var look: String = o.get("look", "danger")
	tint = LOOKS.get(look, LOOKS.danger)
	stripes = stripes or look == "hers"
	wet = look == "water"
	if boss_share < 0.0:
		boss_share = share * 0.6
	if act == "launch" and not o.has("kb"):
		kb = 30.0
		launch = maxf(launch, 250.0)
	if front > 0.0:
		active = int(ceil((half.x * 2.0 + FRONT_HALF * 2.0) / front * 60.0))
	elif act == "push":
		active = maxi(active, over)
	z_index = -5                 # on the ground: above the painted room, below everybody
	_entry = {"pos": position, "t_end": room.ticks + warn + active, "rx": half.x, "ry": half.y}
	room.hazards.append(_entry)
	room.lane_hazards.append(self)
	room.add_child(self)
	if o.has("warn_sfx"):
		Audio.sfx(str(o.warn_sfx), -4.0)

func tick() -> void:
	if over_now:
		return
	t += 1
	_entry.t_end = room.ticks + maxi(1, warn + active - t)
	if t <= warn:
		if follow and is_instance_valid(follow) and t <= warn - lock:
			var d := follow.position - position
			position += d.limit_length(speed * Actor.DT)
			_entry.pos = position
		if lock > 0 and t == warn - lock + 1:
			locked.emit()
			if lock_sfx != "":
				Audio.sfx(lock_sfx, -3.0)
		if t % 2 == 0:
			queue_redraw()
		return
	if t == warn + 1:
		if sfx != "":
			Audio.sfx(sfx)
		queue_redraw()
	if t <= warn + active:
		_reach()
	_carry()
	if t > warn + active and _carried.is_empty():
		finish()
	elif t % 2 == 0:
		queue_redraw()

## Where the front stands now (option `front`): the owner puts the ball or the shelf there.
func front_x() -> float:
	var run := (t - warn) / 60.0 * front - FRONT_HALF
	return position.x - half.x + run if arrow.x >= 0.0 else position.x + half.x - run

func hot() -> bool:
	return t > warn - lock

## Is this fighter inside right now (with both feet on the ground, unless jumping does not help)?
func holds(a: Actor) -> bool:
	if jump > 0.0 and a.z > jump:
		return false
	var d := a.position - position
	if is_ring:
		return pow(d.x / maxf(half.x + a.half_w * 0.35, 1.0), 2.0) + pow(d.y / maxf(half.y, 1.0), 2.0) <= 1.0
	if absf(d.x) > half.x + a.half_w * 0.35 or absf(d.y) > half.y:
		return false
	return front <= 0.0 or absf(a.position.x - front_x()) <= FRONT_HALF

func _reach() -> void:
	if act == "mark":
		return
	for a in room.actors.duplicate():
		if a in caught or a in skip or a.team == Actor.TEAM_NEUTRAL or (team >= 0 and a.team != team) or a.dead:
			continue
		if not holds(a):
			continue
		if rain and room.dry and a == room.player:
			if not _missed:
				_missed = true
				room.spared.emit(self)
			continue
		if act == "push":
			if a.state in ["carried", "thrown", "removed"]:
				continue
			caught.append(a)
			_carried.append([a, over])
		else:
			if not a.is_hittable():
				continue
			var full: float = float(a.max_hp) * (boss_share if a.is_boss else share)
			var dir := 1 if a.position.x >= position.x else -1
			if arrow.x != 0.0:
				dir = 1 if arrow.x > 0.0 else -1
			var d := {"power": 0.0, "kb": kb, "launch": launch, "knockdown": true, "unblockable": true, "hitstun": 30,
				"sfx": "punch_heavy", "fx": "hit_heavy", "hitstop": 5, "shake": 2}
			if a.receive_hit(room.hazard_actor, d, full / a.defense_factor(), dir) == "miss":
				continue
			caught.append(a)
		if on_catch.is_valid():
			on_catch.call(a)

func _carry() -> void:
	_carried = _carried.filter(func(c): return is_instance_valid(c[0]))      # (first: whoever has left the room cannot even be put into a typed variable)
	for c in _carried:
		var a: Actor = c[0]
		c[1] -= 1
		if not a.dead:
			var x := a.position.x
			a.position = room.move_actor(a, push / float(maxi(over, 1)))
			a.position.x = clampf(a.position.x, minf(x, room.edge_west() + 8.0), maxf(x, room.edge_east() - 8.0))      # never out of the room
	_carried = _carried.filter(func(c): return c[1] > 0)

## Takes the mark away before it strikes.
func cancel() -> void:
	if not over_now:
		finish()

func finish() -> void:
	over_now = true
	room.lane_hazards.erase(self)
	room.hazards.erase(_entry)
	struck.emit(caught)
	queue_free()

# ---------------------------------------------------------------- the mark on the ground
func _draw() -> void:
	var k := clampf(float(t) / float(maxi(warn, 1)), 0.0, 1.0)
	var red := hot() and lock > 0 or t > warn
	var c := CombatMarks.DANGER_COL if red and tint == LOOKS.danger else tint
	var pulse := 0.5 + 0.5 * sin(t * (0.6 if red else 0.26)) * Settings.flash
	if is_ring:
		_draw_ring(c, k, pulse)
	elif wet:
		_draw_wet(c, k, pulse)
	else:
		_draw_strip(c, k, pulse)

func _ellipse(r: Vector2) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 41:
		var a := TAU * float(i) / 40.0
		pts.append(Vector2(cos(a) * r.x, sin(a) * r.y))
	return pts

func _draw_ring(c: Color, k: float, pulse: float) -> void:
	var edge := _ellipse(half)
	draw_colored_polygon(edge.slice(0, 40), Color(c, 0.12 + 0.10 * pulse))
	if cue == "close":
		var r := _ellipse(half * (1.0 + 1.9 * (1.0 - k)))
		draw_polyline(r, Color(CombatMarks.INK, 0.5), 3.4, true)
		draw_polyline(r, Color(1.0, 0.97, 0.86, 0.95), 1.8, true)
	elif k > 0.03:
		draw_colored_polygon(_ellipse(half * k).slice(0, 40), Color(c, 0.24))
	draw_polyline(edge, Color(CombatMarks.INK, 0.55), 3.6, true)
	draw_polyline(edge, Color(c, 0.75 + 0.25 * pulse), 2.0, true)

## Where water is about to come: beads of water run along the border, chevrons of foam show which way it will carry, and
## where it will shoot up (no `arrow`) holes in the ground gargle higher and higher, with rings around them.
func _draw_wet(c: Color, k: float, pulse: float) -> void:
	var x0 := maxf(-half.x, room.cam_left() - 20.0 - position.x)
	var x1 := minf(half.x, room.cam_right() + 20.0 - position.x)
	if x1 - x0 < 8.0:
		return
	var now := t > warn
	var white := Color(0.95, 0.99, 1.0)
	var s := 1.0 if arrow.x >= 0.0 else -1.0
	for i in 3:                                               # a wet patch with soft borders
		var g := (2 - i) * 3.0
		draw_rect(Rect2(x0 + (g if x0 <= -half.x else 0.0), -half.y + g, x1 - x0 - (g if x0 <= -half.x else 0.0) - (g if x1 >= half.x else 0.0), half.y * 2.0 - g * 2.0),
			Color(c, (0.045 + 0.02 * pulse + (0.07 if now else 0.0)) * (1.0 - k if arrow != Vector2.ZERO else 1.0)))
	if arrow == Vector2.ZERO:
		for j in 3:
			var y := -half.y + 18.0 + j * (half.y - 18.0)
			for i in 3:
				var n := i + j * 3
				var x := -half.x + 10.0 + i * (half.x - 10.0)
				for r in 2:
					var f := fposmod(t / 34.0 + n * 0.37 + r * 0.5, 1.0)
					draw_set_transform(Vector2(x, y), 0.0, Vector2(1.0, 0.40))
					draw_arc(Vector2.ZERO, 3.0 + 11.0 * f, 0.0, TAU, 20, Color(white, (1.0 - f) * (0.35 + 0.45 * k)), 1.6, true)
				draw_circle(Vector2.ZERO, 3.6, Color(CombatMarks.INK, 0.62), true, -1.0, true)
				draw_set_transform(Vector2.ZERO)
				if not now:
					var up := (2.0 + 13.0 * k * k) * (0.55 + 0.45 * absf(sin(t * 0.31 + n * 1.9)))
					draw_line(Vector2(x, 0.0 + y), Vector2(x, y - up), Color(c, 0.55), 4.2, true)
					draw_line(Vector2(x, y), Vector2(x, y - up * 0.9), Color(white, 0.9), 1.8, true)
					draw_circle(Vector2(x, y - up), 1.6 + 1.2 * k, Color(white, 0.9), true, -1.0, true)
	else:
		var h := minf(half.y * 0.42, 8.0)
		var x := x0 - fposmod(x0 - t * (3.2 if now else 1.4) * s, 64.0)
		while x < x1 + 12.0:
			if x > -half.x + 10.0 and x < half.x - 6.0:
				for i in 2:                                   # two strokes of foam behind each other
					var q := PackedVector2Array([Vector2(x - (h + i * 7.0) * s, -h), Vector2(x - i * 7.0 * s, 0), Vector2(x - (h + i * 7.0) * s, h)])
					draw_polyline(q, Color(CombatMarks.INK, 0.30 - i * 0.12), 4.6 - i, true)
					draw_polyline(q, Color(white, (0.60 + 0.35 * pulse) * (1.0 - i * 0.55)), 2.8 - i * 0.8, true)
			x += 64.0
	# the border: small dashes, every one on its way
	var step := 11.0
	var shift := fposmod(t * 0.45 * s, step)
	for side in ([-1.0] if arrow != Vector2.ZERO else [-1.0, 1.0]):
		var x := floorf(x0 / step) * step + shift
		while x <= x1:
			if absf(x) <= half.x - 2.5:
				_dash(Vector2(x, half.y * side + sin(x * 0.21 + t * 0.11) * 0.7), Vector2(2.6, 0), pulse, white)
			x += step
		if arrow == Vector2.ZERO:
			var y := -half.y + shift * 0.6
			while y <= half.y:
				_dash(Vector2(half.x * side, y), Vector2(0, 1.7), pulse, white)
				y += step * 0.6

func _dash(at: Vector2, to: Vector2, pulse: float, white: Color) -> void:
	draw_line(at - to + Vector2(0, 0.7), at + to + Vector2(0, 0.7), Color(CombatMarks.INK, 0.45), 3.2, true)
	draw_line(at - to, at + to, Color(white, 0.72 + 0.28 * pulse), 1.7, true)

func _draw_strip(c: Color, k: float, pulse: float) -> void:
	var a := Rect2(-half, half * 2.0)
	draw_rect(a, Color(c, 0.10 + 0.08 * pulse))
	var deep := half.y * k                                    # fills from the middle of the lane to its edges
	draw_rect(Rect2(-half.x, -deep, half.x * 2.0, deep * 2.0), Color(c, 0.16))
	if stripes:
		var w := half.y * 0.9
		var x := -half.x
		while x + w * 2.0 < half.x:
			draw_colored_polygon(PackedVector2Array([Vector2(x, half.y), Vector2(x + w * 0.7, half.y), Vector2(x + w * 1.7, -half.y), Vector2(x + w, -half.y)]), Color(c, 0.22))
			x += w * 1.6
	if arrow != Vector2.ZERO:
		var s := 1.0 if arrow.x >= 0.0 else -1.0
		var h := minf(half.y * 0.45, 9.0)
		var x := -half.x + fposmod(float(t) * 1.6 * s, 64.0)
		while x < half.x - 6.0:
			if x > -half.x + 8.0:
				draw_polyline(PackedVector2Array([Vector2(x - h * s, -h), Vector2(x, 0), Vector2(x - h * s, h)]), Color(1, 0.97, 0.86, 0.5 + 0.3 * pulse), 2.4, true)
			x += 64.0
	for y in [-half.y, half.y]:
		draw_line(Vector2(-half.x, y), Vector2(half.x, y), Color(CombatMarks.INK, 0.5), 3.2, true)
		draw_line(Vector2(-half.x, y), Vector2(half.x, y), Color(c, 0.7 + 0.3 * pulse), 1.8, true)

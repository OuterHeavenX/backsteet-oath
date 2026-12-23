extends BtGuest
## Otto Kragg, a bowler from when he was six (docs/after_hours/2_bigtop.md 8.4). COMING THROUGH!: a strip from him to the curb behind Nico
## follows Nico's lane, turns red, and he runs along it like a bull. Has he hit somebody, he stops at the curb and pants. Has he hit nobody,
## he cannot stop: OVERBOARD!, and the front row hands him back. It stands in place of his old charge.

const CURB := 24.0                   # so close to the edge he brakes, or does not

var lane: LaneHazard
var overs := 0
var looks := false                   # the camera has gone along with him

func setup() -> void:
	super()
	words = "bt_otto"
	b.combo_limit = 7

func begin() -> void:
	super()
	_curb_rests(true)

func due() -> int:
	return clock_of("bull")

func moves() -> Array:
	return super().filter(func(m): return m[0] != "otto_charge")

func update() -> void:
	super()
	if b.phase == 1 and frac() <= float(Content.tune("ngplus", "otto_rage_at", 0.65)):
		b.phase = 2
		b.ai_speed *= 1.15
		b.walk_speed = b.ai_speed
		room.float_text(b.position + Vector2(0, -70), "Otto's getting angry!", Color(1, 0.5, 0.3))

## He brings the rule of his evening along: until he is out it is his curb.
func _curb_rests(on: bool) -> void:
	var r: BtRule = tent.rule("curb")
	if r != null:
		r.resting = on

func tap_out() -> void:
	_curb_rests(false)
	super()

func clear() -> void:
	super()
	away(lane)
	lane = null
	if is_instance_valid(b):
		if looks:
			room.release_camera()
		b.led = Vector2.ZERO
		if b.state == "attack" and b.atk_id == "otto_bull":
			b.set_state("idle")
	looks = false

# ---------------------------------------------------------------- COMING THROUGH!
func trick() -> void:
	tell(0)
	Audio.sfx("tell_heavy", -2.0, 0.0)
	var follow: Array = pair("bull", "follow")
	var red: Array = pair("bull", "red")
	var dir := 1 if nico().position.x >= b.position.x else -1
	lane = LaneHazard.strip(room, _to_the_curb(dir), {"warn": [follow[0] + red[0], follow[1] + red[1]], "lock": LaneHazard.warning(red),
			"act": "mark", "active": 1 << 20, "arrow": Vector2(dir, 0), "lock_sfx": "tell_break"})
	tent.hint_once("bt_hint_3b")
	var d := Content.attack("otto_bull").duplicate()
	var speed := float(d.get("move", 270.0))
	d.erase("move")                       # he keeps his speed: a blow of the usual kind would tire on the way
	d["startup"] = lane.warn
	d["active"] = 260
	d["armor"] = [0, lane.warn + 260]
	act = "off"
	firm = true
	b.heavy = true
	b.facing = dir
	b.start_attack("otto_bull", d)
	while lane.t < lane.warn:
		if not await ticks(1):
			return
		if b.state != "attack":
			return
		if lane.t % 14 == 1:
			room.spawn_fx("dust", b.position + Vector2(-dir * 8.0, 1), 0.0)
			Audio.sfx("salt_step", -4.0, 0.15)
		if not lane.hot():
			dir = 1 if nico().position.x >= b.position.x else -1
			b.facing = dir
			b.position.y = move_toward(b.position.y, clampf(nico().position.y, 232.0, 332.0), 1.5)
			_lay(dir)
	b.led = Vector2(dir * speed, 0)
	Audio.sfx("slam", -4.0)
	var x := b.position.x
	var stuck := 0
	while (edge(dir) - b.position.x) * dir > CURB and stuck < 12:
		if not await ticks(1):
			return
		if b.state != "attack":
			return
		stuck = stuck + 1 if absf(b.position.x - x) < 0.5 else 0
		x = b.position.x
		if room.ticks % 5 == 0:
			room.spawn_fx("dust", b.position + Vector2(-dir * 14.0, 1), 0.0)
	b.led = Vector2.ZERO
	b.vel = Vector2.ZERO
	var met := b.atk_targets > 0 or stuck >= 12
	b.set_state("idle")
	away(lane)
	firm = false
	if met:
		room.spawn_fx("sweat", Vector2(8, -b.height), 0.0, b, 40)
		await open_for(int(tn("bull", "pant", 60.0)), "cower")
	else:
		await _overboard(dir)

## The strip from him to the curb on that side.
func _to_the_curb(dir: int) -> Rect2:
	var half := tn("bull", "lane", 15.0)
	var x0 := minf(b.position.x, edge(dir))
	return Rect2(x0, b.position.y - half, absf(edge(dir) - b.position.x), half * 2.0)

func _lay(dir: int) -> void:
	var r := _to_the_curb(dir)
	lane.position = r.get_center()
	lane.half = r.size * 0.5
	lane.arrow = Vector2(dir, 0)

func _overboard(side: int) -> void:
	overs += 1
	var back := [null]
	_go_over(side, back)
	Audio.sfx("whoosh")
	for i in int(tn("curb", "arc", 34.0)):
		if not await ticks(1):
			return
		_watch(side)
	room.big_word("OVERBOARD!", Vector2(edge(side) - side * 110.0, 200.0), 1.2)
	room.shake(5)
	Audio.sfx("slam", 2.0)
	crowd()
	# what it costs him leaves him standing: nobody taps out in somebody's lap
	b.apply_damage(mini(int(b.max_hp * tn("bull", "cost", 0.12)), b.hp - 2), nico())
	show.count("bull")
	show.answer("otto")
	while back[0] == null:
		if not await ticks(1):
			return
		_watch(side)
	room.release_camera()
	looks = false
	b.invuln = 0
	tell(clampi(overs, 1, 3))
	await open_for(int(tn("bull", "open", 90.0)), "dizzy")

## Row A is just outside the picture of a fight: the camera looks over the curb after him, as far as Nico stays in the picture.
func _watch(side: int) -> void:
	looks = true
	var half: float = room.view_width() * 0.5
	var p := nico().position.x
	var x := edge(side) + side * (62.0 + 34.0 - half)
	room.focus_camera(maxf(x, p + 24.0 - half) if side < 0 else minf(x, p - 24.0 + half))

func _go_over(side: int, back: Array) -> void:
	back[0] = await tent.over_the_curb(b, side, int(tn("bull", "away", 150.0)))

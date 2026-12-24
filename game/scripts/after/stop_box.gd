extends LineKit
## SIGNAL BOX: three levers, a lamp over each: red, amber, green. The lamps show a row, he repeats it with ACTION or any blow at the lever,
## and no clock runs. Wrong: a buzzer, the row again; after the third mistake (or when he only stands there) the signalwoman does it
## herself. Right: CLEAR ROAD, the next doors pay one coin more.

const X := [494.0, 543.0, 592.0]
const COL := [Color(1.0, 0.30, 0.24), Color(1.0, 0.74, 0.24), Color(0.36, 1.0, 0.50)]
const WAITS := 1500                  # ticks without a hand on a lever, then she thinks he has gone

var row: Array = []
var levers: Array = []               # {thing, lamp, light, ring, on, pull}
var woman: NPC
var showing := true
var given := 0
var wrong := 0
var done := ""
var _rest := 0
var _idle := 0
var _pulled: Array = []

func setup() -> void:
	room.set_arena(ox, ox + LENGTH + 20.0)      # up to the iron rib: the third lever is not to stand in the edge of the picture
	var runs := int(line.book("line_ever").get("services", 0))
	for i in 3 + (1 if runs >= 5 else 0) + (1 if runs >= 15 else 0):
		var c := randi() % 3
		while i > 1 and row[i - 1] == c and row[i - 2] == c:      # never three times the same
			c = (c + 1) % 3
		row.append(c)
	if row.count(row[0]) == row.size():
		row[1] = (row[0] + 1) % 3
	for i in 3:
		var l := {"on": 0, "pull": 0}
		var where := at(X[i], 226)
		l["thing"] = thing("", where, {"size": Vector2(12, 34), "deep": 30.0, "hit": func(_who): _pulled.append(i)})
		l["arm"] = Arm.new()
		l.arm.col = COL[i]
		l.arm.pic = ["lever_red", "lever_amber", "lever_green"][i]
		l.thing.add_child(l.arm)
		l["lamp"] = thing("signal_lamp", at(X[i], 216), {"size": Vector2(12, 30), "frame": i, "lift": 52.0, "color": COL[i].darkened(0.2)})
		l["light"] = glow(at(X[i], 150), 44.0, 0.0, Vector2.ZERO, COL[i])
		l["pool"] = glow(at(X[i], 236), 50.0, 0.0, Vector2.ZERO, COL[i])
		l["ring"] = mark(at(X[i], 240), 21.0, 9.0, 0.5, COL[i])
		l.ring.visible = false
		levers.append(l)
		_lit(i, false)
	woman = figure("signals", "insp_weapon", at(440, 230), {"facing": 1})
	pose(woman, "attention")

func play() -> Dictionary:
	if not await wait(40) or not await _show():
		return {}
	if not await until(func(): return done != ""):
		return {}
	if done == "right":
		return await _right()
	return await _herself()

func tick() -> void:
	super()
	_rest -= 1
	for i in 3:
		var l: Dictionary = levers[i]
		if l.on > 0:
			l.on -= 1
			if l.on == 0:
				_lit(i, false)
		l.pull = maxi(0, l.pull - 1)
		l.arm.lean = lerpf(l.arm.lean, 1.0 if l.pull > 0 else 0.0, 0.35)
		if not showing:
			l.ring.look(COL[i], 21.0, 9.0, 0.45 + 0.25 * sin(t * 0.12))
	if showing or done != "":
		_pulled.clear()
		return
	_idle += 1
	if _idle > WAITS:
		done = "herself"
		_hide_rings()
	if not _pulled.is_empty() and _rest <= 0:
		_pulled.sort_custom(func(a, b): return absf(at(X[a]).x - nico.position.x - nico.facing * 14.0) < absf(at(X[b]).x - nico.position.x - nico.facing * 14.0))
		_pull(_pulled[0])
	_pulled.clear()

func _lit(i: int, on: bool) -> void:
	var l: Dictionary = levers[i]
	l.lamp.modulate = Color(1.25, 1.25, 1.25) if on else Color(0.34, 0.33, 0.38)
	if l.light.has("energy"):
		l.light["energy"] = 0.95 if on else 0.0
		l.pool["energy"] = 0.42 if on else 0.0

func _light(i: int, ticks: int) -> void:
	levers[i].on = ticks
	_lit(i, true)
	Audio.sfx("lamp_on", -4.0, 0.0, [0.84, 1.0, 1.26][i])

func _show() -> bool:
	showing = true
	given = 0
	_hide_rings()
	for c in row:
		_light(c, int(n("show", 34.0)))
		if not await wait(int(n("show", 34.0)) + 12):
			return false
	for i in 3:
		levers[i].ring.visible = true
		room.offer(_offer_of(i), short("sx_act_lever"), short("sx_act_lever"), levers[i].thing, func(): _pulled.append(i), Vector2(24, 34))
	showing = false
	_idle = 0
	_rest = 0
	return true

func _pull(i: int) -> void:
	_rest = 22                           # one lever for one blow, and a string of three is one lever as well
	_idle = 0
	levers[i].pull = 14
	Audio.sfx("breaker", -8.0)
	_light(i, 20)
	if row[given] == i:
		given += 1
		if given >= row.size():
			done = "right"
			_hide_rings()
		return
	wrong += 1
	Audio.sfx("deny")
	room.shake(2)
	_hide_rings()
	showing = true
	if wrong >= 3:
		done = "herself"
		_hide_rings()
		return
	shout_out(str(Content.enemies.gangs.insp.says.weapon[1 if wrong == 1 else 0]))
	_again()

func _again() -> void:
	if await wait(64):
		await _show()

func shout_out(text: String) -> void:
	room.call_out(woman, text, 1.7)

## A lever can be pulled as long as its ring is there: while she shows the row, no word stands on the button either.
func _offer_of(i: int) -> String:
	return "thing:%d" % levers[i].thing.get_instance_id()

func _hide_rings() -> void:
	for i in 3:
		levers[i].ring.visible = false
		room.withdraw(_offer_of(i))

func _right() -> Dictionary:
	if not await wait(24):
		return {}
	for i in 3:
		levers[i].on = 0
		_light(i, 200)
		levers[i].pull = 60
		if not await wait(7):
			return {}
	Audio.sfx("train_horn", -14.0)
	pose(woman, "salute")
	shout_out(str(line.own().says_more.cleared[1]))
	return {"coins": 1, "road": true} if await wait(66) else {}

## She has pulled them ten thousand times, and never for a train.
func _herself() -> Dictionary:
	shout_out(str(Content.enemies.gangs.insp.says.weapon[2]))
	if not await wait(50):
		return {}
	for c in row:
		var spot := at(X[c] - 18.0, 232)
		if not await until(func(): return step(woman, spot, 190.0), 200) and not alive():
			return {}
		woman.facing = 1
		woman.scripted_anim = ""
		pose(woman, "swing")
		levers[c].pull = 14
		Audio.sfx("breaker", -8.0)
		_light(c, 26)
		if not await wait(24):
			return {}
	woman.scripted_anim = ""
	pose(woman, "cap_fix")
	return {"coins": 0} if await wait(50) else {}

## An iron lever as tall as a hip, with the color of its lamp on the grip; it leans over when it is pulled.
class Arm extends Node2D:
	var col := Color.WHITE
	var pic := ""
	var lean := 0.0:
		set(v):
			if absf(v - lean) > 0.004:
				lean = v
				queue_redraw()
	func _draw() -> void:
		if SpriteLib.draw_thing(self, pic, clampi(roundi(lean * 2.0), 0, 2)):
			return
		draw_rect(Rect2(-9, -5, 18, 6), CombatMarks.INK)
		draw_rect(Rect2(-8, -4, 16, 4), Color(0.36, 0.34, 0.38))
		var tip := Vector2(0, -4) + Vector2(sin(lean * 0.9 - 0.25), -cos(lean * 0.9 - 0.25)) * 30.0
		draw_line(Vector2(0, -4), tip, CombatMarks.INK, 5.6, true)
		draw_line(Vector2(0, -4), tip, Color(0.62, 0.60, 0.64), 3.2, true)
		draw_circle(tip, 5.2, CombatMarks.INK, true, -1.0, true)
		draw_circle(tip, 4.0, col, true, -1.0, true)

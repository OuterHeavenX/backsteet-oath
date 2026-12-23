extends OddCall
## THE CAT ON THE ROOF: she runs from whoever comes near. Whoever sits down in the lawn chair and touches nothing has her on his lap.

const SPOTS := [250.0, 478.0, 600.0]       # the tomatoes, the mast, the end of the parapet
const FLOOR := 232.0                       # she walks along the wall, behind him
const CHAIR := Vector2(316, 222)
const FRONT := Vector2(316, 266)
const FAR := 200.0
const STEP := 40.0

var cat: AfterThing
var _spot := 0
var _runs := 0
var _busy := false                         # she is on her way
var _sat := false
var _purrs := false
var _t := 0
var _mark: CombatMarks.Zone

func dress() -> void:
	cat = AfterThing.put(room, "cat_sit", Vector2(SPOTS[0], FLOOR), {"size": Vector2(26, 24), "fps": 2.0, "color": Color("c8742c")})
	cat.flip = true

func _show(pic: String, fps: float) -> void:
	cat.pic = pic
	cat.fps = fps
	cat.queue_redraw()

func play() -> bool:
	head = [k.short("odd cat"), k.short("odd cat sub")]
	if await choose([{"word": k.short("odd sit"), "at": CHAIR, "reach": Vector2(28, 60), "stand": FRONT}]) < 0:
		return false
	_sat = true
	if is_instance_valid(_mark):
		_mark.queue_free()
	if not await _sit_still():
		return false
	head = ["", ""]
	_purrs = true
	cat.position = CHAIR + Vector2(nico.facing * 5.0, 1.0)
	cat.lift = 14.0
	_show("cat_lie", 1.0)
	if not await wait(70) or not await say(row.lap.slice(0, 3)):
		return false
	room.focus_camera(560.0, 1.45, 190.0)       # the white one, painted on the wall since the first day
	if not await say([row.lap[3]]) or not await quiet(100, 60) or not await say([row.lap[4]]):
		return false
	room.release_camera()
	return true

## Every 120 ticks without a touch she is a step nearer; any touch, and she is a step further away. But a cat makes up her own mind: after
## twenty seconds she comes whatever he does.
func _sit_still() -> bool:
	head = [k.short("odd still"), ""]
	nico.set_calm({"speed": 0.0, "pose": "sit", "keys": ["punch", "kick", "jump", "guard"], "act": false, "drop": false})
	await until(func(): return not _busy, 400)
	if not alive():
		return false
	nico.position = CHAIR
	var side := 1 if cat.position.x > CHAIR.x else -1
	nico.facing = side
	var steps := 0
	var t := 0
	var all := 0
	while alive():
		await get_tree().physics_frame
		if not alive() or get_tree().paused:
			continue
		all += 1
		t += 1
		if all == 80:
			radio(["tess_radio", "surprised", row.caps[2]], false)
		var touched := steering() or pressed()
		if touched and all > 20 and all < 1200:
			if t > 25:
				steps = maxi(0, steps - 1)
			t = 0
		if t >= 120:
			t = 0
			steps += 1
			if steps >= 4:
				return true
		var to := CHAIR.x + side * (FAR - STEP * steps)
		var going := absf(cat.position.x - to) > 1.0
		if going:
			cat.flip = to < cat.position.x
			cat.position.x = move_toward(cat.position.x, to, 1.1)
		elif cat.pic != "cat_sit":
			cat.flip = side > 0
		if going != (cat.pic == "cat_walk"):
			_show("cat_walk" if going else "cat_sit", 9.0 if going else 2.0)
	return false

func tick() -> void:
	_t += 1
	if _purrs and _t % 118 == 0:
		Audio.sfx("purr", -4.0, 0.0)
	if not _sat and not _busy and absf(nico.position.x - cat.position.x) < 70.0:
		_run()

func _run() -> void:
	_busy = true
	_runs += 1
	_spot = (_spot + 1) % SPOTS.size()
	if _runs <= 2:
		radio(["tess_radio", "neutral", row.caps[_runs - 1]], false)
	Audio.sfx("meow", -10.0) if _runs == 1 else Audio.sfx("slippers", -14.0)
	cat.flip = SPOTS[_spot] < cat.position.x
	_show("cat_walk", 14.0)
	if not await cat.move_to(SPOTS[_spot], 190.0):
		return
	_show("cat_sit", 2.0)
	cat.flip = true
	_busy = false
	if _runs == 2 and not _sat and alive():
		_mark = _ring(CHAIR + Vector2(0, 6))

## She follows him to the stairs.
func after() -> void:
	nico.position = FRONT
	cat.position = Vector2(FRONT.x + 26.0, FRONT.y - 4.0)
	cat.lift = 0.0
	cat.flip = true
	_show("cat_walk", 9.0)
	still()
	await until(func(): return _down(), 170)

func _down() -> bool:
	_towards(nico, Vector2(130, FRONT.y), PACE)
	cat.position.x = move_toward(cat.position.x, nico.position.x + 24.0, 1.05)
	return false

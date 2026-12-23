extends OddCall
## SINGING GOES FREE: he plays on his tins and Nico answers, PUNCH the low tin, KICK the high one. Two notes, three, four. Then Nico sings.
## Once.

const HIM := Vector2(486, 236)
const TINS := Vector2(424, 228)
const PLACE := Vector2(386, 240)
const VOICES := [Vector2(576, 156), Vector2(706, 176), Vector2(362, 150)]      # the barber, the man in the tub, the one with the tomato
const LOW := Color("ffcf5a")
const HIGH := Color("7ad0ff")

var him: NPC
var notes: Array = []                # 0 low, 1 high
var played := 0                      # how many of them have been heard ..
var answered := 0                    # .. and answered
var turn := ""                       # "his", "nicos"
var hums := 0
var _hit := [0.0, 0.0]

func dress() -> void:
	him = person("nc_toll", "moles_brawler", HIM, {"facing": -1, "hat": "miner"})
	him.scripted_anim = "idle"
	OddThings.draw(room, TINS, _tins, {"live": true})
	OddThings.draw(room, Vector2(TINS.x, 214.5), _board, {"live": true, "light": [60.0, Color(1.0, 0.8, 0.5), 0.4], "light_at": Vector2(0, -40)})
	OddThings.draw(room, Vector2(454, 250), func(n): _broom(n))

func _broom(n: CanvasItem) -> void:
	n.draw_line(Vector2(0, -34), Vector2(0, 58), CombatMarks.INK, 4.0, true)
	n.draw_line(Vector2(0, -34), Vector2(0, 58), Color("b07a48"), 2.2, true)
	OddThings.ink_box(n, Rect2(-7, 50, 14, 10), Color("c8a04a"))

## Two hundred tins, more or less: a wall of them, and two in front that are notes.
func _tins(n: CanvasItem) -> void:
	for r in 6:
		for i in 7 - r:
			var at := Vector2(-31 + r * 4.7 + i * 9.4, -r * 10.0)
			OddThings.ink_box(n, Rect2(at + Vector2(0, -9), Vector2(8, 9)), Color("9aa0ac") if (r + i) % 3 else Color("b8603c"))
			n.draw_rect(Rect2(at + Vector2(0, -6), Vector2(8, 3)), Color("e8dcc0"))
	for j in 2:
		var at := Vector2(-15 if j == 0 else 15, 11.0 - _hit[j] * 3.0)
		var s := Vector2(15, 17) if j == 0 else Vector2(11, 12)
		OddThings.ink_box(n, Rect2(at - Vector2(s.x * 0.5, s.y), s), [LOW, HIGH][j].lerp(Color.WHITE, _hit[j]))
		n.draw_rect(Rect2(at - Vector2(s.x * 0.5, s.y * 0.7), Vector2(s.x, s.y * 0.35)), Color("fff4e0"))

## The song as a row of dots, low and high; the words beside it say which thumb.
func _board(n: CanvasItem) -> void:
	if notes.is_empty():
		return
	var w := notes.size() * 24.0 + 52.0
	var r := Rect2(-w * 0.5, -126, w, 44)
	OddThings.ink_box(n, r, Color("2a2438"))
	var f := UIKit.font_bold
	n.draw_string(f, r.position + Vector2(5, 17), "KICK", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, HIGH)
	n.draw_string(f, r.position + Vector2(5, 35), "PUNCH", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, LOW)
	for i in notes.size():
		var at := r.position + Vector2(56 + i * 24.0, 13.0 if notes[i] == 1 else 31.0)
		var col: Color = [LOW, HIGH][notes[i]]
		if (turn == "his" and i >= played) or (turn == "nicos" and i >= answered):
			n.draw_arc(at, 6.0, 0, TAU, 20, Color(col, 0.75), 1.6, true)
		else:
			n.draw_circle(at, 6.5, col, true, -1.0, true)
		if turn == "nicos" and i == answered:
			n.draw_arc(at, 9.0 + sin(room.ticks * 0.14), 0, TAU, 24, Color.WHITE, 1.4, true)

func play() -> bool:
	Audio.stop_music(1.0)
	if not await say(row.meet) or not await go(PLACE):
		return false
	nico.facing = 1
	still()
	for size in [2, 3, 4]:
		print("NOTE r ", size, " ", k.r, " ", alive())
		if not await _round(size):
			return false
	notes = []
	print("NOTE sing ", alive())
	if not await wait(50) or not await press(k.short("odd sing")):
		return false
	Audio.hush_ambient(true, 0.1)
	nico.calm["pose"] = "point_up"
	Audio.sfx("foghorn", -1.0, 0.0, 2.3)
	if not await wait(70):
		return false
	nico.calm["pose"] = "stroll"
	if not await wait(90):               # everybody has stopped
		return false
	Audio.hush_ambient(false, 1.0)
	print("NOTE sung ", alive())
	var a1 := await say(row.sung)
	var a2 := await say(row.opener)
	print("NOTE said ", a1, a2, alive())
	if not a1 or not a2:
		return false
	Audio.sfx("tin_hit")
	for i in 3:
		bub(VOICES[[2, 0, 1][i]], k.short("odd beans %d" % (i + 1)), false)
		if not await wait(62):
			print("NOTE beans no ", i, alive(), is_instance_valid(room), part.run, " ", k.r, After.job == part)
			return false
	print("NOTE end true ", alive(), " ", row.id)
	return true

func _round(size: int) -> bool:
	notes = []
	for i in size:
		notes.append(randi() % 2)
	if not 0 in notes or not 1 in notes:
		notes[-1] = 1 - notes[0]
	var wrong := 0
	while alive():
		turn = "his"
		played = 0
		answered = 0
		if not await wait(40):
			return false
		for i in size:
			_tin(notes[i])
			him.scripted_anim = "swing"
			played += 1
			if not await wait(22):
				return false
			him.scripted_anim = "idle"
			if not await wait(38):
				return false
		turn = "nicos"
		var ok := await _answer()
		if not alive():
			return false
		turn = ""
		if ok:
			break
		wrong += 1
		if not await bub(him, k.short("odd close" if wrong > 1 else "odd wrong")):
			return false
		if wrong > 1:
			break
	hums += 1                            # one more voice of the tunnel hums along
	for i in hums:
		bub(VOICES[i], k.short("odd hum"), false)
		Audio.sfx("foghorn", -17.0, 0.0, [1.5, 1.9, 2.25][i])
		if not await wait(12):
			return false
	return await wait(80)

## False = another song. Whoever does not play hears it played: that is not wrong, only quiet.
func _answer() -> bool:
	var idle := 0
	nico.buf.clear()
	var got := [-1]
	while alive() and answered < notes.size():
		await get_tree().physics_frame
		if not alive() or get_tree().paused:
			continue
		if room.offers.is_empty():
			room.offer("tin", k.short("odd tin"), k.short("odd tin").capitalize(), nico, func(): got[0] = notes[answered], Vector2(9999, 9999))
		idle += 1
		if nico.consume("punch"):
			got[0] = 0
		elif nico.consume("kick"):
			got[0] = 1
		elif idle > (600 if answered == 0 else 240):
			got[0] = notes[answered]
			idle = 540 if answered == 0 else 200
		if got[0] < 0:
			continue
		_tin(got[0])
		nico.calm["pose"] = "offer"
		var right: bool = got[0] == notes[answered]
		got[0] = -1
		if not right:
			room.withdraw()
			await wait(24)
			return false
		answered += 1
		idle = mini(idle, 210)
	room.withdraw()
	if alive():
		nico.calm["pose"] = "stroll"
		await wait(30)
	return true

func _tin(high: int) -> void:
	_hit[high] = 1.0
	Audio.sfx("tin_hit", -2.0, 0.0, 1.3 if high else 0.8)

var _hp0 := -1
func _exit_tree() -> void:
	print("NOTE exit ", part.state, " ", part.run, " hp ", _hp0)

func tick() -> void:
	if nico.hp != _hp0:
		print("NOTE hp ", _hp0, ">", nico.hp, " state ", nico.state, " pos ", nico.position, " haz ", room.hazards)
		_hp0 = nico.hp
	for j in 2:
		_hit[j] = move_toward(_hit[j], 0.0, 0.07)

func clear() -> void:
	Audio.hush_ambient(false, 0.0)

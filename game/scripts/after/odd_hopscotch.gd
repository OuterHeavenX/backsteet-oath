extends OddCall
## HOW DOES IT GO?: a gentleman of fifty-four, a hopscotch, a brass line. Nico shows it, holds the umbrella and says when.

const SQUARES := [701.0, 723.0, 739.0, 752.0, 767.0, 785.0, 797.0, 811.0]      # where they are painted
const LANE := 234.0
const START := Vector2(660, 236)
const WATCH := Vector2(646, 264)
const BEAT := 36
const WINDOWS := [Vector2(847, 105), Vector2(887, 105), Vector2(917, 105), Vector2(946, 105)]

var him: NPC
var on := 0                          # how many windows are lit
var _next := -1                      # the square that is lit up

func dress() -> void:
	him = person("nc_umbrella", "townb", Vector2(626, 258), {"facing": 1, "hat": "bowler"})
	OddThings.draw(room, Vector2(0, 224), _marks, {"live": true})
	OddThings.draw(room, Vector2(0, 214.4), _lit, {"live": true})

## Fresh chalk on the old squares, or nobody would see them at night; the one that is due shines.
func _marks(n: CanvasItem) -> void:
	for i in 8:
		var at := Vector2(SQUARES[i], LANE - 224.0)
		n.draw_set_transform(at, 0.0, Vector2(1.0, 0.5))
		n.draw_string(UIKit.font_bold, Vector2(-8, 6), str(i + 1), HORIZONTAL_ALIGNMENT_CENTER, 16, 14, Color(1.0, 0.98, 0.9, 0.9))
		n.draw_set_transform(Vector2.ZERO)
	if _next >= 0 and _next < 8:
		var a := 0.45 + 0.25 * sin(room.ticks * 0.17)
		n.draw_set_transform(Vector2(SQUARES[_next], LANE - 224.0), 0.0, Vector2(1.0, 0.45))
		n.draw_circle(Vector2.ZERO, 11.0, Color(CombatMarks.USE_COL, a), true, -1.0, true)
		n.draw_arc(Vector2.ZERO, 12.0, 0, TAU, 24, Color(1.0, 0.92, 0.6, a + 0.2), 1.6, true)
		n.draw_set_transform(Vector2.ZERO)

func _lit(n: CanvasItem) -> void:
	for i in on:
		var at: Vector2 = WINDOWS[i] - Vector2(0, 214.4)
		n.draw_circle(at, 24.0, Color(1.0, 0.8, 0.4, 0.12), true, -1.0, true)
		n.draw_rect(Rect2(at - Vector2(5, 15), Vector2(10, 30)), Color(1.7, 1.35, 0.7))
		n.draw_line(at - Vector2(5, 3), at + Vector2(5, -3), Color("8a6a58"), 1.0)
		n.draw_rect(Rect2(at + Vector2(-4, 8), Vector2(8, 7)), Color("5a3a4a"))      # somebody
		n.draw_circle(at + Vector2(0, 5), 3.4, Color("5a3a4a"), true, -1.0, true)

func play() -> bool:
	if not await say(row.meet) or not await go(START):
		return false
	nico.facing = 1
	_next = 0
	if not await press(k.short("odd jump"), Vector2.INF, 8, func(i): _step(nico, i), BEAT - 8):
		return false
	_next = -1
	if not await wait(50) or not await go(WATCH):
		return false
	nico.facing = 1 if him.position.x > nico.position.x else -1
	if not await bring(him, START, 60.0):
		return false
	him.facing = 1
	if not await press(k.short("odd umbrella"), WATCH):
		return false
	nico.equip_weapon("umbrella")
	Audio.sfx("cloth", -4.0)
	if not await wait(40):
		return false
	for i in 8:
		if i == 7:
			_next = -1
			if not await say(row.line):
				return false
		if not await _his(i):
			return false
	_next = -1
	him.scripted_anim = "victory"
	for i in 4:
		on = i + 1
		Audio.sfx("windows_on", -8.0, 0.0, 0.9 + i * 0.1)
		if i == 0:
			Audio.sfx("applause", -16.0, 0.0, 1.1)          # somebody claps
		if not await wait(70 if i == 0 else 22):
			return false
	Audio.sfx("applause", -5.0)
	if not await wait(70) or not await say(row.clap):
		return false
	him.facing = -1
	for i in range(6, -1, -1):           # back again, without a mistake
		Audio.sfx("wood_knock", -4.0, 0.0, 0.8 + i * 0.13)
		if not await _hop(him, SQUARES[i], 17):
			return false
	if not await _hop(him, START.x, 17):
		return false
	him.scripted_anim = ""
	return await wait(40)

func _step(who: Actor, i: int) -> void:
	Audio.sfx("wood_knock", -2.0, 0.0, 0.8 + i * 0.13)      # each square is one wooden note higher
	_next = i + 1 if i < 7 else -1
	_hop(who, SQUARES[i], 22)

func _hop(who: Actor, x: float, ticks: int) -> bool:
	var from := who.position
	var t := 0
	_pose(who, "jump")
	while alive() and is_instance_valid(who) and t < ticks:
		if not get_tree().paused:
			t += 1
			var s := t / float(ticks)
			who.position = from.lerp(Vector2(x, LANE), s)
			who.z = sin(s * PI) * 15.0
			who.vz = 0.0
		await get_tree().physics_frame
	if alive() and is_instance_valid(who):
		who.z = 0.0
		_pose(who, "")
	return alive()

func _pose(who: Actor, p: String) -> void:
	if who == nico:
		nico.calm["pose"] = p if p != "" else "stroll"
	else:
		who.scripted_anim = p

## His turn: Nico says when. He gets ready on the beat, before the fourth and the eighth square he takes half a second longer; whoever is
## too early sees him stand on one leg and row with his arms.
func _his(i: int) -> bool:
	_next = -1
	var need := BEAT + (30 if i in [3, 7] else 0) if i > 0 else 20
	var idle := 0
	nico.buf.clear()
	var got := [false]
	while alive():
		await get_tree().physics_frame
		if not alive() or get_tree().paused:
			continue
		need -= 1
		_next = i if need <= 0 else -1
		if room.offers.is_empty():
			room.offer("hop", k.short("odd hop"), k.short("odd hop").capitalize(), nico, func(): got[0] = true, Vector2(9999, 9999))
		if need <= 0:
			idle += 1
		if pressed() or idle > 420:
			got[0] = true
		if not got[0]:
			continue
		got[0] = false
		bub(nico, k.short("odd hop"), false)
		if need > 0:
			room.withdraw()
			him.scripted_anim = "dizzy"
			Audio.sfx("whiff", -6.0)
			if not await wait(40):
				return false
			him.scripted_anim = ""
			nico.buf.clear()
			need = 0
			continue
		room.withdraw()
		Audio.sfx("wood_knock", -2.0, 0.0, 0.8 + i * 0.13)
		return await _hop(him, SQUARES[i], 22)
	return false

## The umbrella stays here (odds.gd): "I needed a hand free."
func after() -> void:
	nico.held = ""
	nico.weapon_spr.visible = false

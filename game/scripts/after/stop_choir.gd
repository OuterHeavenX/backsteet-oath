extends LineStop
## CHOIR PRACTICE: eight of them in two rows before the whale, and they are one triangle short. Eight rings close round his feet, one on
## the first beat of every bar; PUNCH, KICK, JUMP, GUARD or ACTION as they meet. Six of eight, and the caps fly.
##
## It is a waltz, 28 ticks to the beat (the pace of the tunnel's own music), in D: a tuba on the one, bells on all three, and the note
## that belongs to the triangle is only there if it was struck. Whoever hammers away at the button strikes beside the beat, and that ring
## is lost: it wants one press at the right moment and nothing else.

const BEAT := 28
const BAR := 84
const RINGS := 8
const LEAD := 90                     # ticks a ring takes to close
const NEAR := [9, 13]                # so many ticks beside the beat still count: normal, relaxed
const D6 := 1174.7
## Half notes above D: the melody of the bells, three to a bar (99 = a rest), and the tuba under it.
const TUNE := [[0, 4, 7], [9, 7, 4], [5, 9, 12], [11, 7, 99], [12, 9, 5], [7, 4, 0], [2, 5, -1], [0, 99, 99]]
const BASS := [0, -3, 5, 7, 5, 0, 7, 0]
const SHEETS := ["insp_brawler", "insp_flanker", "insp_blocker", "insp_flanker", "insp_blocker", "insp_heavy", "insp_brawler", "insp_heavy"]

var singers: Array = []
var hits := 0
var state: Array = []                # of every ring: 0 to come, 1 struck, 2 missed
var ring: LaneHazard = null
var _spot: CombatMarks.Zone
var _t := -1                         # ticks of the song, -1 = not yet
var _hand: Triangle = null
var _tap := [false]

func setup() -> void:
	for i in 8:
		var back := i % 2
		var s: NPC = room.spawn_npc("choir_%d" % i, SHEETS[i], at(208.0 + 26.0 * i, room.walk_top + 6.0 + 16.0 * (1 - back)), {"talk": false, "pose": "stand", "facing": 1})
		s.mode = "still"
		singers.append(s)
	for i in RINGS:
		state.append(0)
	_spot = CombatMarks.Zone.new()
	_spot.position = at(300, 294)
	_spot.look(CombatMarks.USE_COL, 30.0, 12.0, 0.8)
	_spot.z_index = -5
	room.add_child(_spot)

func play() -> Dictionary:
	if not await until(func(): return nico.position.distance_to(_spot.position) < 44.0, 420) and not alive():
		return {}
	line.open(room)
	for s in singers:
		s.set_meta("cutscene_active", true)
	await line.walk(room, nico, _spot.position, 150.0, "run")
	if not alive():
		return {}
	nico.facing = -1
	_spot.visible = false
	line.show_rule("")               # first they ask him; it comes back with the first ring
	room.call_out(singers[6], str(LineProps.words(self, "ask")), 2.0)
	_hand = Triangle.new()
	_hand.of = nico
	_hand.put(room, nico.position, 7)
	Audio.sfx("desk_bell", -3.0, 0.0, 1.5)
	if not await wait(100):
		return {}
	line.close(room)
	Audio.hold_music(true)
	nico.set_calm({"speed": 0.0, "pose": "stand", "keys": LineProps.KEYS, "drop": false})
	nico.facing = 1
	room.offer("ting", short("sx_ting"), short("sx_ting"), nico, func(): _tap[0] = true, Vector2(9999, 9999))
	_t = 0
	if not await until(func(): return _t > LEAD + 30 + BAR * RINGS):
		return {}
	_t = -1
	room.withdraw("ting")
	nico.set_calm({})
	Audio.hold_music(false)
	Audio.sfx("gong_soft", -5.0)
	return await _end()

## The beat on which ring `i` meets.
func _due(i: int) -> int:
	return LEAD + 30 + BAR * i

func tick() -> void:
	if _t < 0:
		return
	_t += 1
	for i in RINGS:
		if _t == _due(i) - LEAD:
			if i == 0:
				line.show_rule(id)
			ring = LaneHazard.ring(room, nico.position, Vector2(34, 13), {"warn": [LEAD / room.warn_mult, LEAD / room.warn_mult], "act": "mark", "look": "gold", "cue": "close"})
	var near: int = NEAR[1] if Settings.difficulty == "relaxed" else NEAR[0]
	if LineProps.pressed(nico, _tap):
		_tap[0] = false
		_strike(near)
	for i in RINGS:
		if state[i] == 0 and _t > _due(i) + near:
			state[i] = 2
			_missed(i)
	var beat := _t - _due(0)
	if beat >= 0 and beat % BEAT == 0:
		_play(beat / BAR, (beat % BAR) / BEAT)

func _strike(near: int) -> void:
	_hand.shake = 14
	for i in RINGS:
		if state[i] != 0:
			continue
		if absi(_t - _due(i)) <= near:
			state[i] = 1
			hits += 1
			Audio.sfx("desk_bell", 1.0, 0.0, 1.5 * pow(2.0, [0, 4, 7, 5, 9, 7, 5, 12][i] / 12.0) * 0.667)
			room.float_text(nico.position + Vector2(0, -60), short("sx_ting") + "!", UIKit.MUSTARD)
			for s in singers:
				line.pose(s, "look_up")
			return
		if _due(i) - _t < LEAD - 20:              # beside the beat: this one is gone
			state[i] = 2
			_missed(i)
		break
	Audio.sfx("clack", -6.0, 0.0, 1.6)

## Seven do not notice. The eighth does.
func _missed(i: int) -> void:
	var s: NPC = singers[(i * 3 + 1) % 8]
	line.pose(s, "watch")
	if i in [1, 5]:
		line.show_rule("")
		room.call_out(s, str(LineProps.words(self, "late")), 1.2)

func _play(bar: int, beat: int) -> void:
	if bar >= RINGS:
		return
	if beat == 0:
		Audio.sfx("tuba_blat", -5.0, 0.0, 1.266 * pow(2.0, BASS[bar] / 12.0))
	else:
		Audio.sfx("organ_wheeze", -13.0, 0.0, pow(2.0, BASS[bar] / 12.0))
	var note: int = TUNE[bar][beat]
	if note != 99:
		Audio.sfx("lift_bell", -4.0, 0.0, D6 / 1568.0 * pow(2.0, note / 12.0))
	for k in 8:
		if beat == 0 or k % 2 == beat % 2:
			line.pose(singers[k], "talk")
		else:
			line.pose(singers[k], "attention")

func _end() -> Dictionary:
	var good := hits >= 6
	for s in singers:
		s.facing = 1 if s.position.x < nico.position.x else -1
		line.pose(s, "cap_off" if good else "cap_fix")
	if not good:
		room.call_out(singers[6], str(LineProps.words(self, "poor")), 2.2)
		return {"coins": 1, "rings": hits} if await wait(130) else {}
	Audio.sfx("applause", -3.0)
	for i in 8:
		var h := LooseHat.fly(room, "inspector", singers[i].position, 52.0, Vector2(randf_range(-26.0, 26.0), randf_range(4.0, 26.0)), randf_range(230.0, 320.0), 240)
		if h != null:
			h.set_meta("stop", true)
	LineProps.heal(nico, 0.3)
	line.pose(nico, "cheer")
	room.call_out(singers[6], str(LineProps.words(self, "good")), 2.4)
	var ok := await wait(150)
	if ok:
		line.pose(nico, "")
	return {"coins": 2, "rings": hits} if ok else {}

func clear() -> void:
	Audio.hold_music(false)
	room.withdraw("ting")
	line.pose(nico, "")
	if nico.calm.size() > 0:
		nico.set_calm({})
	if room.cutscene:
		line.close(room)
	if is_instance_valid(ring):
		ring.cancel()
	if is_instance_valid(_spot):
		_spot.queue_free()
	for i in 8:
		line.gone(room, "choir_%d" % i)
	LineProps.sweep(room)

## In his hand, on a red string. It shakes when it is struck.
class Triangle extends LineProps.Drawn:
	var of: Player
	var shake := 0
	func tick() -> void:
		super()
		shake = maxi(0, shake - 1)
		if is_instance_valid(of):
			position = of.position + Vector2(13.0 * of.facing, 1)
	func _draw() -> void:
		var c := Vector2(sin(shake * 1.9) * shake * 0.18, -25.0)
		var p := PackedVector2Array([c + Vector2(-1.5, -7), c + Vector2(-8, 6), c + Vector2(8, 6), c + Vector2(1.5, -7)])
		if not SpriteLib.draw_thing(self, "triangle", 0 if shake < 8 else 1, c + Vector2(0, -13)):
			draw_line(c + Vector2(0, -13), c + Vector2(0, -7), Color("d8443c"), 1.4, true)
			draw_polyline(p, CombatMarks.INK, 4.2, true)
			draw_polyline(p, Color("e8eef2") if shake < 8 else Color("fff2b0"), 2.0, true)
		if shake > 6:
			draw_arc(c, 24.0 - shake, 0.0, TAU, 24, Color(1.0, 0.92, 0.6, shake / 18.0), 1.6, true)

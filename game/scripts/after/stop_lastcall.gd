extends LineStop
## LAST CALL, after Opening Day: the same five on their benches, and now there is a train. Each has a label on his coat with his station. A
## voice calls one of them, and Nico has eight seconds to find him and tap him on the shoulder: ACTION, or PUNCH and KICK, his hand stops an
## inch off. The wrong one is woken for nothing. The loudspeaker gets worse with every call. Nobody fights here.

const REACH := Vector2(30, 46)

var beds: Array = []
var _left := 0                       # ticks of this call
var _called := ""
var _picked := -1
var _wrongs := 0

func setup() -> void:
	beds = LineProps.five(self)
	var names: Array = ["sx_landing", "sx_salt", "sx_canal", "sx_kettle", "sx_sea"].map(func(r): return str(Content.rooms[r].name))
	names.shuffle()
	for i in 5:
		beds[i].sign_ = names[i]

func play() -> Dictionary:
	var order := range(5)
	order.shuffle()
	var right := 0
	_free(true)
	for i in 5:
		var who: LineProps.Sleeper = beds[order[i]]
		_picked = -1
		_called = _crackle(who.sign_, i)
		Audio.sfx("intercom", -2.0)
		room.call_from(Vector2(room.cam_x, 92), _called + "!", 2.6)
		_left = int(LaneHazard.warning(n("ticks", 480.0)))
		await until(func(): return _picked >= 0 or _left <= 0)
		if not alive():
			return {}
		_left = 0
		_clock()
		if _picked == order[i]:
			right += 1
			if not await _his(who):
				return {}
		elif _picked >= 0:
			if not await _not_his(beds[_picked], who):
				return {}
		else:
			Audio.sfx("door_slam", -6.0, 0.0, 0.8)
			room.call_from(Vector2(room.cam_x, 92), str(LineProps.words(self, "late")), 1.8)
			if not await wait(100):
				return {}
	_free(false)
	Audio.sfx("gong_soft", -4.0)
	return {"coins": mini(3, ceili(right / 2.0)), "right": right}

## He strolls: no blow comes out here, but every button for one is a hand on a shoulder.
func _free(on: bool) -> void:
	nico.set_calm({"speed": 128.0, "pose": "", "keys": ["punch", "kick"]} if on else {})
	for i in 5:
		room.withdraw("tap%d" % i)
		if on and beds[i].mark != 2:
			room.offer("tap%d" % i, short("sx_tap"), short("sx_tap_him"), beds[i].position, func(): _pick(i), REACH)

func near() -> int:
	var best := -1
	for i in 5:
		var d: Vector2 = nico.position - beds[i].position
		if beds[i].mark != 2 and absf(d.x) <= REACH.x and absf(d.y) <= REACH.y and (best < 0 or absf(d.x) < absf(nico.position.x - beds[best].position.x)):
			best = i
	return best

func _pick(i: int) -> void:
	if _left > 0 and i >= 0:
		_picked = i

func tick() -> void:
	if _left <= 0:
		return
	_left -= 1
	var i := near()
	for k in 5:
		if beds[k].mark != 2:
			beds[k].mark = 1 if k == i else 0
	if LineProps.pressed(nico, [false], ["punch", "kick"]):
		_pick(i)
	_clock()
	if _left > 0 and _left <= 180 and _left % 60 == 0:
		Audio.sfx("countdown_tick", -6.0)

func _clock() -> void:
	Story.world.hud.set_timer("0:%02d" % ceili(_left / 60.0) if _left > 0 else "", _called.to_upper() if _left > 0 else "")

func _hand(b: LineProps.Sleeper) -> void:
	_free(false)
	nico.facing = 1 if b.position.x >= nico.position.x else -1
	nico.set_calm({"speed": 0.0, "pose": "offer", "keys": []})
	Audio.sfx("cloth", -4.0)

func _his(b: LineProps.Sleeper) -> bool:
	_hand(b)
	b.wake(true)
	b.mark = 2
	Audio.sfx("lift_bell")
	var list: Array = LineProps.words(self, "right")
	room.call_from(b.position + Vector2(0, -44), str(list[beds.filter(func(x): return x.mark == 2).size() - 1]), 1.7)
	if not await wait(85):
		return false
	_free(true)
	return true

## "Is this the Canal?" "No." "Then why are you here?" The second time the last word is enough.
func _not_his(b: LineProps.Sleeper, who: LineProps.Sleeper) -> bool:
	_hand(b)
	b.wake(true)
	b.mark = 0
	Audio.sfx("deny", -6.0)
	_wrongs += 1
	var tip := b.position + Vector2(0, -44)
	var said_: Array = LineProps.words(self, "wrong")
	if _wrongs == 1:
		room.call_from(tip, str(said_[0]).replace("{place}", b.sign_), 1.5)
		if not await wait(95):
			return false
		room.call_out(nico, str(said_[1]), 1.0)
		if not await wait(60):
			return false
	room.call_from(tip, str(said_[2]), 1.6)
	if not await wait(95):
		return false
	b.wake(false)
	who.t = 0
	_free(true)
	return true

## The first two calls are clear. Then the loudspeaker shows its age.
func _crackle(text: String, i: int) -> String:
	if i < 2:
		return text
	var res := ""
	var k := 0
	for c in text:
		k += 1
		res += "-" if c in "aeiou" and (i == 4 or k % 2 == 0) else c
	return res

func clear() -> void:
	Story.world.hud.set_timer("")
	_free(false)
	LineProps.sweep(room)

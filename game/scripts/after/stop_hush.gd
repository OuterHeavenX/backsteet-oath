extends LineStop
## PEOPLE ASLEEP: five of them lie on benches along the wall, and nobody wants to wake them, least of all the inspectors: this is a fight in
## whispers. In front of the worn yellow line anybody may fall as hard as he likes. Behind it a fall, a broken thing or a dropped weapon
## within 70 units makes a sleeper stir; the second time he sits up: "What year is it?" Every two awake cost a coin.
##
## Everybody whispers: words in brackets, blows at half volume, the music low. And their colleagues mind the benches as well: whoever is not
## just striking keeps in front of the line.

const LINE := 296.0
const QUIET := 0.45                  # of the volume he has set for blows and steps

var beds: Array = []
var _lay: Dictionary = {}            # who was lying in the last tick
var _seen: Dictionary = {}           # weapons on the floor that have been heard
var _heard := false                  # what lay there from the beginning is among them (a record lays its hatboxes down after setup())
var _crates: Dictionary = {}         # what could break, and where it stood
var _answered := false
var _falls := 0

func setup() -> void:
	beds = LineProps.five(self)
	LineProps.YellowLine.new().put(room, at(30, LINE), -6)
	for p in room.props:
		if p.breakable:
			_crates[p] = p.position
	Audio.duck_music(true)
	_hush(true)

func play() -> Dictionary:
	if not await fight(ids(crew()), {"on_spawn": _first}):
		return {}
	for b in beds:                       # somebody who is stirring still makes up his mind
		b.stir = 0
	var awake := beds.filter(func(b): return b.awake).size()
	room.call_from(beds[2].position + Vector2(0, -44), str(line.own().says_more.whisper[5]), 1.8)
	var res := {"coins": maxi(0, 3 - awake / 2), "asleep": 5 - awake}
	if line.letter_in("hush"):
		res["letter"] = true
		LineProps.letter(room, beds[3].position)
	return res if await wait(80) else {}

func _first(e: Enemy) -> void:
	if men.size() == 1:
		room.call_out(e, str(line.own().says_more.whisper[2]), 2.6)

func tick() -> void:
	if not _heard:
		_heard = true
		for p in room.pickups:
			_seen[p] = true
	for b in beds:
		if b.turns():
			_up(b)
	var there: Array = standing()
	there.append(nico)
	for a in there + men.filter(func(e): return is_instance_valid(e) and e.dead):
		if a.lying and not _lay.get(a, false):
			_fell(a)
		_lay[a] = a.lying
	for p in room.pickups:
		if p.kind == "weapon" and not _seen.has(p) and p.z <= 1.0:
			_seen[p] = true
			noise(p.position)
	for p in _crates.keys():
		if not is_instance_valid(p) or p.broken:
			noise(_crates[p])
			_crates.erase(p)
	for e in standing():
		if e.position.y < LINE + 10.0 and not e.token and not e.entering and e.state in ["idle", "walk"]:
			e.position.y += 0.4
	for b in room.bubbles:
		if is_instance_valid(b) and not b.is_queued_for_deletion() and b.who != null and is_instance_valid(b.who) and not b._label.text.begins_with("("):
			room.call_out(b.who, "(%s)" % b._label.text, b.life / 60.0)
			break

func _fell(a: Actor) -> void:
	_falls += 1
	if a is Enemy and _falls % 3 == 1:
		shout(a, "whisper")
	noise(a.position)

## Something has made a noise at `p`. In front of the line nobody hears it.
func noise(p: Vector2) -> void:
	if p.y >= LINE:
		return
	for b in beds:
		if b.position.distance_to(p) <= n("near", 70.0) and b.disturb():
			Audio.sfx("purr", -4.0, 0.0, 0.8)
			if b.stirred == 0:
				room.call_from(b.position + Vector2(0, -80), str(LineProps.words(self, "stir")), 0.9)

func _up(b: LineProps.Sleeper) -> void:
	var tip: Vector2 = b.position + Vector2(0, -44)
	room.call_from(tip, str(LineProps.words(self, "year")), 1.9)
	Audio.sfx("spring", -6.0)
	if _answered:
		return
	_answered = true
	if await wait(120):
		room.call_out(nico, str(LineProps.words(self, "answer")), 1.4)
		if await wait(95):
			room.call_from(tip, str(LineProps.words(self, "still")), 1.6)

func _hush(on: bool) -> void:
	if on:
		Audio._set_bus("SFX", Settings.sfx_volume * QUIET)
	else:
		Audio.apply_volumes()

## The game may be closed in the middle of it, and then nobody asks for clear(): the whole town would whisper from then on.
func _exit_tree() -> void:
	_hush(false)

func clear() -> void:
	Audio.duck_music(false)
	_hush(false)
	LineProps.sweep(room)

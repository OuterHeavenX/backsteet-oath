class_name Stationmaster
extends RefCounted
## Arthur Day in THE 6:15 (docs/AFTER_HOURS.md; the design is 3_line.md 9). He is a neighbor, no fighter: nobody ever hits him. He walks to
## wherever the next row of the board will be worked, looks at his watch at every full minute, does himself what one of his men could not
## finish, and answers whoever asks him something: completely. A blow at him is a question too; is there none just now, he has already
## stepped aside. The timetable, the men and the board are platform_sx_sea.gd, which makes him and ticks him.

const ASK := Vector2(44, 24)
const BESIDE := 30.0             # he stands so far from the man at work

var st: LinePlatform             # platform_sx_sea.gd
var him: NPC
var goal := 1000.0
var speed := 62.0
var mending := ""                # the row he works at himself, "" = he only looks on
var asking := 0                  # ticks of the answer that are left
var rest := 0                    # ticks until he takes the next question
var watch := 0                   # he looks at his watch
var here := false                # he has reached his goal
var _answer := ""
var _aside := 0
var _aside_to := 1.0
var _near := 0
var _pressed := -100
var _early := 0
var asked := 0

const POSES := {"LUGGAGE": "flag_wave", "TEA": "offer", "WINDOWS": "pickup", "ROLL CALL": "flag_tap", "LAMPS": "write_book", "RELIEF": "flag_tap",
	"TELEPHONE": "phone", "FISH": "look_down"}

func n(key: String, fallback: float) -> float:
	return st.line.num("arthur", key, fallback)

func words() -> Dictionary:
	return st.line.own().arthur

func say(text: String, secs: float = 0.0) -> void:
	st.line.make_room(st.room, him)
	st.room.call_out(him, text, secs if secs > 0.0 else Act4Part.reading(text))

func can_ask() -> bool:
	return asking == 0 and rest == 0 and st.takes_questions()

## Everything he does in one tick of the fight.
func tick() -> void:
	if not is_instance_valid(him):
		return
	rest = maxi(0, rest - 1)
	_early = maxi(0, _early - 1)
	_offer()
	_blow()
	if asking > 0:
		asking -= 1
		him.scripted_anim = "answer"
		_look_at(st.nico.position.x)
		if asking == int(n("ask_ticks", 150.0)) - 58:
			say(_answer, 2.2)
		if asking == 0:
			rest = int(n("ask_rest", 480.0) * (0.5 if st.last_call() else 1.0))
		return
	if _aside > 0:
		_aside -= 1
		him.scripted_anim = "walk"
		him.position.x = clampf(him.position.x + _aside_to * 4.2, st.span().x + 10.0, st.span().y - 10.0)
		return
	_behind_the_line()
	if watch > 0:
		watch -= 1
		him.scripted_anim = "watch"
		return
	var way := goal - him.position.x
	here = absf(way) <= speed / 60.0 + 0.5
	if here:
		him.position.x = goal
		him.scripted_anim = POSES.get(mending, "stand") if mending != "" else "stand"
		if mending == "":
			_look_at(st.nico.position.x)
	else:
		him.facing = 1 if way > 0.0 else -1
		him.scripted_anim = "run" if speed > 100.0 else "walk"
		him.position.x += him.facing * speed / 60.0
	him.position.y = move_toward(him.position.y, 236.0, 0.6)

func _look_at(x: float) -> void:
	if absf(x - him.position.x) > 4.0:
		him.facing = 1 if x > him.position.x else -1

## The full minute.
func minute() -> void:
	if asking == 0 and mending == "" and not st.last_call():
		watch = 46

# ---------------------------------------------------------------- questions
func _offer() -> void:
	var there: bool = st.room.offers.any(func(o): return o.id == "arthur")
	if can_ask() and not there:
		st.room.offer("arthur", LineStop.short("sx_ask"), LineStop.short("sx_ask_label"), him, ask, ASK)
	elif there and not can_ask():
		st.room.withdraw("arthur")

func _close() -> bool:
	var d := st.nico.position - him.position
	return absf(d.x) <= ASK.x and absf(d.y) <= ASK.y

## PUNCH and KICK beside him: a question if he has time for one, and never a blow. Whoever has one of the men before his fists means him.
func _blow() -> void:
	var p := st.nico
	var last := maxi(int(p.last_press.punch), int(p.last_press.kick))
	if last == _pressed:
		return
	_pressed = last
	if not _close() or p.dead or p.lying:
		return
	var way := signf(him.position.x - p.position.x)
	for e in st.standing():
		if absf(e.position.y - p.position.y) < 14.0 and absf(e.position.x - p.position.x) < 42.0 and signf(e.position.x - p.position.x) == float(p.facing):
			return
	if can_ask():
		ask()
	elif float(p.facing) == way and asking == 0 and _aside == 0 and absf(p.position.x - him.position.x) < 34.0:
		_aside = 9
		_aside_to = way if way != 0.0 else 1.0
		var x := him.position.x + _aside_to * 40.0
		if x < st.span().x + 12.0 or x > st.span().y - 12.0:
			_aside_to = -_aside_to
			_aside = 18
		if _early == 0:
			_early = 200
			say(words().arthur_misc[2 if rest > 0 and st.takes_questions() else 0], 1.4)

## The ten questions in their order, over as many evenings as it takes; the last one is asked only once ever.
func ask() -> void:
	if not can_ask():
		return
	var book: Dictionary = st.line.book("line_ever")
	var i := int(book.get("asked", 0))
	var all: Array = words().arthur_ask
	if i >= all.size() and i % all.size() == all.size() - 1:
		i += 1
	book["asked"] = i + 1
	asked += 1
	var q: Array = all[i % all.size()]
	st.line.make_room(st.room, st.nico)
	st.room.call_out(st.nico, str(q[0][1]), 1.5)
	_answer = str(q[1][1])
	asking = int(n("ask_ticks", 150.0))
	watch = 0
	_near = 0
	st.room.withdraw("arthur")
	st.lose(1, "")

## Whoever stands in his way and wants nothing is shown behind the line.
func _behind_the_line() -> void:
	var d := st.nico.position - him.position
	var idle: bool = absf(d.x) < 40.0 and absf(d.y) < 16.0 and st.nico.can_act() and not st.standing().any(func(e): return e.position.distance_to(st.nico.position) < 90.0)
	_near = _near + 1 if idle else 0
	if _near == 90:
		_near = 0
		him.scripted_anim = "flag_tap"
		watch = 0
		say(words().arthur_misc[1], 1.4)
		Audio.sfx("knock", -8.0, 0.0, 1.4)
		st.show_out(1.0 if d.x >= 0.0 else -1.0)

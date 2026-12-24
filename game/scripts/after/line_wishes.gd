class_name LineWishes
extends RefCounted
## ARTHUR'S WISH (docs/after_hours/3_line.md, 12.5): one line on the board before every service. Whoever does it gets 3 coins and 2 tickets
## that are safe at once; line.gd deals it, shows it and pays. The rows (what he writes) are own.wishes.
##
##   var wishes := LineWishes.new(line)
##   var id: String = wishes.deal(seed)            before a service; never the last one again, and only what can be done by now
##   wishes.text(id)                               what stands on the board
##   wishes.book_stop("mail", worth)               after every stop, with what play() returned ({} = lost, counts for nothing)
##   wishes.book_platform("sx_kettle", "rush", 1)  after every platform that was won; `fell` = how often Nico lay on the floor there
##   wishes.wears_hat(hat)                         when he walks into a station: the hat on his head, "" = none
##   wishes.book_late(12)                          the drill of the timetable is over: Arthur is so many minutes late
##   if wishes.done ..                             it has come true just now or earlier in this service
##   wishes.id                                     which one it is; wishes.restore(id, done, took) after loading, `took` = the stops of this section

## What must have happened before he can ask for it.
const NEEDS := {"clean": "sx_kettle_open", "asleep": "line:services>=3", "unseen": "line:services>=1", "post": "ah:canal & line:services>=2",
	"through": "sx_sea_open", "early": "line:services>=5", "late": "sx_day"}

var line: AfterPart
var id := ""
var done := false
var _tea := false                    # tea was taken in this section
var _stops := 0                      # stops since the last station

func _init(l: AfterPart = null) -> void:
	line = l

func rows() -> Dictionary:
	return line.own().get("wishes", {})

func text(which: String = "") -> String:
	return str(rows().get(which if which != "" else id, {}).get("say", ""))

func deal(number: int) -> String:
	var last := id if id != "" else str(line.book("line_ever").get("wish", ""))
	var can: Array = rows().keys().filter(func(k): return k != last and GameState.check(NEEDS.get(k, "")))
	restore(str(can[posmod(hash(number), can.size())]) if not can.is_empty() else "", false)
	line.book("line_ever")["wish"] = id
	return id

func restore(which: String, was_done: bool, took: Array = []) -> void:
	id = which
	done = was_done
	_tea = "tea" in took
	_stops = took.size()

func book_stop(stop: String, worth: Dictionary) -> void:
	if worth.is_empty():
		return
	_stops += 1
	_tea = _tea or stop == "tea"
	match id:
		"asleep":
			done = done or stop == "hush" and int(worth.get("asleep", 0)) >= 5 or stop == "lastcall" and int(worth.get("right", 0)) > 0 and int(worth.get("wrong", 0)) == 0 and int(worth.get("coins", 0)) >= _coins(stop)
		"unseen":
			done = done or stop == "dark" and (worth.get("unseen", false) or int(worth.get("coins", 0)) >= _coins(stop))
		"post":
			done = done or stop == "mail" and int(worth.get("coins", 0)) > 0 and float(worth.get("secs", 999.0)) <= 45.0
		"found":
			done = done or stop == "lost" and str(worth.get("found", "")) != ""
		"early":
			done = done or stop == "express" and float(worth.get("left", 0.0)) >= 15.0

## What the sign of the stop promises, today or after Opening Day.
func _coins(stop: String) -> int:
	var row: Dictionary = line.own().get("stops", {}).get(stop, {})
	return int(row.get("day", {}).get("coins", row.get("coins", 3)) if GameState.has_flag("sx_day") else row.get("coins", 3))

func book_platform(where: String, _kind: String, fell: int) -> void:
	match id:
		"clean":
			done = done or where == "sx_kettle" and fell == 0
		"thirsty":
			done = done or not _tea and _stops > 0
		"through":
			done = done or where == "sx_sea" and line.bag.through() >= line.num("bag", "through_max", 1.6) - 0.01
	_tea = false
	_stops = 0

func wears_hat(hat: String) -> void:
	done = done or id == "hat" and hat != ""

func book_late(minutes: int) -> void:
	done = done or id == "late" and minutes >= 10

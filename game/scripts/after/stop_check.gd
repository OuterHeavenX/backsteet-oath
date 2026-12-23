extends LineKit
## TICKET CHECK: three of them stand in a row across the tunnel, the one with the watch in the middle. "Tickets, please." They wait for an
## answer; whoever answers first with his fists has them all looking for the time. A second lot comes when one of the first is left.
## After Opening Day it is Nico who asks: people without a ticket have their excuses ready, the inspectors want to see it done properly.

const Y := [246, 281, 318]

func setup() -> void:
	var who := ids(3)
	for i in 3:
		var e := put(who[i], at(286 + 14 * i, Y[i]), {"hold": true})
		e.facing = 1
		if e.gang == "insp":
			pose(e, "watch" if i == 1 else "attention")

func play() -> Dictionary:
	await until(func(): return s_of(nico) < 430.0 or _answered(), 480)
	if not alive():
		return {}
	_ask()
	await until(func(): return _answered() or s_of(nico) < 262.0, 200 if line.day() else 130)
	if not alive():
		return {}
	if _answered():
		_no_time()
	elif not dodging():
		var rest := standing()
		if not rest.is_empty():                      # he has had his two seconds
			shout(rest[mini(1, rest.size() - 1)], "keeper")
	notice()
	if crew() > 3 and not await fight(ids(mini(int(n("more", 1.0)), crew() - 3)), {"max": 2}):
		return {}
	if not await until(func(): return standing().size() <= 1):
		return {}
	if not await fight(ids(mini(int(n("second", 3.0)), crew() - 1)), {"sides": [-1], "max": 4, "on_spawn": _second}):
		return {}
	if not await until(func(): return standing().is_empty()):
		return {}
	return {"coins": 2} if await ending() else {}

func _answered() -> bool:
	return down() > 0 or standing().any(func(e): return not e.hold)

func _ask() -> void:
	var row := standing()
	if row.is_empty():
		return
	var mid: Enemy = row[mini(1, row.size() - 1)]
	if not line.day():
		shout(mid, "check")
	elif not dodging():                              # the drill: his new colleagues mark him on it
		room.call_out(nico, str(line.own().says_more.day[0]), 1.5)
		later(80, mid, str(words("check", "drill")))

## He did not say it politely, and the one with the watch has other things on his mind.
func _no_time() -> void:
	if dodging():
		return
	line.watch.no_time(int(line.num("watch", "no_time", 300.0)))
	Audio.sfx("bottle_clink", -6.0)
	var rest := standing().filter(func(e): return e.hold)
	if not rest.is_empty():
		shout(rest[-1], "no_time")

func _second(e: Enemy) -> void:
	if not said.has("second"):
		said["second"] = true
		shout(e)

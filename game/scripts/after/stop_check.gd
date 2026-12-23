extends LineStop
## TICKET CHECK: three of them stand in a row across the tunnel, the one with the watch in the middle. "Tickets, please." They wait for an
## answer; whoever answers first with his fists has them all looking for the time. A second lot comes when one of the first is left.

const Y := [246, 281, 318]

func setup() -> void:
	var who := ids(3)
	for i in 3:
		var e := put(who[i], at(300, Y[i]), {"hold": true})
		e.facing = 1

func play() -> Dictionary:
	if not await until(func(): return s_of(nico) < 420.0, 600) and not alive():
		return {}
	var first := standing()
	if first.size() > 1:
		shout(first[1], "check")
	await until(func(): return down() > 0 or standing().any(func(e): return not e.hold) or s_of(nico) < 330.0, 120)
	if not alive():
		return {}
	if standing().any(func(e): return not e.hold):
		line.watch.no_time(int(line.num("watch", "no_time", 300.0)))
	notice()
	if crew() > 3 and not await fight(ids(crew() - 3), {"max": crew() - 3}):
		return {}
	if not await until(func(): return standing().size() <= 1):
		return {}
	if not await fight(ids(crew() - 1), {"sides": [-1]}):
		return {}
	return {"coins": 2} if await until(func(): return standing().is_empty()) else {}

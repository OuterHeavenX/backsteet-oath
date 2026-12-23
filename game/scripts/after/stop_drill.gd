extends LineStop
## DRILL (after Opening Day, in the even sections): the inspectors practice the minute on their new colleague. They stand to attention, they
## salute, and then come two waves with the full rule of the watch. "Again, Inspector Vale. On the minute."

const ROW := [246, 266, 286, 306, 326]

func setup() -> void:
	_line_up(_men(mini(crew(), 5)), 1)

func _men(count: int) -> Array:
	return ids(count).map(func(k): return k if str(k).begins_with("insp_") else "insp_" + str(k).get_slice("_", 1))

func _line_up(who: Array, group: int) -> void:
	for i in who.size():
		var e := put(who[i], at(236.0 + 16.0 * (i % 2), float(ROW[i * 4 / maxi(1, who.size() - 1)] if who.size() > 1 else 281)), {"hold": true, "group": group})
		e.facing = 1
		e.scripted_anim = "stand"

func play() -> Dictionary:
	if not await until(func(): return s_of(nico) < 460.0 or down() > 0, 600) and not alive():
		return {}
	var first := standing(1)
	if not first.is_empty() and down() == 0:
		for e in first:
			if e.hold:
				e.scripted_anim = "salute"
		Audio.sfx("clack", -4.0)
		first[first.size() / 2].scripted_anim = "attention"
		line.watch.manners.greeted(first[first.size() / 2])
		await until(func(): return standing(1).any(func(e): return not e.hold), 100)
		if not alive():
			return {}
	for e in standing(1):
		if e.hold:
			e.scripted_anim = ""
	notice(1)
	if not await until(func(): return standing().size() <= 1):
		return {}
	if not await fight(_men(mini(int(n("second", 2.0)), crew())), {"sides": [-1, 1], "gap": 0.2}):
		return {}
	return {"coins": int(info().get("coins", 3))} if await until(func(): return standing().is_empty()) else {}

class_name CallBoard
extends RefCounted
## What lies on the board of the show (docs/AFTER_HOURS.md, Night Calls): three cards, the hour, how hot each district is, and whose lamp
## is due. calls.gd plays the calls and asks here what comes next.
##
##   await board.open()               the three cards; true = he has taken one
##   await board.open("ironworks")    the same with a card of that district first (the lamp map)
##   await board.go()                 NEXT CALL: the first card, without looking at the others
##   board.note(row, heat)            a won call is written down, the clock goes on, the next cards are dealt
##   board.closed()                   why nobody can be called now, "" = the lines are open
##
## The three roles: card 1 belongs to the district with the fewest lamps and is just what is missing there; card 2 is something else;
## card 3 is an odd call or the hot line. No district and no kind twice, never the place he comes from, never a caller of the last eight
## calls; what he has not played comes first. The cards lie in the book, and the dice start from the number of calls: closing the game
## changes nothing.
##
## Its part of the book: slot (0 to 8, 12:00 to 2:40), shows, cards [{id, role, hot, twists, held}], hold (the card that stays), strip
## (how the one who hung up got on without him), last (kinds), callers, room (the last place), gone, lost_row, odd, tess, seen, at, top, heat.

const CLOCK := ["12:00", "12:20", "12:40", "1:00", "1:20", "1:40", "2:00", "2:20", "2:40"]
const FIRST := "nc_oq_first"
const ODD_SLOT := 3                   # one o'clock: something else
const HAT_SLOT := 2                   # nobody in a hat and no hot line before 12:40
## The lines of a district light up when its story is told.
const OPEN := {"old_quarter": "boss_duke", "canal_market": "boss_pikes", "ironworks": "boss_otto", "neon_mile": "boss_jett",
	"underline": "boss_kowal", "floodgate": "boss_sabine", "boardwalk": "boss_birdie", "uptown": "act4_done"}
const AWAY := ["a4_pier", "a4_tower", "a4_fair"]          # Tess is at his side: a paper cup stands on the switchboard

var calls: AfterPart                 # calls.gd
var signed := false                  # the call just won was the ninth: three o'clock
var _last_call := false              # the running one is LAST CALL
var _turn := 0                       # counts the openings: only the newest one is listened to
var _rows: Array = []

var world: Node:
	get: return Story.world

func book() -> Dictionary:
	return calls.book("calls")

func _map(key: String) -> Dictionary:
	if not book().get(key) is Dictionary:
		book()[key] = {}
	return book()[key]

func _list(key: String) -> Array:
	if not book().get(key) is Array:
		book()[key] = []
	return book()[key]

func _int(key: String, fallback: int = 0) -> int:
	return int(book().get(key, fallback))

func _n(group: String, key: String, fallback: float) -> float:
	return calls.num(group, key, fallback)

func slot() -> int:
	return clampi(_int("slot"), 0, CLOCK.size() - 1)

# ---------------------------------------------------------------- what may be played
## Every line of the three tables, as calls.find() gives it.
func rows() -> Array:
	if _rows.is_empty():
		for t in ["calls", "odd", "hats"]:
			for c in calls.own().get(t, []):
				_rows.append(calls.find(str(c.id)))
	return _rows

func open_calls() -> Array:
	return rows().filter(func(c): return can_come(c) and not _away.has(str(c.id)))

## Somebody has written it, he knows its streets, its condition holds, and it is not a call that comes only once.
func can_come(c: Dictionary) -> bool:
	if c.is_empty() or not GameState.has_flag(str(OPEN.get(str(c.place), "act4_done"))) or not GameState.check(str(c.get("req", ""))):
		return false
	if c.get("once", false) and _won(str(c.id)) > 0:
		return false
	for r in _streets(c):
		if not GameState.visited.has(r):
			return false
	if c.table == "hats" and not hat_due(str(c.place)):
		return false
	return calls.script_of(c) != ""

func _streets(c: Dictionary) -> Array:
	var res: Array = [str(c.room)]
	for leg in c.get("route", []) + c.get("path", []):
		if leg is Array and not str(leg[0]) in res:
			res.append(str(leg[0]))
	return res

func _won(id: String) -> int:
	return int(calls.known(id)[0])

func has_lamp(place: String, i: int) -> bool:
	return calls.has("nc_%s_%d" % [place, i])

func lamps_of(place: String) -> int:
	return [1, 2, 3].filter(func(i): return has_lamp(place, i)).size()

func lamps_done(place: String) -> bool:
	return lamps_of(place) == 3

func all_done() -> bool:
	return OPEN.keys().all(lamps_done)

## The man in the hat comes when the other two burn, or after four calls won there, and only once Eli has found the list.
func hat_due(place: String) -> bool:
	return calls.has("lamp_list") and not has_lamp(place, 3) and (has_lamp(place, 1) and has_lamp(place, 2) or int(_map("at").get(place, 0)) >= 4)

## The lamp this call lights when it is won, 1 to 3; 0 = none. Before the list is found nobody says lamp.
func lights(c: Dictionary) -> int:
	var place := str(c.get("place", ""))
	if not calls.has("lamp_list") or place == "":
		return 0
	if c.table == "hats":
		return 0 if has_lamp(place, 3) else 3
	if c.get("own", false) and not has_lamp(place, 2):
		return 2
	return 1 if not has_lamp(place, 1) and int(_map("at").get(place, 0)) >= 1 else 0

# ---------------------------------------------------------------- the dice
var _away: Array = []                # whoever was on the line a moment ago and has hung up

## Three other lines: whoever is on the board now has hung up, and somebody else rings (the service of the man on Velvet Street).
func shuffle() -> void:
	_away = _list("cards").map(func(e): return str(e.id))
	deal()
	_away = []

## Lays out the board anew. keep = cards that stay where they lie.
func deal(keep: Array = []) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("board %d %d %d%s" % [_int("taken"), _int("won"), _int("shows"), ",".join(_away)])
	var s := slot()
	var all := open_calls()
	var res: Array = [{}, {}, {}]
	for e in keep:
		_lay(res, e, int(e.get("role", 1)))
	var fixed := _first_boards(s, all)
	for i in fixed.size():
		if fixed[i] != "" and not res.any(func(e): return e.get("id", "") == fixed[i]):
			_lay(res, {"id": fixed[i], "held": _holds(fixed[i])}, i)
	if fixed.size() < 3 and not fixed.is_empty():       # the very first boards have one card, then two
		_put_down(res, rng)
		return
	var hold = book().get("hold", {})
	if hold is Dictionary and not hold.is_empty() and all.any(func(c): return c.id == hold.id) and _fits(calls.find(str(hold.id)), res):
		var role := int(hold.get("role", 1))
		if s == ODD_SLOT and role == 2 and calls.find(str(hold.id)).kind != "odd":
			role = 1
		if _first_quarter() and calls.find(str(hold.id)).place == "old_quarter":
			role = 0
		_lay(res, {"id": hold.id, "hot": hold.get("hot", false), "twists": hold.get("twists", []), "held": true}, role)
	if res[0].is_empty():
		var c := _lamp_card(all, res, s, rng)
		if not c.is_empty():
			_lay(res, c, 0)
	if res[2].is_empty():
		var c := _surprise(all, res, s, rng)
		if not c.is_empty():
			_lay(res, c, 2)
	if res[1].is_empty():
		var c := _other(all, res, rng)
		if not c.is_empty():
			_lay(res, c, 1)
	if res.all(func(e): return e.is_empty()):           # nobody else is on the line: the rules bend before the board is empty
		var some := _pick(all.filter(func(c): return c.table != "hats"), rng)
		if not some.is_empty():
			_lay(res, {"id": some.id}, 0)
	_put_down(res, rng)

func _lay(res: Array, e: Dictionary, role: int) -> void:
	if not res[role].is_empty():
		for i in [1, 2, 0]:
			if res[i].is_empty():
				role = i
				break
	if res[role].is_empty():
		e["role"] = role
		res[role] = e

func _put_down(res: Array, rng: RandomNumberGenerator) -> void:
	var list: Array = res.filter(func(e): return not e.is_empty())
	for e in list:
		var c: Dictionary = calls.find(str(e.id))
		e["hot"] = bool(e.get("hot", false))
		if not e.has("twists"):
			e["twists"] = _twists(c, e.hot, rng)
		if c.kind == "odd":
			book()["odd"] = _int("won")
	book()["cards"] = list
	book()["hold"] = {}

## The first evening is not left to the dice, it teaches: her four men, then the laundry and the ball court, then whoever of the two still
## holds and the anchor, then a cat. "" = dealt as usual.
func _first_boards(s: int, all: Array) -> Array:
	if _int("shows") > 0:
		return []
	var there := func(id: String) -> bool: return _won(id) == 0 and all.any(func(c): return c.id == id)
	if s == 0:
		return [FIRST] if there.call(FIRST) else []
	var two: Array = ["nc_oq_suds", "nc_oq_ball"].filter(there)
	match s:
		1:
			return two if two.size() == 2 else []
		2:
			var anchor: String = "nc_cm_anchor" if there.call("nc_cm_anchor") else ""
			return [two[0] if two.size() == 1 else "", anchor, ""]
		3:
			for id in ["nc_odd_cat", "nc_odd_window"]:      # up there she would sit beside the cat
				if there.call(id) and not (id == "nc_odd_cat" and GameState.stage == "underline"):
					return ["", "", id]
	return []

func _holds(id: String) -> bool:
	var hold = book().get("hold", {})
	return hold is Dictionary and str(hold.get("id", "")) == id

## Card 1 belongs to the Old Quarter until its lamps burn; there he may even stay twice in a row. (Whoever is not written yet, or waits for
## Eli's list, does not hold up the others.)
func _first_quarter() -> bool:
	return not lamps_done("old_quarter") and not (has_lamp("old_quarter", 1) and has_lamp("old_quarter", 2) and not can_come(_hat_of("old_quarter")))

func _hat_of(place: String) -> Dictionary:
	for c in rows():
		if c.table == "hats" and c.place == place:
			return c
	return {}

## soft 1: he may have heard this voice lately. 2: and he may stay where he is.
func _fits(c: Dictionary, res: Array, soft: int = 0, first: bool = false) -> bool:
	for e in res:
		if not e.is_empty():
			var o: Dictionary = calls.find(str(e.id))
			if o.id == c.id or o.place == c.place or o.kind == c.kind:
				return false
	if soft < 1 and str(c.get("who", "")) in _list("callers"):
		return false
	return soft >= 2 or str(c.place) != str(book().get("room", "")) or (first and c.place == "old_quarter" and _first_quarter())

func _lamp_card(all: Array, res: Array, s: int, rng: RandomNumberGenerator) -> Dictionary:
	for soft in 3:
		var fit: Array = all.filter(func(c): return c.kind != "odd" and _fits(c, res, soft, true))
		var hats: Array = fit.filter(func(c): return c.table == "hats" and s >= HAT_SLOT)
		fit = fit.filter(func(c): return c.table != "hats")
		if s == CLOCK.size() - 1:               # LAST CALL: somebody in a hat, or the hot line
			if not hats.is_empty():
				return {"id": hats[rng.randi() % hats.size()].id}
			var hot := _hot(fit, rng)
			if not hot.is_empty():
				return hot
		if fit.is_empty() and hats.is_empty():
			continue
		var places: Array = []
		for c in hats + fit:
			if not c.place in places:
				places.append(c.place)
		var place := _neediest(places, rng)
		for c in hats:
			if c.place == place:
				return {"id": c.id}
		var here: Array = fit.filter(func(c): return c.place == place)
		if not has_lamp(place, 2):
			for c in here:
				if c.get("own", false):
					return {"id": c.id}
		return {"id": _pick(here, rng).id}
	return {}

## Whose turn it is: the fewest lamps, then the one he has not seen for longest. When all of them burn: the hottest under ten, so that each
## district gets an evening of its own.
func _neediest(places: Array, rng: RandomNumberGenerator) -> String:
	if "old_quarter" in places and _first_quarter():
		return "old_quarter"
	if all_done():
		return _hottest(places, rng)
	var best: String = places[0]
	for p in places:
		var a := lamps_of(p) * 100000 + int(_map("seen").get(p, 0))
		if a < lamps_of(best) * 100000 + int(_map("seen").get(best, 0)):
			best = p
	return best

func _hottest(places: Array, rng: RandomNumberGenerator) -> String:
	var top := int(_n("heat", "top", 10.0))
	var under: Array = places.filter(func(p): return best_of(p) < top)
	if under.is_empty():
		return places[rng.randi() % places.size()]
	var most: int = under.map(best_of).max()
	under = under.filter(func(p): return best_of(p) == most)
	return under[rng.randi() % under.size()]

func _surprise(all: Array, res: Array, s: int, rng: RandomNumberGenerator) -> Dictionary:
	var odd: Array = all.filter(func(c): return c.kind == "odd" and _fits(c, res))
	var due := _int("won") - _int("odd", -99) >= int(_n("show", "odd_gap", 4.0)) and rng.randf() < _n("show", "odd_chance", 0.25)
	if not odd.is_empty() and (s == ODD_SLOT or due):
		return {"id": _pick(odd, rng).id}
	if s >= HAT_SLOT:
		var hot := _hot(all.filter(func(c): return _plain(c) and _fits(c, res)), rng)
		if not hot.is_empty():
			return hot
	return _other(all, res, rng)

## The hot line: a district whose three lamps burn, two steps hotter than it is. Not after two calls lost in a row.
func _hot(list: Array, rng: RandomNumberGenerator) -> Dictionary:
	if _int("lost_row") >= 2:
		return {}
	var done: Array = []
	for c in list:
		if _plain(c) and lamps_done(c.place) and not c.place in done:
			done.append(c.place)
	if done.is_empty():
		return {}
	var place := _hottest(done, rng)
	return {"id": _pick(list.filter(func(c): return c.place == place), rng).id, "hot": true}

func _other(all: Array, res: Array, rng: RandomNumberGenerator) -> Dictionary:
	var fit: Array = all.filter(func(c): return _plain(c) and _fits(c, res))
	var fresh: Array = fit.filter(func(c): return not c.kind in _list("last"))
	var c := _pick(fresh if not fresh.is_empty() else fit, rng)
	return {"id": c.id} if not c.is_empty() else {}

func _plain(c: Dictionary) -> bool:
	return c.kind != "odd" and c.table != "hats"

## Never played comes first, then the one he has won least often; somebody who has just hung up waits a little.
func _pick(list: Array, rng: RandomNumberGenerator) -> Dictionary:
	var best: Array = []
	var least := 1 << 30
	for c in list:
		var k := _won(c.id) * 2 + (1 if c.id in _list("gone") else 0)
		if k < least:
			least = k
			best = []
		if k == least:
			best.append(c)
	return best[rng.randi() % best.size()] if not best.is_empty() else {}

# ---------------------------------------------------------------- twists (call_twists.gd plays them)
func _twists(c: Dictionary, hot: bool, rng: RandomNumberGenerator) -> Array:
	if c.kind == "odd" or c.get("once", false):
		return []
	var h := heat_of(str(c.place)) + (int(_n("heat", "hot", 2.0)) if hot else 0)
	var count := 2 if h >= 4 else (1 if h >= 1 else 0)
	if count == 0 and _int("won") >= int(_n("twist", "from", 3.0)) - 1 and rng.randf() < _n("twist", "half", 0.5):
		count = 1
	if hot:
		count += 1
	var can: Array = calls.own().get("twists", {}).keys().filter(func(t): return twist_fits(t, c))
	var res: Array = []
	if count > 0 and "tess" in can and _int("won") - _int("tess") >= int(_n("twist", "tess_every", 5.0)) - 1:
		res.append("tess")                   # every fifth call at the latest she comes along
	while res.size() < count:
		var left: Array = can.filter(func(t): return not t in res and not (t in QUIET and res.any(func(o): return o in QUIET)) \
			and not (t in WITH and res.any(func(o): return o in WITH)))
		if left.is_empty():
			break
		res.append(left[rng.randi() % left.size()])
	return res

const QUIET := ["sleepers", "window"]    # a baby asleep, or the whole street at the window: not both
const WITH := ["tess", "friend"]         # one at a time comes along

func twist_fits(id: String, c: Dictionary) -> bool:
	var t: Dictionary = calls.own().get("twists", {}).get(id, {})
	if c.kind in t.get("not", []) or c.place in t.get("not_places", []) or c.room in t.get("not_rooms", []):
		return false
	if GameState.level < int(t.get("level", 0)) or not GameState.check(str(t.get("req", ""))):
		return false
	if t.get("panes", false) and not calls.own().get("panes", {}).has(c.room):
		return false
	if id == "tess" and not GameState.check("tess_raid_done | act4_done"):       # until then nobody may see her in the street
		return false
	return not t.has("places") or c.room in t.places.get(c.place, [[]])[0]

func twist_text(id: String, c: Dictionary) -> String:
	var t: Dictionary = calls.own().get("twists", {}).get(id, {})
	return str(t.places.get(c.place, [[], ""])[1]) if t.has("places") else str(t.get("text", ""))

# ---------------------------------------------------------------- what lies there now
## The cards, checked against the city as it is: a save may be older than they are, New Game+ has closed districts. A call he has begun and
## not finished is the first one.
func cards() -> Array:
	var lie := _list("cards")
	var ok: Array = lie.filter(func(e): return can_come(calls.find(str(e.id))))
	if lie.is_empty() or ok.size() < lie.size():
		deal(ok)
	var res: Array = _list("cards").duplicate()
	var out := str(book().get("out", ""))
	if out != "" and can_come(calls.find(out)):
		var e := entry(out)
		if e.is_empty():
			e = {"id": out, "role": 0, "hot": false, "twists": []}
			res = res.filter(func(o): return calls.find(str(o.id)).place != calls.find(out).place).slice(0, 2)
			res.push_front(e)
			book()["cards"] = res.duplicate()
		else:
			res.erase(e)
			res.push_front(e)
	return res

func entry(id: String) -> Dictionary:
	for e in _list("cards"):
		if str(e.id) == id:
			return e
	return {}

## The lamp map wants somebody from this district: if nobody of it is on the line, one of them calls now, instead of the first card.
func want(place: String, lamp: int = 0) -> void:
	var res := cards()
	var mine: Array = open_calls().filter(func(c): return c.place == place)
	if mine.is_empty():
		return
	var right: Array = mine.filter(func(c): return c.table == "hats" if lamp == 3 else (c.get("own", false) if lamp == 2 else _plain(c)))
	if right.is_empty():
		right = mine.filter(_plain) if mine.any(_plain) else mine
	var here: Array = res.filter(func(e): return calls.find(str(e.id)).place == place)
	var e: Dictionary = {}
	if not here.is_empty() and right.any(func(c): return c.id == here[0].id):
		e = here[0]
	else:
		var rng := RandomNumberGenerator.new()
		rng.seed = hash("way %d %s" % [_int("taken"), place])
		var c := _pick(right, rng)
		e = {"id": c.id, "hot": false, "twists": _twists(c, false, rng)}
	var kind: String = calls.find(str(e.id)).kind
	res = res.filter(func(o): return o.id != e.id and calls.find(str(o.id)).place != place and calls.find(str(o.id)).kind != kind).slice(-2)
	res.push_front(e)
	for i in res.size():
		res[i]["role"] = i
	book()["cards"] = res
	book().erase("out")

## The words over the board: the hour, and who has got on without him.
func _hour() -> String:
	if _int("shows") == 0 and slot() == 1:
		return Act4Part.short("call board first")
	return Act4Part.short("call board sub").replace("{t}", CLOCK[slot()])

# ---------------------------------------------------------------- the board on the screen
func open(place: String = "", lamp: int = 0) -> bool:
	if world == null or world.top_menu() is CardBoard:
		return false
	var no := closed()
	if no != "":
		await tell_closed(no)
		return false
	if place != "":
		want(place, lamp)
	_turn += 1
	var me := _turn
	while true:
		var list := cards()
		var line := _line3()
		if list.is_empty() and line == "":
			await tell_closed("none")
			return false
		var show: Array = list.map(func(e): return card(calls.find(str(e.id)), e))
		if line != "":
			show.append(_blank_card())
		var ask := {"title": Act4Part.short("call board"), "sub": _hour(), "cards": show, "draw": paint, "focus": show[0].id,
			"foot": {"buttons": [[Act4Part.short("call lamps", After.lamps.count()), "lamps"]] if calls.has("lamp_list") and After.job == null else []},
			"slot": slot(), "strip": str(book().get("strip", ""))}
		if show.size() > 3:
			ask["card"] = Vector2(144, 214)      # four in one row, all of them in the picture
			for info in show:                    # and no place for three bulbs beside a long name
				info["marks"] = []
		var m := Lines.new()
		m.data = ask
		world.push_menu(m)
		var id: String = await m.answered
		if me != _turn:
			return false
		match id:
			"":
				return false
			"lamps":
				await After.lamps.open_map()
				if me != _turn or closed() != "":
					return false
			"line3":
				calls.line3(line)
				return true
			_:
				calls.take(id, heat_for(id))
				return true
	return false

## Somebody is on line three and says nothing (story.gd).
func _line3() -> String:
	var story: Node = After.parts.get("story")
	return str(story.line3()) if story != null and story.has_method("line3") else ""

func _blank_card() -> Dictionary:
	return {"id": "line3", "head": Act4Part.short("call line3"), "band": "#8f8a9c", "blank": true, "open": true}

func card(c: Dictionary, e: Dictionary = {}) -> Dictionary:
	var place := str(c.get("place", ""))
	var h := heat_for(str(c.id))
	var m: float = calls.minutes(c)
	var k := _n("show", "last_call", 1.5) if slot() == CLOCK.size() - 1 else 1.0
	var p: Dictionary = After.lamps.own().places.get(place, {})
	var words: Array = e.get("twists", []).map(func(t): return twist_text(t, c))
	var state := ""
	if e.get("hot", false):
		state = "call hot"
	elif slot() == CLOCK.size() - 1:
		state = "call last"
	elif e.get("held", false):
		state = "call holding"
	elif _won(str(c.id)) == 0 and c.table == "calls":
		state = "call new"
	return {"id": c.id, "head": str(p.get("name", "Kettle Street")), "band": "#" + Color(p.color[0]).to_html(false) if p.has("color") else "#c4b8ae",
		"marks": [1, 2, 3].map(func(i): return has_lamp(place, i)) if calls.has("lamp_list") else [],
		"kind": Act4Part.short("call kind " + str(c.kind)), "icon": Act4Part.short("call icon " + str(c.kind)), "text": str(c.card),
		"crew": str(calls.own().get("crews", {}).get(str(c.get("mix", "")), "")), "twists": words, "state": state, "hot": e.get("hot", false),
		"heat": h, "best": best_of(place), "lamp": lights(c), "lamp_col": int(p.get("lamp", 0)),
		"pay": [Pay.xp(m, h, k) / float(GameState.xp_needed(GameState.level)), Pay.cash(m, h, k), Pay.tickets(m, h, k)], "open": true}

## The middle of a card and the line of its heat (CardBoard, "draw").
func paint(on: Control, info: Dictionary, free: Rect2) -> void:
	var w := on.size.x
	var h := on.size.y
	if info.get("blank", false):
		var mid := Vector2(w * 0.5, free.position.y + free.size.y * 0.42)
		for i in 3:
			on.draw_circle(mid + Vector2((i - 1) * 20.0, 0), 4.5, UIKit.CREAM, true, -1.0, true)
		_words(on, UIKit.font_bold, Vector2(12, h - 20), Act4Part.short("call nothing"), 9.0, UIKit.DIM, w - 24.0, HORIZONTAL_ALIGNMENT_CENTER)
		return
	var icon: Texture2D = SpriteLib.icon(str(info.icon))
	if icon:
		on.draw_texture_rect(icon, Rect2(12, 34, 32, 32), false)
	var state := str(info.state)
	var small := w < 170.0
	_words(on, UIKit.font_bold, Vector2(50, 48 if state != "" else 54), str(info.kind), 9.0 if small else 10.5, UIKit.CREAM, w - 58.0)
	if state != "":
		var loud: bool = state in ["call hot", "call last"]
		_words(on, UIKit.font_bold, Vector2(50, 62), Act4Part.short(state), 9.0, UIKit.DANGER.lightened(0.25) if loud else UIKit.MUSTARD, w - 58.0)
	# what is different tonight stands where otherwise the word about the crew stands
	var lines: Array = info.twists
	var y := h - (84.0 if int(info.lamp) > 0 else 70.0) - 13.0 * (lines.size() - 1) if lines.size() > 1 else h - 98.0
	var f := UIKit.font_bold
	var words_px := SheetKit.snug(f, str(info.text), w - 24.0, 11.0, 4, y - 84.0)
	on.draw_multiline_string(f, Vector2(12, 84), str(info.text), HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, words_px, 4, Color(1.0, 0.93, 0.84))
	if lines.is_empty():
		on.draw_multiline_string(f, Vector2(12, y), str(info.crew), HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, SheetKit.snug(f, str(info.crew), w - 24.0, 9.0, 2, 28.0), 2, UIKit.DIM)
	if lines.size() == 1:
		on.draw_multiline_string(f, Vector2(12, y), str(lines[0]), HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, SheetKit.snug(f, str(lines[0]), w - 24.0, 9.0, 2, 28.0), 2, UIKit.CREAM)
	elif not lines.is_empty():                   # several of them share what the words above leave free, all in one size
		var over := 84.0 - f.get_ascent(11) + f.get_multiline_string_size(str(info.text), HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, words_px).y
		var under := h - (84.0 if int(info.lamp) > 0 else 70.0) + 5.0
		var all := "\n".join(lines.map(func(l): return str(l)))
		var px := SheetKit.snug(f, all, w - 24.0, 9.0, 6, under - over - 2.0)
		on.draw_multiline_string(f, Vector2(12, under + f.get_ascent(px) - f.get_multiline_string_size(all, HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, px).y), all, HORIZONTAL_ALIGNMENT_LEFT, w - 24.0, px, 6, UIKit.CREAM)
	if int(info.lamp) > 0:                       # winning this one lights a lamp
		var tex := SpriteLib.ui2("lamps")
		if tex:
			on.draw_texture_rect_region(tex, Rect2(9, h - 80, 20, 20), Rect2(int(info.lamp_col) * 128, 128, 128, 128))
		_words(on, UIKit.font_bold, Vector2(32, h - 66), Act4Part.short("call lamp"), 9.5, UIKit.MUSTARD)
	var heat := int(info.heat)
	var best := int(info.best)
	var red: bool = heat >= int(_n("heat", "top", 10.0))
	if heat > 0 or best > 0:
		if heat > 0 and not red:
			_flame(on, Vector2(17, h - 14), 1.0)
		_words(on, UIKit.font_bold, Vector2(12 if red else 28, h - 17), Act4Part.short("call best", heat).replace("{b}", str(best)), 9.0, UIKit.CREAM if heat > 0 else UIKit.DIM, w - 36.0)
	if red:                                      # the red line: the card itself burns, along its lower edge
		for i in int(w / 11.0):
			_flame(on, Vector2(7.0 + 11.0 * i, h - 1.0), 0.6 + 0.3 * absf(sin(i * 2.3)))

func _words(on: Control, f: Font, at: Vector2, s: String, size: float, col: Color, w: float = -1.0, how: int = HORIZONTAL_ALIGNMENT_LEFT) -> void:
	while w > 0.0 and size > 6.5 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(size)).x > w:
		size -= 0.5
	on.draw_string(f, at, s, how, w, SheetKit.fs(size), col)

func _flame(on: Control, at: Vector2, k: float) -> void:
	for part in [[1.0, Color("ff7a3c")], [0.55, Color("ffd98a")]]:
		var pts := PackedVector2Array()
		for q in [[-4.2, -3.0], [-3.2, -8.0], [-0.6, -14.0], [0.8, -9.5], [2.6, -11.0], [4.2, -4.0], [2.4, 0.0], [-2.4, 0.0]]:
			pts.append(at + Vector2(q[0], q[1]) * k * float(part[0]))
		on.draw_colored_polygon(pts, part[1])

## The board of the show: a CardBoard with the nine bulbs of the hours above it and, at its foot, the strip of paper.
class Lines extends CardBoard:
	func build() -> void:
		super.build()
		var vs := get_viewport_rect().size
		var top := Hours.new()
		top.slot = int(data.get("slot", 0))
		top.position = Vector2(vs.x - 18.0 - 176.0, view.position.y - 44.0)
		top.size = Vector2(176, 30)
		top.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(top)
		if str(data.get("strip", "")) != "":
			var x := 126.0 + (104.0 if not data.get("foot", {}).get("buttons", []).is_empty() else 0.0)
			var s := Strip.new()
			s.words = str(data.strip)
			s.position = Vector2(x, view.position.y + card_size.y + 12.0)
			s.size = Vector2(vs.x - x - 18.0, 38)
			s.mouse_filter = Control.MOUSE_FILTER_IGNORE
			add_child(s)

class Hours extends Control:
	var slot := 0
	func _draw() -> void:
		draw_string(UIKit.font_num, Vector2(0, 20), CLOCK[slot], HORIZONTAL_ALIGNMENT_LEFT, -1, SheetKit.fs(15.0), UIKit.MUSTARD)
		for i in CLOCK.size():
			var at := Vector2(62.0 + 13.0 * i, 14.0)
			draw_circle(at, 4.6, Color(0, 0, 0, 0.6), true, -1.0, true)
			draw_circle(at, 3.6 if i != slot else 4.4, Color("ffd98a") if i <= slot else Color(1, 1, 1, 0.16), true, -1.0, true)

class Strip extends Control:
	var words := ""
	func _draw() -> void:
		draw_set_transform(Vector2(0, 2), -0.006)
		draw_rect(Rect2(2, 2, size.x, size.y), Color(0, 0, 0, 0.35))
		draw_rect(Rect2(Vector2.ZERO, size), Color("f1e6cd"))
		for i in int(size.x / 8.0):                    # torn off with a thumb
			draw_circle(Vector2(4.0 + 8.0 * i, size.y), 2.4, Color("f1e6cd"), true, -1.0, true)
		var fs := 10.0
		while fs > 7.0 and UIKit.font_bold.get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, size.x - 20.0, SheetKit.fs(fs)).y > size.y - 4.0:
			fs -= 0.5
		var tall := UIKit.font_bold.get_multiline_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, size.x - 20.0, SheetKit.fs(fs)).y
		draw_multiline_string(UIKit.font_bold, Vector2(10, (size.y - tall) * 0.5 + UIKit.font_bold.get_ascent(SheetKit.fs(fs))), words,
			HORIZONTAL_ALIGNMENT_LEFT, size.x - 20.0, SheetKit.fs(fs), -1, UIKit.INK)

# ---------------------------------------------------------------- when nobody calls
## "" = open. "shut": not begun, or she is not at the desk; "cup": she is at his side; "quiet": an evening for something else; "busy": he
## is at something; "fight".
func closed() -> String:
	if not GameState.has_flag("calls_told"):
		return "shut"
	if GameState.stage in AWAY:
		return "cup"
	if not GameState.check("gate:calls"):
		return "shut"
	if After.job == calls:
		return ""
	if world == null or world.room == null or world.room.player == null or world.transitioning or world.room.combat_active() or world.room.exits_locked:
		return "fight"
	if GameState.quiet_streets():
		return "quiet"
	return "busy" if After.why_not() != "" else ""

func tell_closed(no: String) -> void:
	var lines: Array = calls.own().get("closed", {}).get(no, [])
	if not lines.is_empty() and world != null and not world.dialogue_active():
		await world.say_lines(lines)
	elif no == "fight":
		calls.toast("lamp no fight")

func pause_card() -> Dictionary:
	var no := closed()
	if no == "shut":
		return {}
	var sub: String = Act4Part.short("call pause sub") + ", " + CLOCK[slot()]
	match no:
		"cup": sub = Act4Part.short("call cup")
		"quiet": sub = Act4Part.short("call quiet")
		"fight": sub = Act4Part.short("lamp no fight")
		"busy": sub = After.why_not()
	return {"text": Act4Part.short("call pause"), "sub": sub, "off": no != "", "do": from_menu}

func from_menu(place: String = "", lamp: int = 0) -> void:
	world.close_all_menus()
	await open(place, lamp)

func lamp_way(l: Dictionary) -> Dictionary:
	var place := str(l.get("place", ""))
	if closed() == "shut" and GameState.check("act4_done & lamp_list & !calls_told"):      # she has not asked him yet
		return After.parts.story.step_way("!calls_told", ["oq_kettle", 1030])
	if not closed() in ["", "busy", "fight", "quiet"] or not open_calls().any(func(c): return c.place == place):
		return {}
	var way := {"text": Act4Part.short("call open board"), "do": from_menu.bind(place, int(str(l.id).right(1)))}
	if str(l.id).ends_with("_3") and not hat_due(place):
		way["says"] = Act4Part.short("call lamp hat")
	return way

# ---------------------------------------------------------------- the button of the sheet
## The next card, on the button of the sheet.
func headline() -> String:
	var list := cards()
	return str(calls.find(str(list[0].id)).card) if not list.is_empty() else ""

func others() -> int:
	return maxi(0, cards().size() - 1) + (1 if _line3() != "" else 0)

## NEXT CALL. False = there is none.
func go() -> bool:
	var list := cards()
	if list.is_empty():
		return false
	calls.take(str(list[0].id), heat_for(str(list[0].id)))
	return true

## He is on his way to this one. Returns what the board knows about it.
func begin(id: String) -> Dictionary:
	_last_call = slot() == CLOCK.size() - 1
	signed = false
	return entry(id)

# ---------------------------------------------------------------- what a call leaves behind
func heat_of(place: String) -> int:
	return int(_map("heat").get(place, 0))

func best_of(place: String) -> int:
	return int(_map("top").get(place, 0))

func heat_for(id: String) -> int:
	var h := heat_of(str(calls.find(id).get("place", "")))
	return mini(h + int(_n("heat", "hot", 2.0)), int(_n("heat", "top", 10.0))) if entry(id).get("hot", false) else h

## A won call: lamps, heat, whom he has heard, who hangs up and who holds, and the clock. Returns the lamps that have been earned.
func note(c: Dictionary, heat: int) -> Array:
	var place := str(c.get("place", ""))
	var had: Array = [1, 2, 3].filter(func(i): return has_lamp(place, i))
	var hot: bool = entry(str(c.id)).get("hot", false)
	var hot_before := lamps_done(place)
	_map("at")[place] = int(_map("at").get(place, 0)) + 1
	_map("seen")[place] = _int("won")
	if _map("at")[place] >= 2:
		calls.flag("nc_%s_1" % place)
	if c.get("own", false):
		calls.flag("nc_%s_2" % place)
	if c.get("table", "") == "hats":
		calls.flag("nc_%s_3" % place)
	if hot_before:
		_map("top")[place] = maxi(best_of(place), heat)
		_map("heat")[place] = mini(heat_of(place) + int(_n("heat", "hot" if hot else "won", 1.0)), int(_n("heat", "top", 10.0)))
	book()["lost_row"] = 0
	book()["room"] = place
	if "tess" in c.get("twists", []):
		book()["tess"] = _int("won")
	_remember("last", str(c.kind), 2)
	_remember("callers", str(c.get("who", "")), 8)
	_hang_up(str(c.id))
	book()["slot"] = slot() + 1
	signed = _int("slot") >= CLOCK.size()
	if signed:                                   # three o'clock: the lines go to sleep, and tomorrow begins at midnight
		book()["slot"] = 0
		book()["shows"] = _int("shows") + 1
		book()["hold"] = {}
		book()["strip"] = ""
	book()["cards"] = []
	deal()
	return [1, 2, 3].filter(func(i): return has_lamp(place, i) and not i in had).map(func(i): return "nc_%s_%d" % [place, i])

func _remember(key: String, what: String, most: int) -> void:
	var l := _list(key)
	l.push_front(what)
	book()[key] = l.slice(0, most)

## One of the two others stays on the line, once; the other one has managed without him, and the strip says how.
func _hang_up(id: String) -> void:
	var left: Array = _list("cards").filter(func(e): return str(e.id) != id)
	book()["hold"] = {}
	book()["strip"] = ""
	if left.is_empty():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("hold %d" % _int("won"))
	var stay: Array = left.filter(func(e): return not e.get("held", false))
	if left.size() > 1:
		var quiet: Array = stay.filter(func(e): return str(calls.find(str(e.id)).get("gone", "")) == "")
		if not quiet.is_empty():                 # nothing is known about how that one would have ended
			stay = quiet
	if not stay.is_empty():
		book()["hold"] = stay[rng.randi() % stay.size()]
	for e in left:
		if e.id != book().hold.get("id", ""):
			_remember("gone", str(e.id), 4)
			book()["strip"] = str(calls.find(str(e.id)).get("gone", ""))

## Everything a won call changes in the city; the lamp scene is played here, before the sheet.
func won(c: Dictionary, heat: int, _bells: int, r: int) -> void:
	var fresh := note(c, heat)
	if calls.has("lamp_list"):
		await CallLamp.play(calls, fresh.filter(func(id): return not After.lamps.burns(id)), r)

func lost(c: Dictionary, _heat: int) -> void:
	var place := str(c.get("place", ""))
	if place != "" and heat_of(place) > 0:
		_map("heat")[place] = maxi(0, heat_of(place) - int(_n("heat", "lost", 2.0)))
	book()["lost_row"] = _int("lost_row") + 1
	if _int("lost_row") >= 2:                    # twice in a row: nobody offers him the hot line now
		for e in _list("cards"):
			if e.get("hot", false):
				e["hot"] = false
				e["twists"] = e.get("twists", []).slice(0, maxi(0, e.get("twists", []).size() - 1))

## LAST CALL: what this one pays, on top of heat.
func bonus(_c: Dictionary) -> float:
	return _n("show", "last_call", 1.5) if _last_call else 1.0

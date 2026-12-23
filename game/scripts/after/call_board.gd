class_name CallBoard
extends RefCounted
## What lies on the board of the show (docs/AFTER_HOURS.md, The board): three cards, the hour, how hot each district is, and whose lamp
## is due. calls.gd plays the calls and asks here what comes next.
##
## This is the frame the kinds of calls were built against: it deals the calls in their order, one from each of three districts, and
## counts lamps and heat. The dice, the hours, the hot line, the moments with Tess and the lamp scene come with the board itself.

var calls: AfterPart                 # calls.gd
var deal: Array = []                 # the ids that lie there now

var world: Node:
	get: return Story.world

func book() -> Dictionary:
	return calls.book("calls")

func _map(key: String) -> Dictionary:
	if not book().get(key) is Dictionary:
		book()[key] = {}
	return book()[key]

# ---------------------------------------------------------------- what may be played
func open_calls() -> Array:
	return calls.own().get("calls", []).filter(can_come)

## He has been in its street, its condition holds, and it is not a call that comes only once.
func can_come(c: Dictionary) -> bool:
	if c.get("once", false) and int(calls.known(str(c.id))[0]) > 0:
		return false
	return GameState.visited.has(str(c.room)) and GameState.check(str(c.get("req", "")))

func shuffle() -> void:
	var list := open_calls()
	list.sort_custom(func(a, b): return int(calls.known(a.id)[0]) < int(calls.known(b.id)[0]))
	deal = []
	var places: Array = []
	for c in list:
		if deal.size() < 3 and not c.place in places:
			places.append(c.place)
			deal.append(c.id)

# ---------------------------------------------------------------- the cards
func open() -> bool:
	if deal.is_empty():
		shuffle()
	var cards: Array = deal.map(func(id): return card(calls.find(id)))
	if cards.is_empty():
		return false
	var id := await CardBoard.ask(world, {"title": Act4Part.short("call board"), "sub": "", "cards": cards})
	if id == "":
		return false
	calls.take(id, heat_of(str(calls.find(id).get("place", ""))))
	return true

func card(c: Dictionary) -> Dictionary:
	var m: float = calls.minutes(c)
	var h := heat_of(str(c.get("place", "")))
	var p: Dictionary = After.lamps.own().places.get(str(c.get("place", "")), {})
	return {"id": c.id, "head": str(p.get("name", "Kettle Street")), "band": Color(str(p.get("color", ["#c4b8ae"])[0])),
		"kind": Act4Part.short("call kind " + str(c.kind)), "icon": SpriteLib.icon(Act4Part.short("call icon " + str(c.kind))), "text": str(c.card),
		"note": str(calls.own().get("crews", {}).get(str(c.get("mix", "")), "")),
		"pay": [Pay.xp(m, h) / float(GameState.xp_needed(GameState.level)), Pay.cash(m, h), Pay.tickets(m, h)], "open": true}

## The next card, on the button of the sheet.
func headline() -> String:
	shuffle()
	return str(calls.find(deal[0]).card) if not deal.is_empty() else ""

## NEXT CALL. False = there is none.
func go() -> bool:
	if deal.is_empty():
		shuffle()
	if deal.is_empty():
		return false
	calls.take(str(deal[0]), heat_of(str(calls.find(deal[0]).get("place", ""))))
	return true

# ---------------------------------------------------------------- what a call leaves behind
func heat_of(place: String) -> int:
	return int(_map("heat").get(place, 0))

## Everything a won call changes in the city; the lamp scene is played here, before the sheet.
func won(c: Dictionary, heat: int, _bells: int, _r: int) -> void:
	var place := str(c.get("place", ""))
	if place == "":
		return
	var n := int(_map("at").get(place, 0)) + 1
	_map("at")[place] = n
	if n >= 2:
		calls.flag("nc_%s_1" % place)
	if c.get("own", false):
		calls.flag("nc_%s_2" % place)
	if c.get("table", "") == "hats":
		calls.flag("nc_%s_3" % place)
	if lamps_done(place):
		_map("top")[place] = maxi(int(_map("top").get(place, 0)), heat)
		_map("heat")[place] = mini(heat_of(place) + int(calls.num("heat", "won", 1.0)), int(calls.num("heat", "top", 10.0)))

func lost(c: Dictionary, _heat: int) -> void:
	var place := str(c.get("place", ""))
	if place != "" and heat_of(place) > 0:
		_map("heat")[place] = maxi(0, heat_of(place) - int(calls.num("heat", "lost", 2.0)))

func lamps_done(place: String) -> bool:
	return [1, 2, 3].all(func(i): return calls.has("nc_%s_%d" % [place, i]))

## LAST CALL and the like: what this one pays, on top of heat.
func bonus(_c: Dictionary) -> float:
	return 1.0

func pause_card() -> Dictionary:
	return {}

func lamp_way(_l: Dictionary) -> Dictionary:
	return {}
